"""Caso de uso `responder`: o mesmo caminho do chat e da avaliação (RF19).

O `Responder` cuida do que vale nos dois modos: escopo, perfil, reescrita,
sugestão de autores na abstenção e registro. A resposta sai da estratégia que a
composição escolheu pela flag `MODO_MULTIAGENTE` (SPEC-039):

- simples: uma busca e uma chamada (`EstrategiaSimples`);
- multiagente: orquestrador, especialistas por classe, compositor e verificador,
  com teto de chamadas (`EstrategiaMultiagente`, ADR-0025).

Com histórico, a primeira chamada reescreve a pergunta como autônoma para a
busca (RF06). Sem histórico, como na avaliação, não há reescrita.
Modelo, temperatura, top-k, limiar e o mapa de modelos por papel vêm da versão
ativa do perfil, lida uma vez por pergunta (SPEC-006, SPEC-026); a rodada de
avaliação fixa a versão. Os documentos do projeto entram no escopo ao lado dos
repositórios, buscados na collection de documentos com o filtro (SPEC-016).
"""

from collections.abc import Sequence
from dataclasses import replace

from rag_fabrica.aplicacao.resposta.base import EstrategiaBase
from rag_fabrica.aplicacao.resposta.chamadas import Chamadas
from rag_fabrica.aplicacao.resposta.multiagente.ferramentas import Ferramentas
from rag_fabrica.aplicacao.resposta.multiagente.fluxo import TETO_CHAMADAS, EstrategiaMultiagente
from rag_fabrica.aplicacao.resposta.prompt import INSTRUCOES_REESCRITA, montar_reescrita
from rag_fabrica.aplicacao.resposta.estrategia import Pedido, Registro
from rag_fabrica.aplicacao.resposta.ramos import com_aviso_do_ramo, nota_em_andamento, reconhecer
from rag_fabrica.aplicacao.resposta.recuperacao import em_ordem_cronologica, juntar_trechos
from rag_fabrica.aplicacao.resposta.registro_consulta import Registrador
from rag_fabrica.aplicacao.resposta.saida import RESPOSTA_SEM_TRECHOS
from rag_fabrica.aplicacao.resposta.simples import EstrategiaSimples
from rag_fabrica.dominio import (
    Documento,
    Consulta,
    Mensagem,
    OrigemAbstencao,
    OrigemConsulta,
    Perfil,
    Projeto,
    RepositorioIndexado,
    Resposta,
    Trecho,
    Usuario,
)
from rag_fabrica.dominio.resposta.agentes import Esforco, ModoResposta, PapelAgente, Variante
from rag_fabrica.dominio.ingestao.autoria import SEM_CONTA
from rag_fabrica.dominio.resposta.depuracao import TipoEvento
from rag_fabrica.dominio.resposta.ramos import RamoReconhecido
from rag_fabrica.portas import (
    CadeiaModelos,
    RegistroConsultas,
    Embedder,
    Gerador,
    IndiceVetorial,
    ModeloEscolhido,
    Observador,
    Perfis,
    ProvedoresGeracao,
    Pseudonimizador,
    Relogio,
)

__all__ = ["RESPOSTA_SEM_TRECHOS", "Responder", "em_ordem_cronologica", "juntar_trechos"]

# Na abstenção, quantas pessoas sugerir (RF14).
MAXIMO_SUGERIDOS = 3

# A reescrita é paráfrase, não criação: temperatura fixa, fora do perfil.
TEMPERATURA_REESCRITA = 0.0


class Responder:
    def __init__(
        self,
        embedder: Embedder,
        indice: IndiceVetorial,
        gerador: Gerador,
        catalogo: RegistroConsultas,
        relogio: Relogio,
        perfis: Perfis,
        pseudonimizador: Pseudonimizador,
        modo: ModoResposta = ModoResposta.SIMPLES,
        provedores: ProvedoresGeracao | None = None,
        teto_chamadas: int = TETO_CHAMADAS,
        fallback: bool = True,
    ):
        self._embedder = embedder
        self._indice = indice
        self._gerador = gerador
        self._catalogo = catalogo
        self._relogio = relogio
        self._perfis = perfis
        self._pseudonimizador = pseudonimizador
        self._modo = modo
        self._provedores = provedores
        self._teto = teto_chamadas
        self._fallback = fallback  # desligado no modo avaliação (RF19, ADR-0028)
        self._simples = EstrategiaSimples(embedder, indice)
        self._multiagente = EstrategiaMultiagente(Ferramentas(embedder, indice), self._simples)
        self._registrador = Registrador(catalogo, relogio, pseudonimizador, embedder)

    def __call__(
        self,
        usuario: Usuario,
        pergunta: str,
        escopo: Sequence[RepositorioIndexado],
        historico: Sequence[Mensagem] = (),
        projeto: Projeto | None = None,
        conversa_id: int | None = None,
        documentos: Sequence[Documento] = (),
        observador: Observador | None = None,
        versao_perfil: int | None = None,
    ) -> Resposta:
        """`documentos` são os do projeto; os ainda não indexados ficam de fora.

        Com `observador`, o modo desenvolvedor acompanha cada passo; a resposta e o
        registro não mudam. Quem confere que só o admin o usa é o `Perguntar` (RF11).
        Com `versao_perfil`, a pergunta usa aquela versão, e não a ativa, como a
        rodada de avaliação (RF19, SPEC-026).
        """
        resposta, _ = self.rastrear(
            usuario, pergunta, escopo, historico, projeto, conversa_id, documentos, observador, versao_perfil
        )
        return resposta

    def rastrear(
        self,
        usuario: Usuario,
        pergunta: str,
        escopo: Sequence[RepositorioIndexado],
        historico: Sequence[Mensagem] = (),
        projeto: Projeto | None = None,
        conversa_id: int | None = None,
        documentos: Sequence[Documento] = (),
        observador: Observador | None = None,
        versao_perfil: int | None = None,
        origem: OrigemConsulta = OrigemConsulta.CHAT,
        variante: Variante = Variante.COMPLETA,
    ) -> tuple[Resposta, Consulta]:
        """O mesmo caminho do chat, devolvendo também a consulta registrada (RF19, SPEC-057).

        A rodada de avaliação guarda a consulta: os trechos por agente, o plano, as
        etapas e o contexto fixo. A `origem` tira a consulta do painel de uso, e a
        `variante` escolhe a configuração; o chat não as muda.
        """
        if not escopo:
            raise ValueError("O escopo precisa de ao menos um repositório")
        documentos = [d for d in documentos if d.indexado]
        _exigir_mesmo_embedder(self._embedder, escopo, documentos)
        perfil = _perfil_da_pergunta(self._perfis, versao_perfil)
        inicio = self._relogio.segundos()
        registro = self._abrir_registro(pergunta, projeto, conversa_id, observador)
        registro.origem = origem
        try:
            pedido, reconhecido = self._pedido(pergunta, escopo, historico, documentos, perfil, registro, variante)
            resposta = self._resposta(pedido, reconhecido, registro)
        except Exception as erro:
            self._registrador.falha(usuario, escopo, perfil, inicio, registro, observador, erro)
            raise
        return self._registrador.sucesso(usuario, escopo, perfil, inicio, registro, resposta, observador)

    def _abrir_registro(
        self, pergunta: str, projeto: Projeto | None, conversa_id: int | None, observador: Observador | None
    ) -> Registro:
        multiagente = self._modo is ModoResposta.MULTIAGENTE
        return Registro(
            pergunta=pergunta,
            projeto=projeto,
            conversa_id=conversa_id,
            # O modo simples não mede cada etapa: o relógio conta só a consulta (RNF09).
            chamadas=(
                Chamadas(self._relogio, self._teto, observador, self._fallback)
                if multiagente
                else Chamadas(observador=observador, fallback=self._fallback)
            ),
        )

    def _pedido(
        self,
        pergunta: str,
        escopo: Sequence[RepositorioIndexado],
        historico: Sequence[Mensagem],
        documentos: Sequence[Documento],
        perfil: Perfil,
        registro: Registro,
        variante: Variante = Variante.COMPLETA,
    ) -> tuple[Pedido, RamoReconhecido | None]:
        """O que a estratégia recebe: modelos do perfil, pergunta (reescrita) e ramo nomeado.

        A Base não reconhece ramo: sem índice, não há aviso nem busca do ramo.
        """
        padrao = ModeloEscolhido(self._gerador, perfil.parametros.modelo, perfil.parametros.modelo)
        cadeias = _cadeias(perfil, self._provedores)
        busca = self._reescrever(pergunta, historico, cadeias, padrao, registro)
        reconhecido = reconhecer(pergunta, registro.reescrita, escopo) if variante.com_indice else None
        pedido = Pedido(
            pergunta=pergunta,
            busca=busca,
            escopo=escopo,
            documentos=documentos,
            perfil=perfil,
            ramos_padrao=_ramos_padrao(escopo),
            historico=historico,
            padrao=padrao,
            cadeias=cadeias,
            ramo=reconhecido.nome if reconhecido and reconhecido.no_catalogo else None,
            variante=variante,
        )
        return pedido, reconhecido

    def _reescrever(
        self,
        pergunta: str,
        historico: Sequence[Mensagem],
        cadeias: dict[PapelAgente, CadeiaModelos],
        padrao: ModeloEscolhido,
        registro: Registro,
    ) -> str:
        """Com histórico, a primeira chamada torna a pergunta autônoma para a busca (RF06)."""
        if not historico:
            return pergunta
        multiagente = self._modo is ModoResposta.MULTIAGENTE
        # No modo simples, a reescrita usa o modelo da resposta, a única outra chamada.
        papel = PapelAgente.REESCRITA if multiagente else PapelAgente.RESPOSTA
        geracao = registro.chamadas.gerar(
            PapelAgente.REESCRITA,
            cadeias.get(papel) or padrao,
            INSTRUCOES_REESCRITA,
            montar_reescrita(historico, pergunta),
            TEMPERATURA_REESCRITA,
            esforco=Esforco.LEVE if multiagente else None,
        )
        registro.reescrita = " ".join(geracao.texto.split()) or pergunta
        return registro.reescrita

    def _resposta(self, pedido: Pedido, reconhecido: RamoReconhecido | None, registro: Registro) -> Resposta:
        """A estrategia escolhida pela flag responde; o núcleo acrescenta notas, aviso do ramo e sugestão."""
        if not pedido.variante.com_indice:
            return EstrategiaBase()(pedido, registro)  # sem índice: sem nota, aviso nem sugestão
        estrategia = self._multiagente if self._modo is ModoResposta.MULTIAGENTE else self._simples
        resposta = estrategia(pedido, registro)
        # Fonte de ramo em andamento: a nota vem do núcleo, nos dois modos (SPEC-043).
        if not resposta.abstencao and (nota := nota_em_andamento(resposta.fontes)):
            registro.notas.append(nota)
            resposta = replace(resposta, texto=f"{resposta.texto}\n\n{nota}")
        if reconhecido:
            fora = pedido.variante.tipos_fora

            def recuperar(busca, escopo, documentos, perfil):
                return self._simples.recuperar(busca, escopo, documentos, perfil, fora=fora)

            resposta = com_aviso_do_ramo(resposta, reconhecido, pedido, registro, recuperar)
            registro.avisar(TipoEvento.DECISAO, "Ramo", detalhe=f"{registro.ramo} · {registro.ramo_situacao}")
        if resposta.abstencao and resposta.origem_abstencao is not OrigemAbstencao.POLITICA:
            # Na via do limiar, os mais próximos mesmo acima dele: é onde a pergunta caiu.
            # A recusa da política não aponta ninguém: o tema é o que ela proíbe (SPEC-017).
            resposta = _com_sugestao(resposta, registro.trechos or registro.proximos)
        return resposta


def _com_sugestao(resposta: Resposta, trechos: Sequence[Trecho]) -> Resposta:
    """Na abstenção, quem trabalhou perto de onde a pergunta caiu (RF14, RF13).

    O conhecimento tácito fica com as pessoas: o sistema aponta para elas, sem
    chamar o LLM de novo. O rótulo de quem não tem conta não ajuda a procurar.
    """
    sugeridos: list[str] = []
    for trecho in trechos:
        for autor in trecho.chunk.autores:
            if autor != SEM_CONTA and autor not in sugeridos:
                sugeridos.append(autor)
    sugeridos = sugeridos[:MAXIMO_SUGERIDOS]
    if not sugeridos:
        return resposta
    texto = f"{resposta.texto}\n\nQuem trabalhou na área: {', '.join(sugeridos)}."
    return replace(resposta, texto=texto, autores_sugeridos=tuple(sugeridos))


def _ramos_padrao(escopo: Sequence[RepositorioIndexado]) -> dict[str, str]:
    """O ramo padrão de cada repositório do escopo, para citar a fonte."""
    return {
        r.repositorio.nome_completo: padrao.nome
        for r in escopo
        if (padrao := next((ramo for ramo in r.ramos if ramo.padrao), None))
    }


def _perfil_da_pergunta(perfis: Perfis, versao_perfil: int | None) -> Perfil:
    """Uma leitura só: uma versão criada no meio da pergunta não mistura dois mapas (RNF03)."""
    if versao_perfil is not None:
        perfil = perfis.obter(versao_perfil)
        if perfil is None:
            raise ValueError(f"A versão {versao_perfil} do perfil não existe")
        return perfil
    perfil = perfis.ativo()
    if perfil is None:
        raise RuntimeError("Nenhuma versão do perfil: a composição semeia a primeira")
    return perfil


def _cadeias(perfil: Perfil, provedores: ProvedoresGeracao | None) -> dict[PapelAgente, CadeiaModelos]:
    """As cadeias do mapa da versão; o provedor sem chave é recusado pelos provedores (RNF05)."""
    mapa = perfil.parametros.modelos
    if mapa is None:
        return {}
    if provedores is None:
        raise RuntimeError("O perfil tem mapa de modelos, mas a composição não deu os provedores")
    return {papel: CadeiaModelos(tuple(provedores.modelo(i) for i in cadeia)) for papel, cadeia in mapa.cadeias}


def _exigir_mesmo_embedder(
    embedder: Embedder, escopo: Sequence[RepositorioIndexado], documentos: Sequence[Documento]
) -> None:
    """Vetores de modelos diferentes não se comparam, e a busca erraria sem aviso.

    O nome da collection traz o embedder entre `__` (`nome_colecao`, ADR-0003).
    """
    marca = f"__{embedder.nome}__"
    outros = [r.repositorio.nome_completo for r in escopo if marca not in r.colecao]
    outros += [d.nome for d in documentos if marca not in (d.colecao or "")]
    if outros:
        raise ValueError(
            f"Índice gerado por outro modelo de embedding em {', '.join(outros)}: "
            f"refaça o índice com `rag-worker reindexar`."
        )
