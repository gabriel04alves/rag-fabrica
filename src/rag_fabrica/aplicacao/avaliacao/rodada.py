"""`RodarAvaliacao`: as quatro configurações pelo mesmo `responder` do app (RF19, SPEC-057).

Histórico vazio, versão do perfil fixada no registro e sem fallback entre
modelos (a composição monta o `Responder` assim, ADR-0028). A rodada é
retomável: cada tentativa vira uma linha de `saidas.jsonl`, e a pergunta que
falha por cota ou sobrecarga fica pendente e é refeita na execução seguinte. A
primeira pendência para a execução, para não gastar a cota em vão. Quando não
resta pendência, a rodada confere o congelamento e fecha (RNF03).
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from typing import Protocol

from rag_fabrica.aplicacao.avaliacao.congelamento import (
    RodadaRecusada,
    exigir_fila_parada,
    exigir_perfil,
    fotografar,
    registrar_rodada,
)
from rag_fabrica.aplicacao.avaliacao.golden import carregar_golden
from rag_fabrica.aplicacao.resposta.responder import Responder
from rag_fabrica.aplicacao.segredos import sem_segredos
from rag_fabrica.dominio import Documento, OrigemConsulta, Papel, Perfil, Projeto, Usuario
from rag_fabrica.dominio.avaliacao import (
    Configuracao,
    PerguntaGolden,
    RegistroRodada,
    Saida,
    SituacaoRodada,
    SituacaoSaida,
    projeto_do_escopo,
    ultimas,
)
from rag_fabrica.portas import (
    Ambiente,
    ArmazemAvaliacao,
    CatalogoProjetos,
    CatalogoRepositorios,
    Documentos,
    Embedder,
    Fila,
    IndiceVetorial,
    Perfis,
    ProvedorIndisponivel,
    Relogio,
)

# A rodada pergunta como um usuário próprio; o registro guarda só o pseudônimo dele (RNF04).
USUARIO_AVALIACAO = Usuario("avaliacao@rag-fabrica", Papel.ADMIN)


class CatalogoDaRodada(CatalogoRepositorios, CatalogoProjetos, Protocol):
    """Os repositórios indexados e os projetos, cujos documentos entram no escopo."""


@dataclass(frozen=True)
class ResumoRodada:
    rodada: str
    respondidas: int  # nesta execução
    erros: int
    pendente: str | None  # a pergunta e a configuração que pararam a execução
    restantes: int  # pares ainda sem resposta
    situacao: SituacaoRodada
    divergencias: tuple[str, ...] = ()


class RodarAvaliacao:
    def __init__(
        self,
        armazem: ArmazemAvaliacao,
        responder: Responder,
        catalogo: CatalogoDaRodada,
        documentos: Documentos,
        perfis: Perfis,
        fila: Fila,
        indice: IndiceVetorial,
        embedder: Embedder,
        ambiente: Ambiente,
        relogio: Relogio,
    ):
        self._armazem = armazem
        self._responder = responder
        self._catalogo = catalogo
        self._documentos = documentos
        self._perfis = perfis
        self._fila = fila
        self._indice = indice
        self._embedder = embedder
        self._ambiente = ambiente
        self._relogio = relogio

    def __call__(
        self,
        rodada: str,
        configuracoes: Sequence[Configuracao] = tuple(Configuracao),
        versao_perfil: int | None = None,
        ao_responder: Callable[[Saida], None] | None = None,
    ) -> ResumoRodada:
        perguntas = carregar_golden(self._armazem)
        exigir_fila_parada(self._fila)
        registro = self._abrir(rodada, perguntas, versao_perfil)
        if registro.situacao is not SituacaoRodada.EM_ANDAMENTO:
            return self._resumo(registro, perguntas, 0, 0, None)
        feitas = ultimas(Saida.de_dict(d) for d in self._armazem.saidas(rodada))
        projetos = {p.nome: p for p in self._catalogo.listar_projetos()}
        respondidas = erros = 0
        pendente = None
        for pergunta in perguntas:
            for configuracao in configuracoes:
                anterior = feitas.get((pergunta.id, configuracao))
                if anterior and anterior.situacao is not SituacaoSaida.PENDENTE:
                    continue
                tentativa = anterior.tentativa + 1 if anterior else 1
                saida = self._responder_uma(registro, pergunta, configuracao, tentativa, perguntas, projetos)
                self._armazem.acrescentar_saida(rodada, saida.como_dict())
                if ao_responder:
                    ao_responder(saida)
                respondidas += saida.situacao is SituacaoSaida.OK
                erros += saida.situacao is SituacaoSaida.ERRO
                if saida.situacao is SituacaoSaida.PENDENTE:
                    pendente = f"{pergunta.id} · {configuracao.value}"
                    return self._resumo(registro, perguntas, respondidas, erros, pendente)
        return self._fechar(registro, perguntas, respondidas, erros)

    def _abrir(self, rodada: str, perguntas: Sequence[PerguntaGolden], versao_perfil: int | None) -> RegistroRodada:
        """Retoma a rodada gravada ou começa uma: perfil fixado, fotografia e registro."""
        if (dados := self._armazem.ler_registro(rodada)) is not None:
            registro = RegistroRodada.de_dict(dados)
            if versao_perfil is not None and versao_perfil != registro.perfil_versao:
                raise RodadaRecusada(f"A rodada {rodada} usa a versão {registro.perfil_versao} do perfil")
            return registro
        perfil = self._perfil(versao_perfil)
        exigir_perfil(perfil)
        foto = self._fotografar(perguntas, perfil)
        agora = self._relogio.agora().isoformat()
        registro = registrar_rodada(
            rodada, agora, perguntas, perfil, foto, self._indice, self._embedder, self._ambiente
        )
        self._armazem.gravar_registro(rodada, registro.como_dict())
        return registro

    def _perfil(self, versao: int | None) -> Perfil:
        perfil = self._perfis.obter(versao) if versao is not None else self._perfis.ativo()
        if perfil is None:
            raise RodadaRecusada(f"A versão {versao} do perfil não existe" if versao else "Não há perfil ativo")
        return perfil

    def _fotografar(self, perguntas: Sequence[PerguntaGolden], perfil: Perfil):
        repositorios = {r for p in perguntas for r in p.repositorios}
        projetos = {p.nome: p for p in self._catalogo.listar_projetos()}
        nomes = dict.fromkeys(p.projeto for p in perguntas)
        documentos = [d for n in nomes for d in self._documentos_de(projetos.get(n))]
        return fotografar(repositorios, self._catalogo, documentos, perfil)

    def _documentos_de(self, projeto: Projeto | None) -> list[Documento]:
        return self._documentos.listar(projeto.id) if projeto else []

    def _responder_uma(
        self,
        registro: RegistroRodada,
        pergunta: PerguntaGolden,
        configuracao: Configuracao,
        tentativa: int,
        perguntas: Sequence[PerguntaGolden],
        projetos: dict[str, Projeto],
    ) -> Saida:
        """Uma tentativa: o escopo da configuração, os documentos do projeto dele e o `rastrear`."""
        nomes_projetos = list(dict.fromkeys(p.projeto for p in perguntas))
        nome_projeto = projeto_do_escopo(pergunta, configuracao, nomes_projetos)
        escopo_nomes = tuple(registro.escopos[pergunta.id][configuracao.value])
        indexados = {r.repositorio.nome_completo: r for r in self._catalogo.listar_repositorios()}
        if faltam := [n for n in escopo_nomes if n not in indexados]:
            raise RodadaRecusada(f"Fora do índice durante a rodada: {', '.join(faltam)}")
        projeto = projetos.get(nome_projeto)
        base = Saida(
            pergunta.id, configuracao, tentativa, SituacaoSaida.PENDENTE, self._relogio.agora().isoformat(),
            escopo_nomes, nome_projeto,
        )
        try:
            resposta, consulta = self._responder.rastrear(
                USUARIO_AVALIACAO,
                pergunta.pergunta,
                [indexados[n] for n in escopo_nomes],
                historico=(),
                projeto=projeto,
                documentos=self._documentos_de(projeto),
                versao_perfil=registro.perfil_versao,
                origem=OrigemConsulta.AVALIACAO,
                variante=configuracao.variante,
            )
        except ProvedorIndisponivel as erro:
            return _com_erro(base, SituacaoSaida.PENDENTE, erro)
        except Exception as erro:
            return _com_erro(base, SituacaoSaida.ERRO, erro)
        return Saida.de_consulta(base, consulta, resposta.consulta_id, [f.permalink() for f in resposta.fontes])

    def _fechar(
        self, registro: RegistroRodada, perguntas: Sequence[PerguntaGolden], respondidas: int, erros: int
    ) -> ResumoRodada:
        """Sem pendência em nenhuma configuração, confere o congelamento e fecha a rodada."""
        feitas = ultimas(Saida.de_dict(d) for d in self._armazem.saidas(registro.rodada))
        if _restantes(feitas, perguntas) == 0:
            perfil = self._perfil(registro.perfil_versao)
            registro = registro.conferir(self._fotografar(perguntas, perfil), self._relogio.agora().isoformat())
            self._armazem.gravar_registro(registro.rodada, registro.como_dict())
        return self._resumo(registro, perguntas, respondidas, erros, None)

    def _resumo(self, registro, perguntas, respondidas: int, erros: int, pendente: str | None) -> ResumoRodada:
        feitas = ultimas(Saida.de_dict(d) for d in self._armazem.saidas(registro.rodada))
        return ResumoRodada(
            registro.rodada, respondidas, erros, pendente, _restantes(feitas, perguntas), registro.situacao,
            registro.divergencias,
        )


def _restantes(feitas: dict, perguntas: Sequence[PerguntaGolden]) -> int:
    return sum(
        1
        for p in perguntas
        for c in Configuracao
        if (s := feitas.get((p.id, c))) is None or s.situacao is SituacaoSaida.PENDENTE
    )


def _com_erro(base: Saida, situacao: SituacaoSaida, erro: Exception) -> Saida:
    return replace(base, situacao=situacao, erro=sem_segredos(f"{type(erro).__name__}: {erro}"))
