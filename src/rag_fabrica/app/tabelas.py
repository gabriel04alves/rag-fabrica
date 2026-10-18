"""Converte entidades em linhas de tabela para `st.dataframe`, sem Streamlit."""

from rag_fabrica.dominio import Atividade, Job, LinhaInventario


def _periodos(atividades: dict[str, Atividade]) -> str:
    return " · ".join(f"{p}: {a.commits}/{a.contribuidores}" for p, a in atividades.items())


def tabela_inventario(linhas: list[LinhaInventario]) -> list[dict]:
    return [
        {
            "Repositório": l.repositorio.nome_completo,
            "Visibilidade": l.visibilidade,
            "Linguagem": l.linguagem or "",
            "Arquivos": l.arquivos,
            "Linhas de código": l.linhas_codigo,
            "README": l.tem_readme,
            "Docs": l.tem_docs,
            "ADR": l.tem_adr,
            "Issues (3+ coment.)": l.issues_discutidas,
            "PRs (3+ coment.)": l.prs_discutidos,
            "Primeiro commit": l.primeiro_commit.date() if l.primeiro_commit else None,
            "Último commit": l.ultimo_commit.date() if l.ultimo_commit else None,
            "Ramos": l.ramos,
            "Ramo padrão": l.ramo_padrao or "",
            "Ramo mais recente": l.ramo_mais_recente or "",
            "SHA": (l.sha or "")[:7],
            "Semestres (commits/contribuidores)": _periodos(l.semestres),
            "Anos (commits/contribuidores)": _periodos(l.anos),
            "Erro": l.erro or "",
        }
        for l in linhas
    ]


def tabela_jobs(jobs: list[Job]) -> list[dict]:
    return [
        {
            "Job": j.id,
            "Tipo": j.tipo.value,
            "Pedido": ", ".join(str(v) for v in j.parametros.values()),
            "Status": j.status.value,
            "Criado em": j.criado_em,
            "Concluído em": j.concluido_em,
            "Resultado ou erro": j.erro or _resumo(j.resultado),
        }
        for j in jobs
    ]


def _resumo(resultado: dict | None) -> str:
    if not resultado:
        return ""
    return ", ".join(f"{k}: {v}" for k, v in resultado.items() if k != "erros")
