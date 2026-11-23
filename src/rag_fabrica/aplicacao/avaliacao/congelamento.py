"""A fotografia do índice e o registro da rodada (RF19, RNF03, SPEC-057).

A rodada não começa com job pendente ou em execução: a ingestão mudaria o
índice no meio dela. O congelamento é conferido no fim, não imposto.
"""

from collections.abc import Iterable, Sequence

from rag_fabrica.aplicacao.resposta.base import hash_base
from rag_fabrica.aplicacao.resposta.multiagente.fluxo import hash_multiagente
from rag_fabrica.dominio import Documento, Perfil, StatusJob
from rag_fabrica.dominio.avaliacao import (
    Configuracao,
    Congelamento,
    DocumentoCongelado,
    PerguntaGolden,
    RamoCongelado,
    RegistroRodada,
    RepositorioCongelado,
    escopos,
)
from rag_fabrica.dominio.resposta.agentes import Estilo, PapelAgente
from rag_fabrica.portas import Ambiente, CatalogoRepositorios, Embedder, Fila, IndiceVetorial


class RodadaRecusada(Exception):
    """A rodada não pode começar: fila ativa, perfil sem o compositor ou repositório fora do índice."""


def exigir_fila_parada(fila: Fila) -> None:
    contagem = fila.contar()
    ativos = contagem.get(StatusJob.PENDENTE, 0) + contagem.get(StatusJob.EXECUTANDO, 0)
    if ativos:
        raise RodadaRecusada(f"Há {ativos} job pendente ou em execução: espere a fila esvaziar")


def exigir_perfil(perfil: Perfil) -> None:
    """A Base gera com o primário do compositor: a versão precisa do mapa com ele."""
    mapa = perfil.parametros.modelos
    if mapa is None or mapa.para(PapelAgente.COMPOSITOR) is None:
        raise RodadaRecusada(f"A versão {perfil.versao} do perfil não tem o mapa de modelos com o compositor")


def fotografar(
    repositorios: Iterable[str], catalogo: CatalogoRepositorios, documentos: Sequence[Documento], perfil: Perfil
) -> Congelamento:
    """Os SHAs, os ramos e a collection de cada repositório, os documentos e a versão do perfil."""
    pedidos = set(repositorios)
    indexados = {r.repositorio.nome_completo: r for r in catalogo.listar_repositorios()}
    if faltam := sorted(pedidos - indexados.keys()):
        raise RodadaRecusada(f"Fora do índice: {', '.join(faltam)}")
    return Congelamento(
        repositorios=tuple(
            RepositorioCongelado(
                nome,
                indexados[nome].sha,
                indexados[nome].colecao,
                tuple(
                    RamoCongelado(r.nome, r.sha, r.classe.value if r.classe else None, r.no_indice)
                    for r in indexados[nome].ramos
                ),
            )
            for nome in sorted(pedidos)
        ),
        documentos=tuple(sorted(DocumentoCongelado(d.id, d.versao, d.hash) for d in documentos if d.indexado)),
        perfil_versao=perfil.versao,
    )


def instrucoes_por_configuracao(perfil: Perfil, estilo: Estilo = Estilo.DIDATICO) -> dict[str, str]:
    """O hash das instruções de cada configuração; o Cruzado usa as do agêntico."""
    politica = perfil.parametros.politica
    return {
        c.value: hash_base(politica) if c is Configuracao.BASE else hash_multiagente(estilo, politica, c.variante)
        for c in Configuracao
    }


def registrar_rodada(
    rodada: str,
    iniciada_em: str,
    perguntas: Sequence[PerguntaGolden],
    perfil: Perfil,
    congelamento: Congelamento,
    indice: IndiceVetorial,
    embedder: Embedder,
    ambiente: Ambiente,
) -> RegistroRodada:
    parametros = perfil.parametros
    assert parametros.modelos is not None  # `exigir_perfil` vem antes
    return RegistroRodada(
        rodada=rodada,
        iniciada_em=iniciada_em,
        codigo_sha=ambiente.commit(),
        perfil_versao=perfil.versao,
        limiar=parametros.limiar,
        top_k=parametros.top_k,
        temperatura=parametros.temperatura,
        modelos=parametros.modelos.como_dict(),
        instrucoes=instrucoes_por_configuracao(perfil),
        bibliotecas=ambiente.bibliotecas(),
        hnsw={r.colecao: indice.configuracao(r.colecao) for r in congelamento.repositorios},
        embedder={"nome": embedder.nome, "revisao": embedder.revisao, "dimensao": embedder.dimensao},
        coleta_discussoes={r.nome: ambiente.coleta_discussoes(r.nome) for r in congelamento.repositorios},
        escopos={
            pergunta: {c.value: list(repos) for c, repos in por_config.items()}
            for pergunta, por_config in escopos(perguntas).items()
        },
        congelamento=congelamento,
        politica=parametros.politica or None,
    )
