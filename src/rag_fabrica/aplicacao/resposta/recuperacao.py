"""A busca nos repositórios: limiar, junção dos trechos e ordem cronológica (RF06, RF14, SPEC-043)."""

import math
from collections import Counter
from collections.abc import Sequence
from dataclasses import replace

from rag_fabrica.dominio import ClasseAtivo, Documento, Perfil, RepositorioIndexado, TipoFonte, Trecho
from rag_fabrica.portas import IndiceVetorial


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
