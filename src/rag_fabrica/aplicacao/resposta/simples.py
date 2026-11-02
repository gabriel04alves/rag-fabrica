"""O modo simples do `responder`: uma busca e uma chamada (SPEC-001 a SPEC-038).

Sem trecho abaixo do limiar, o sistema se abstém sem chamar a resposta; com
trechos que não respondem, o modelo abre com o marcador, e a resposta vira
abstenção (RF14). Os auxiliares da busca e das fontes servem também ao modo
multiagente (SPEC-039).
"""

import math
import re
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace

from rag_fabrica.aplicacao.resposta.chamadas import Chamadas
from rag_fabrica.aplicacao.resposta.prompt import (
    INSTRUCOES,
    INSTRUCOES_REESCRITA,
    MARCADOR_ABSTENCAO,
    MARCADOR_POLITICA,
    com_politica,
    hash_instrucoes,
    montar_conteudo,
)
from rag_fabrica.aplicacao.segredos import contem_segredo
from rag_fabrica.dominio import (
    ClasseAtivo,
    Documento,
    Fonte,
    Mensagem,
    OrigemAbstencao,
    Perfil,
    Projeto,
    RepositorioIndexado,
    Resposta,
    TipoFonte,
    Trecho,
    separar_diagramas,
)
from rag_fabrica.dominio.resposta.agentes import Estilo, ModoResposta, PapelAgente
from rag_fabrica.dominio.resposta.depuracao import EventoDepuracao, TipoEvento
from rag_fabrica.dominio.resposta.ramos import sem_ramo_no_texto
from rag_fabrica.portas import CadeiaModelos, Embedder, IndiceVetorial, ModeloEscolhido

RECUSA_DA_POLITICA = "Essa pergunta está fora da política de resposta definida para o sistema."

RESPOSTA_SEM_TRECHOS = (
    "Não encontrei nos repositórios do escopo evidência suficiente para responder a essa pergunta."
)

# O comportamento fixo do modo simples, para o registro de cada consulta (RNF03).
def hash_simples(politica: str = "") -> str:
    """Com política, entra a moldura; o texto é identificado pela versão do perfil (SPEC-017)."""
    return hash_instrucoes(INSTRUCOES_REESCRITA, INSTRUCOES, politica=politica)


HASH_SIMPLES = hash_simples()

_CITACAO = re.compile(r"\[(\d+)\]")
# O modelo às vezes junta citações, como "[5, 7, 8]"; vira "[5][7][8]" antes de renumerar.
_CITACAO_EM_LISTA = re.compile(r"\[(\d+(?:\s*,\s*\d+)+)\]")


@dataclass(frozen=True)
class Pedido:
    """O que uma estratégia recebe do `Responder`, depois da reescrita."""

    pergunta: str  # como veio, para o alerta de segredo
    busca: str  # a reescrita, com histórico; senão, a pergunta
    escopo: Sequence[RepositorioIndexado]
    documentos: Sequence[Documento]
    perfil: Perfil
    ramos_padrao: Mapping[str, str]
    historico: Sequence[Mensagem] = ()
    estilo: Estilo = Estilo.DIDATICO
    # O modelo do perfil, para o papel fora do mapa.
    padrao: ModeloEscolhido | None = None
    # As cadeias do mapa da versão do perfil, montadas uma vez por pergunta (SPEC-026).
    cadeias: Mapping[PapelAgente, CadeiaModelos] = field(default_factory=dict)
    # O ramo do catálogo que a pergunta nomeia: a busca de arquivos fica nele (SPEC-044).
    ramo: str | None = None

    def modelo(self, papel: PapelAgente) -> CadeiaModelos | ModeloEscolhido:
        """A cadeia do papel no mapa; sem ela, o modelo do perfil."""
        escolhido = self.cadeias.get(papel) or self.padrao
        assert escolhido is not None
        return escolhido


@dataclass
class Registro:
    """O que a consulta acumula até ser registrada, com sucesso ou com erro."""

    pergunta: str
    projeto: Projeto | None
    conversa_id: int | None
    chamadas: Chamadas
    modo: ModoResposta = ModoResposta.SIMPLES
    reescrita: str | None = None
    trechos: list[Trecho] = field(default_factory=list)  # a evidência, na ordem da busca
    proximos: list[Trecho] = field(default_factory=list)  # os mais próximos, para a sugestão
    plano: dict | None = None
    veredito: str | None = None
    instrucoes_hash: str | None = None
    ramo: str | None = None  # o ramo que a pergunta nomeia (SPEC-044)
    ramo_situacao: str | None = None  # uma `SituacaoRamo`

    def avisar(self, tipo: TipoEvento, titulo: str, papel: PapelAgente | None = None, **campos) -> None:
        """Um passo para o modo desenvolvedor; sem observador, nada acontece (SPEC-039)."""
        self.chamadas.avisar(EventoDepuracao(tipo, titulo, papel, **campos))


class EstrategiaSimples:
    def __init__(self, embedder: Embedder, indice: IndiceVetorial):
        self._embedder = embedder
        self._indice = indice

    def __call__(self, pedido: Pedido, registro: Registro) -> Resposta:
        politica = pedido.perfil.parametros.politica
        registro.instrucoes_hash = hash_simples(politica)
        registro.trechos, registro.proximos = self.recuperar(
            pedido.busca, pedido.escopo, pedido.documentos, pedido.perfil, pedido.ramo
        )
        registro.avisar(
            TipoEvento.BUSCA, "Busca",
            detalhe=f"{pedido.busca} · {abaixo_do_limiar(registro.trechos, pedido.perfil)}",
            trechos=tuple(registro.trechos),
        )
        if not registro.trechos:
            return Resposta(
                RESPOSTA_SEM_TRECHOS,
                fontes=[],
                fontes_citadas=False,
                abstencao=True,
                origem_abstencao=OrigemAbstencao.LIMIAR,
            )
        # O registro fica na ordem da busca, que o MRR mede (SPEC-031).
        mapas = self.mapas(pedido.escopo, registro.trechos, pedido.ramo)
        if mapas:
            registro.avisar(TipoEvento.BUSCA, "Mapa do repositório", detalhe="contexto, não evidência", trechos=tuple(mapas))
        contexto = em_ordem_cronologica(registro.trechos) + mapas
        geracao = registro.chamadas.gerar(
            PapelAgente.RESPOSTA,
            pedido.modelo(PapelAgente.RESPOSTA),
            com_politica(INSTRUCOES, politica),
            montar_conteudo(
                pedido.busca,
                contexto,
                pedido.ramos_padrao,
                pedido.historico,
                segredo_na_pergunta=contem_segredo(pedido.pergunta),
                ramo=pedido.ramo,
            ),
            pedido.perfil.parametros.temperatura,
            trechos=len(registro.trechos),
        )
        # A recusa da política vem antes da falta de evidência; sem política, o marcador não vale.
        recusa = recusa_da_politica(geracao.texto) if politica else None
        return recusa or abstencao_do_modelo(geracao.texto) or com_fontes(geracao.texto, contexto, pedido.ramos_padrao)

    def mapas(
        self, escopo: Sequence[RepositorioIndexado], trechos: Sequence[Trecho], ramo: str | None = None
    ) -> list[Trecho]:
        """O mapa de cada repositório do escopo que a busca não trouxe (SPEC-038).

        Vai de antemão para o modelo situar a estrutura; não é evidência (a
        abstenção pelo limiar já passou) nem entra no registro da consulta, que
        mede a busca (RF19). Sem distância: não veio da busca. O mapa é do ramo
        padrão: com outro ramo pedido, fica fora, para o diagrama não misturar
        ramos (SPEC-044).
        """
        recuperados = {t.chunk for t in trechos}
        return [
            Trecho(chunk, math.nan)
            for repositorio in com_mapa(escopo, ramo)
            for chunk in self._indice.mapa(repositorio.colecao)
            if chunk not in recuperados
        ]

    def recuperar(
        self,
        pergunta: str,
        escopo: Sequence[RepositorioIndexado],
        documentos: Sequence[Documento],
        perfil: Perfil,
        ramo: str | None = None,
    ) -> tuple[list[Trecho], list[Trecho]]:
        """Os trechos abaixo do limiar e, para a sugestão de autores, os mais próximos de todos.

        Com `ramo`, os arquivos vêm só desse ramo e o citam (SPEC-044).
        """
        k, limiar = perfil.parametros.top_k, perfil.parametros.limiar
        # Com o filtro, o nome do ramo não vai ao embedding: o ramo já está na busca.
        vetor = self._embedder.embeddar_consulta(sem_ramo_no_texto(pergunta, ramo) if ramo else pergunta)
        # Top-k de cada collection; acima do limiar, o trecho não é evidência e
        # fica fora do contexto (RF14).
        todos = buscar_nos_repositorios(self._indice, escopo, vetor, k, limiar, ramo=ramo)
        # A collection de documentos é uma só; o filtro deixa só os do projeto.
        for colecao, ids in por_colecao(documentos).items():
            todos += self._indice.buscar(colecao, vetor, k, documentos=ids)
        origens = len(escopo) + (1 if documentos else 0)
        evidencia = juntar_trechos([t for t in todos if t.distancia <= limiar], k, origens)
        return evidencia, juntar_trechos(todos, k, origens)


def buscar_nos_repositorios(
    indice: IndiceVetorial,
    escopo: Sequence[RepositorioIndexado],
    vetor: list[float],
    k: int,
    limiar: float,
    tipos: Sequence[TipoFonte] | None = None,
    ramo: str | None = None,
) -> list[Trecho]:
    """O top-k de cada collection do escopo, com o principal e a integração primeiro (ADR-0027).

    Com `ramo`, vale o filtro da SPEC-044, e o arquivo cita o ramo pedido. Sem
    ele, a primeira busca deixa de fora os arquivos que só estão em ramos em
    andamento. Eles entram numa segunda busca, com o mesmo vetor, quando a
    primeira não traz nenhum arquivo abaixo do limiar: issue, PR ou commit
    sozinhos não bastam para dizer que o principal tem o conteúdo (SPEC-043).
    """

    def buscar(**filtros) -> list[Trecho]:
        return [t for r in escopo for t in indice.buscar(r.colecao, vetor, k, tipos=tipos, **filtros)]

    if ramo:
        return no_ramo(buscar(ramo=ramo), ramo, escopo)
    estaveis = buscar(em_andamento=False)
    com_arquivo = tipos is None or any(t.e_arquivo for t in tipos)
    if not com_arquivo or any(t.chunk.tipo_fonte.e_arquivo and t.distancia <= limiar for t in estaveis):
        return estaveis
    return estaveis + buscar(em_andamento=True)


def no_ramo(trechos: Sequence[Trecho], ramo: str, escopo: Sequence[RepositorioIndexado]) -> list[Trecho]:
    """O arquivo achado com o filtro cita o ramo pedido, na ponta dele (RF12, SPEC-044).

    A versão está nesse ramo (o filtro conferiu `ramos`), com as mesmas linhas.
    Sem a ponta conhecida, o trecho fica com o ramo que já citava. O mapa é do
    ramo padrão: onde o ramo pedido não é o padrão, sai, para o diagrama não
    misturar ramos.
    """
    pontas = {r.repositorio.nome_completo: {x.nome: x.sha for x in r.ramos} for r in escopo}
    com_o_mapa = {r.repositorio.nome_completo for r in com_mapa(escopo, ramo)}
    citados = []
    for trecho in trechos:
        chunk = trecho.chunk
        if chunk.tipo_fonte is TipoFonte.MAPA and chunk.origem not in com_o_mapa:
            continue
        sha = pontas.get(chunk.origem, {}).get(ramo)
        if chunk.tipo_fonte.e_arquivo and ramo in chunk.ramos and sha:
            trecho = replace(trecho, chunk=replace(chunk, ramo=ramo, sha=sha))
        citados.append(trecho)
    return citados


def com_mapa(escopo: Sequence[RepositorioIndexado], ramo: str | None) -> list[RepositorioIndexado]:
    """Os repositórios cujo mapa vale: sem ramo pedido, todos; com ramo, onde ele é o padrão."""
    if not ramo:
        return list(escopo)
    return [r for r in escopo if any(x.padrao and x.nome == ramo for x in r.ramos)]


def abaixo_do_limiar(trechos: Sequence[Trecho], perfil: Perfil) -> str:
    """O resumo de uma busca para o modo desenvolvedor."""
    parametros = perfil.parametros
    return f"{len(trechos)} trechos abaixo do limiar {parametros.limiar} (top-k {parametros.top_k})"


def por_colecao(documentos: Sequence[Documento]) -> dict[str, list[int]]:
    """Os ids dos documentos de cada collection de documentos."""
    colecoes: dict[str, list[int]] = {}
    for documento in documentos:
        colecoes.setdefault(documento.colecao or "", []).append(documento.id)
    return colecoes


def em_ordem_cronologica(trechos: Sequence[Trecho]) -> list[Trecho]:
    """As posições dos trechos A3 recebem esses mesmos trechos em ordem de data (SPEC-025).

    Os outros ficam onde a busca os pôs. O A3 sem data, de collection anterior
    à SPEC-025, vai para o fim das posições A3.
    """
    a3 = [t for t in trechos if t.chunk.classe is ClasseAtivo.RACIOCINIO]
    cronologicos = iter(sorted(a3, key=lambda t: (not t.chunk.data, t.chunk.data)))
    return [next(cronologicos) if t.chunk.classe is ClasseAtivo.RACIOCINIO else t for t in trechos]


def juntar_trechos(trechos: Sequence[Trecho], k: int, repositorios: int) -> list[Trecho]:
    """Os k mais próximos, sem versões repetidas e sem uma origem dominar (RF06).

    Com todos os ramos, o mesmo caminho e intervalo de linhas pode vir em várias
    versões; fica a mais próxima (revisão da SPEC-024). Com mais de uma origem
    no escopo, nenhuma passa de metade do k, arredondada para cima. A origem é
    o repositório; os documentos do projeto contam como uma só (SPEC-016), e
    `repositorios` conta as origens.
    PENDENTE: o limite é constante no código; pode ir para o perfil (SPEC-017).
    """
    limite = math.ceil(k / 2) if repositorios > 1 else k
    vistos: set[tuple] = set()
    por_repositorio: Counter[str] = Counter()
    juntos: list[Trecho] = []
    for trecho in sorted(trechos, key=lambda t: t.distancia):
        chunk = trecho.chunk
        repositorio = chunk.origem
        chave = (
            repositorio, chunk.documento_id, chunk.parte, chunk.caminho, chunk.linha_inicial, chunk.linha_final
        )
        if chave in vistos or por_repositorio[repositorio] >= limite:
            continue
        vistos.add(chave)
        por_repositorio[repositorio] += 1
        juntos.append(trecho)
        if len(juntos) == k:
            break
    return juntos


def abstencao_do_modelo(texto: str) -> Resposta | None:
    """Abstenção quando o modelo abre com o marcador; o que falta vem depois (RF14).

    Sem fontes: os trechos não sustentam nada, e mostrá-los faria a abstenção
    parecer resposta (RF12). Eles continuam no registro da consulta.
    """
    texto = texto.lstrip()
    if not texto.startswith(MARCADOR_ABSTENCAO):
        return None
    falta = texto.removeprefix(MARCADOR_ABSTENCAO).strip()
    mensagem = f"{RESPOSTA_SEM_TRECHOS}\n\n{falta}" if falta else RESPOSTA_SEM_TRECHOS
    return Resposta(
        mensagem, fontes=[], fontes_citadas=False, abstencao=True, origem_abstencao=OrigemAbstencao.MODELO
    )


def recusa_da_politica(texto: str) -> Resposta | None:
    """Abstenção pela política quando o modelo abre com o marcador de recusa (RF10, RF14).

    Sem fontes, como a abstenção do modelo (RF12): o que foi recuperado não sustenta
    uma recusa. A origem própria separa a recusa da falta de evidência nas métricas.
    Vem antes da conferência de `SEM_EVIDENCIA`.
    """
    texto = texto.lstrip()
    if not texto.startswith(MARCADOR_POLITICA):
        return None
    frase = texto.removeprefix(MARCADOR_POLITICA).strip()
    mensagem = f"{RECUSA_DA_POLITICA}\n\n{frase}" if frase else RECUSA_DA_POLITICA
    return Resposta(
        mensagem, fontes=[], fontes_citadas=False, abstencao=True, origem_abstencao=OrigemAbstencao.POLITICA
    )


def com_fontes(texto: str, trechos: Sequence[Trecho], ramos_padrao: Mapping[str, str]) -> Resposta:
    """Fontes citadas, na ordem em que aparecem, com o texto renumerado (RF12).

    Fontes com o mesmo link viram uma só: dois chunks da mesma issue são uma
    citação da issue. Um número fora dos trechos não vira link.
    """
    fontes: dict[str, Fonte] = {}
    novo_numero: dict[int, int] = {}

    def renumerar(citacao: re.Match) -> str:
        n = int(citacao.group(1))
        if not 1 <= n <= len(trechos):
            return citacao.group(0)
        if n not in novo_numero:
            chunk = trechos[n - 1].chunk
            fonte = chunk.fonte(ramos_padrao.get(chunk.origem, ""))
            fontes.setdefault(fonte.permalink(), fonte)
            novo_numero[n] = list(fontes).index(fonte.permalink()) + 1
        return f"[{novo_numero[n]}]"

    def citar(trecho: str) -> str:
        trecho = _CITACAO_EM_LISTA.sub(
            lambda lista: "".join(f"[{n.strip()}]" for n in lista.group(1).split(",")), trecho
        )
        return _CITACAO.sub(renumerar, trecho)

    # Dentro do diagrama, um nó `A[1]` não é citação: o bloco fica como veio (RF07).
    texto = "".join(
        segmento.bruto if segmento.diagrama else citar(segmento.bruto)
        for segmento in separar_diagramas(texto)
    )
    if fontes:
        return Resposta(texto, list(fontes.values()))
    # O modelo não citou: mostra o que foi consultado, para manter a fonte (RF12).
    consultadas: dict[str, Fonte] = {}
    for trecho in trechos:
        chunk = trecho.chunk
        fonte = chunk.fonte(ramos_padrao.get(chunk.origem, ""))
        consultadas.setdefault(fonte.permalink(), fonte)
    return Resposta(texto, list(consultadas.values()), fontes_citadas=False)
