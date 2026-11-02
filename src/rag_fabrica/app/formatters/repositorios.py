"""Repositórios em linhas de tabela: a organização, a situação no índice e os ramos (SPEC-030, SPEC-043, SPEC-049)."""

from rag_fabrica.app.formatters.jobs import acao_do_job, resumo_do_erro
from rag_fabrica.app.formatters.rotulos import NOME_CLASSE, STATUS_JOB
from rag_fabrica.dominio import ClasseRamo, EstadoRepositorio, LinhaInventario, Ramo


def _situacao(estado: EstadoRepositorio) -> str:
    partes = []
    if estado.pausado:
        partes.append("pausado")
    if estado.ocupado:
        partes.append(STATUS_JOB[estado.ultimo_job.status])
    if not partes:
        partes.append("ativo" if estado.indexado else "fora do índice")
    return ", ".join(partes)


def tabela_repositorios(estados: list[EstadoRepositorio]) -> list[dict]:
    linhas = []
    for e in estados:
        indexado, job = e.indexado, e.ultimo_job
        padrao = next((r for r in indexado.ramos if r.padrao), None) if indexado else None
        linhas.append(
            {
                "Repositório": e.repositorio.nome_completo,
                "Situação": _situacao(e),
                "Ramos": len(indexado.ramos) if indexado else None,
                "Ponta do ramo padrão": f"{padrao.nome}@{(padrao.sha or '')[:7]}" if padrao else "",
                "Ingerido em": indexado.ingerido_em if indexado else None,
                "Chunks por classe": " · ".join(
                    f"{NOME_CLASSE[c]}: {n}" for c, n in sorted(indexado.chunks_por_classe.items())
                ) if indexado else "",
                "Último job": f"{acao_do_job(job)} ({STATUS_JOB[job.status]})" if job else "",
                # O último progresso fica visível também depois de um erro (SPEC-029, RNF02).
                "Progresso": job.progresso.descricao if job and job.progresso else "",
                "Erro": resumo_do_erro(e.erro),
            }
        )
    return linhas


# O que o levantamento leu sem erro e ainda não está no índice: pode ser ingerido (SPEC-049).
DISPONIVEL = "disponível para ingerir"


FORA_DO_INDICE = "fora do índice"


def tabela_da_organizacao(inventario: list[LinhaInventario], estados: list[EstadoRepositorio]) -> list[dict]:
    """Toda a organização numa tabela: o índice primeiro, depois o resto, por nome (SPEC-030).

    Junta o levantamento (linguagem, tamanho, último commit) e o estado no índice.
    As métricas do levantamento por período e por discussão ficam no CSV.
    """
    no_indice = {e.repositorio.nome_completo: linha for e, linha in zip(estados, tabela_repositorios(estados))}
    levantamento = {l.repositorio.nome_completo: l for l in inventario}
    indexados = {e.repositorio.nome_completo for e in estados if e.indexado}
    linhas = []
    for nome in sorted(set(no_indice) | set(levantamento), key=lambda n: (n not in indexados, n)):
        estado, l = no_indice.get(nome, {}), levantamento.get(nome)
        linhas.append(
            {
                "Repositório": nome,
                "Situação": estado.get("Situação") or (
                    FORA_DO_INDICE if l is None or l.erro else DISPONIVEL
                ),
                "Linguagem": (l.linguagem or "") if l else "",
                "Linhas de código": l.linhas_codigo if l else None,
                "Último commit": l.ultimo_commit if l and l.ultimo_commit else None,
                "Ramos": estado.get("Ramos"),
                "Ponta do ramo padrão": estado.get("Ponta do ramo padrão", ""),
                "Ingerido em": estado.get("Ingerido em"),
                "Chunks por classe": estado.get("Chunks por classe", ""),
                "Último job": estado.get("Último job", ""),
                "Progresso": estado.get("Progresso", ""),
                "Erro": estado.get("Erro") or resumo_do_erro(l.erro if l else None),
            }
        )
    return linhas


_CLASSE_RAMO = {
    ClasseRamo.PRINCIPAL: "principal",
    ClasseRamo.INTEGRACAO: "integração",
    ClasseRamo.EM_ANDAMENTO: "em andamento",
}


def tabela_ramos(ramos: list[Ramo]) -> list[dict]:
    """A ponta de cada ramo na última ingestão, para reproduzir o índice (RNF03).

    A classe e "No índice" mostram a regra do ADR-0027; o ramo registrado antes
    da SPEC-043 fica sem classe.
    """
    return [
        {
            "Ramo": r.nome,
            "Padrão": r.padrao,
            "Classe": _CLASSE_RAMO.get(r.classe, ""),
            "No índice": r.no_indice,
            "SHA da ponta": r.sha or "",
            "Último commit": r.ultimo_commit,
        }
        for r in ramos
    ]


def titulo_dos_ramos(ramos: list[Ramo]) -> str:
    """Quantos ramos há e, se algum ficou fora, quantos entraram no índice (SPEC-043)."""
    no_indice = sum(r.no_indice for r in ramos)
    return f"Ramos ({len(ramos)})" if no_indice == len(ramos) else f"Ramos ({len(ramos)}, {no_indice} no índice)"
