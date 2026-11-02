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

from rag_fabrica.aplicacao.resposta.chamadas import Chamadas
from rag_fabrica.aplicacao.resposta.multiagente.ferramentas import Ferramentas
from rag_fabrica.aplicacao.resposta.multiagente.fluxo import TETO_CHAMADAS, EstrategiaMultiagente
from rag_fabrica.aplicacao.resposta.prompt import INSTRUCOES_REESCRITA, montar_reescrita
from rag_fabrica.aplicacao.resposta.ramos import (
    aviso_em_outros,
    aviso_falta_em,
    aviso_fora_do_indice,
    aviso_inexistente,
    aviso_sem_conteudo,
    catalogo_de_ramos,
    fora_do_indice,
    nota_em_andamento,
    ramos_com_conteudo,
    reconhecer,
    sem_o_ramo,
)
from rag_fabrica.aplicacao.segredos import sem_segredos
from rag_fabrica.aplicacao.resposta.estrategia import Pedido, Registro
from rag_fabrica.aplicacao.resposta.recuperacao import em_ordem_cronologica, juntar_trechos
from rag_fabrica.aplicacao.resposta.saida import RESPOSTA_SEM_TRECHOS
from rag_fabrica.aplicacao.resposta.simples import EstrategiaSimples
from rag_fabrica.dominio import (
    Consulta,
    Documento,
    Mensagem,
    OrigemAbstencao,
    Perfil,
    Projeto,
    RepositorioIndexado,
    Resposta,
    Trecho,
    Usuario,
)
from rag_fabrica.dominio.resposta.agentes import Esforco, ModoResposta, PapelAgente, contar_marcas_gerais
from rag_fabrica.dominio.ingestao.autoria import SEM_CONTA
from rag_fabrica.dominio.resposta.depuracao import TipoEvento
from rag_fabrica.dominio.resposta.ramos import RamoReconhecido, SituacaoRamo, sem_ramo_no_texto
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
        if not escopo:
            raise ValueError("O escopo precisa de ao menos um repositório")
        documentos = [d for d in documentos if d.indexado]
        self._exigir_mesmo_embedder(escopo, documentos)
        # Uma leitura só: uma versão criada no meio da pergunta não mistura dois mapas (RNF03).
        if versao_perfil is not None:
            perfil = self._perfis.obter(versao_perfil)
            if perfil is None:
                raise ValueError(f"A versão {versao_perfil} do perfil não existe")
        else:
            perfil = self._perfis.ativo()
            if perfil is None:
                raise RuntimeError("Nenhuma versão do perfil: a composição semeia a primeira")
        inicio = self._relogio.segundos()
        ramos_padrao = {
            r.repositorio.nome_completo: padrao.nome
            for r in escopo
            if (padrao := next((ramo for ramo in r.ramos if ramo.padrao), None))
        }
        multiagente = self._modo is ModoResposta.MULTIAGENTE
        registro = Registro(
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
        try:
            padrao = self._do_perfil(perfil)
            cadeias = self._cadeias(perfil)
            busca = pergunta
            if historico:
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
                busca = " ".join(geracao.texto.split()) or pergunta
                registro.reescrita = busca
            reconhecido = reconhecer(pergunta, registro.reescrita, escopo)
            pedido = Pedido(
                pergunta=pergunta,
                busca=busca,
                escopo=escopo,
                documentos=documentos,
                perfil=perfil,
                ramos_padrao=ramos_padrao,
                historico=historico,
                padrao=padrao,
                cadeias=cadeias,
                ramo=reconhecido.nome if reconhecido and reconhecido.no_catalogo else None,
            )
            estrategia = self._multiagente if multiagente else self._simples
            resposta = estrategia(pedido, registro)
            # Fonte de ramo em andamento: a nota vem do núcleo, nos dois modos (SPEC-043).
            if not resposta.abstencao and (nota := nota_em_andamento(resposta.fontes)):
                resposta = replace(resposta, texto=f"{resposta.texto}\n\n{nota}")
            if reconhecido:
                resposta = self._com_aviso_do_ramo(resposta, reconhecido, pedido, registro)
                registro.avisar(TipoEvento.DECISAO, "Ramo", detalhe=f"{registro.ramo} · {registro.ramo_situacao}")
            if resposta.abstencao and resposta.origem_abstencao is not OrigemAbstencao.POLITICA:
                # Na via do limiar, os mais próximos mesmo acima dele: é onde a pergunta caiu.
                # A recusa da política não aponta ninguém: o tema é o que ela proíbe (SPEC-017).
                resposta = _com_sugestao(resposta, registro.trechos or registro.proximos)
        except Exception as erro:
            # A falha também é dado de uso (KM B4): registra e deixa a exceção seguir.
            self._registrar(usuario, escopo, perfil, inicio, registro, erro=erro)
            if observador:
                falhou = f"{type(erro).__name__}: {erro}"
                registro.avisar(TipoEvento.FIM, "Fim", detalhe=f"{self._resumo(registro, inicio)} · {falhou}")
            raise
        consulta_id = self._registrar(usuario, escopo, perfil, inicio, registro, resposta)
        if observador:
            desfecho = "abstenção" if resposta.abstencao else f"{len(resposta.fontes)} fontes"
            registro.avisar(TipoEvento.FIM, "Fim", detalhe=f"{self._resumo(registro, inicio)} · {desfecho}")
        # O id liga o feedback do chat a esta linha de `consultas` (RF17).
        return replace(resposta, consulta_id=consulta_id)

    def _com_aviso_do_ramo(
        self, resposta: Resposta, reconhecido: RamoReconhecido, pedido: Pedido, registro: Registro
    ) -> Resposta:
        """Diz onde está o conteúdo do ramo pedido, sem chamar o LLM (RF14, SPEC-044).

        Na abstenção, uma busca sem o filtro (só embedding e índice) diz em que
        ramos o conteúdo aparece; a abstenção continua no registro.
        """
        registro.ramo = reconhecido.nome
        if not reconhecido.no_catalogo:
            registro.ramo_situacao = SituacaoRamo.INEXISTENTE
            aviso = aviso_inexistente(reconhecido.nome, pedido.escopo)
            return replace(resposta, texto=f"{aviso}\n\n{resposta.texto}")
        texto = resposta.texto
        if faltam := sem_o_ramo(reconhecido.nome, pedido.escopo):
            texto = f"{aviso_falta_em(reconhecido.nome, faltam)}\n\n{texto}"
        # O ramo existe e a regra do ADR-0027 o deixou fora: só os commits e PRs dele estão no índice.
        fora, so_fora = fora_do_indice(reconhecido.nome, pedido.escopo)
        if fora:
            texto = f"{aviso_fora_do_indice(reconhecido.nome, fora)}\n\n{texto}"
        if so_fora:
            registro.ramo_situacao = SituacaoRamo.FORA_DO_INDICE
            return replace(resposta, texto=texto)
        if not resposta.abstencao:
            registro.ramo_situacao = SituacaoRamo.NO_RAMO
            return replace(resposta, texto=texto)
        busca = sem_ramo_no_texto(pedido.busca, reconhecido.nome)
        evidencia, _ = self._simples.recuperar(busca, pedido.escopo, pedido.documentos, pedido.perfil)
        if outros := ramos_com_conteudo(evidencia, reconhecido.nome, catalogo_de_ramos(pedido.escopo)):
            registro.ramo_situacao = SituacaoRamo.EM_OUTRO_RAMO
            aviso = aviso_em_outros(reconhecido.nome, outros)
        else:
            registro.ramo_situacao = SituacaoRamo.SEM_CONTEUDO
            aviso = aviso_sem_conteudo(reconhecido.nome)
        return replace(resposta, texto=f"{texto}\n\n{aviso}")

    def _resumo(self, registro: Registro, inicio: float) -> str:
        """O fim da pergunta no modo desenvolvedor; lê o relógio depois do registro, que não muda."""
        latencia = round((self._relogio.segundos() - inicio) * 1000)
        veredito = f" · veredito {registro.veredito}" if registro.veredito else ""
        return f"{registro.modo.value} · {registro.chamadas.usadas} chamadas{veredito} · {latencia} ms"

    def _do_perfil(self, perfil: Perfil) -> ModeloEscolhido:
        modelo = perfil.parametros.modelo
        return ModeloEscolhido(self._gerador, modelo, modelo)

    def _cadeias(self, perfil: Perfil) -> dict[PapelAgente, CadeiaModelos]:
        """As cadeias do mapa da versão; o provedor sem chave é recusado pelos provedores (RNF05)."""
        mapa = perfil.parametros.modelos
        if mapa is None:
            return {}
        if self._provedores is None:
            raise RuntimeError("O perfil tem mapa de modelos, mas a composição não deu os provedores")
        return {
            papel: CadeiaModelos(tuple(self._provedores.modelo(i) for i in cadeia)) for papel, cadeia in mapa.cadeias
        }

    def _registrar(
        self,
        usuario: Usuario,
        escopo: Sequence[RepositorioIndexado],
        perfil: Perfil,
        inicio: float,
        registro: Registro,
        resposta: Resposta | None = None,
        erro: Exception | None = None,
    ) -> int:
        # O que vai para o banco sai com os segredos mascarados (RF18).
        if resposta is not None:
            resposta = replace(resposta, texto=sem_segredos(resposta.texto))
        geracoes = registro.chamadas.geracoes
        return self._catalogo.registrar_consulta(
            Consulta(
                pergunta=sem_segredos(registro.pergunta),
                repositorios=[r.repositorio.nome_completo for r in escopo],
                trechos=registro.trechos,
                modelo=perfil.parametros.modelo,
                latencia_ms=round((self._relogio.segundos() - inicio) * 1000),
                criada_em=self._relogio.agora(),
                usuario=self._pseudonimizador.pseudonimo(usuario.id),
                perfil_versao=perfil.versao,
                embedder=self._embedder.nome,
                embedder_revisao=self._embedder.revisao,
                embedder_dimensao=self._embedder.dimensao,
                resposta=resposta,
                tokens_entrada=_soma(g.tokens_entrada for g in geracoes),
                tokens_saida=_soma(g.tokens_saida for g in geracoes),
                erro=sem_segredos(f"{type(erro).__name__}: {erro}") if erro else None,
                projeto_id=registro.projeto.id if registro.projeto else None,
                projeto=registro.projeto.nome if registro.projeto else None,
                conversa_id=registro.conversa_id,
                pergunta_reescrita=sem_segredos(registro.reescrita) if registro.reescrita else None,
                modo=registro.modo.value,
                plano=registro.plano,
                veredito=registro.veredito,
                chamadas=registro.chamadas.usadas,
                instrucoes_hash=registro.instrucoes_hash,
                marcas_gerais=contar_marcas_gerais(resposta.texto) if resposta else None,
                ramo=registro.ramo,
                ramo_situacao=registro.ramo_situacao,
                etapas=[
                    replace(e, erro=sem_segredos(e.erro)) if e.erro else e for e in registro.chamadas.etapas
                ],
            )
        )

    def _exigir_mesmo_embedder(
        self, escopo: Sequence[RepositorioIndexado], documentos: Sequence[Documento]
    ) -> None:
        """Vetores de modelos diferentes não se comparam, e a busca erraria sem aviso.

        O nome da collection traz o embedder entre `__` (`nome_colecao`, ADR-0003).
        """
        marca = f"__{self._embedder.nome}__"
        outros = [r.repositorio.nome_completo for r in escopo if marca not in r.colecao]
        outros += [d.nome for d in documentos if marca not in (d.colecao or "")]
        if outros:
            raise ValueError(
                f"Índice gerado por outro modelo de embedding em {', '.join(outros)}: "
                f"refaça o índice com `rag-worker reindexar`."
            )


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


def _soma(valores) -> int | None:
    """Tokens das chamadas; nulo quando nenhuma informou."""
    informados = [v for v in valores if v is not None]
    return sum(informados) if informados else None
