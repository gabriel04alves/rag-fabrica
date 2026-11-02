"""Jobs em linhas de tabela: pedidos ao worker e sincronizações, com o erro em uma linha e a duração em texto (SPEC-015, SPEC-030)."""

from datetime import timedelta

from rag_fabrica.app.formatters.rotulos import STATUS_JOB, TIPO_JOB
from rag_fabrica.dominio import SOLICITANTE_AGENDA, Job, TipoJob


TAMANHO_DO_ERRO = 160


def duracao(valor: timedelta) -> str:
    """Uma duração curta para o painel de ingestão: segundos, minutos ou horas."""
    segundos = max(int(valor.total_seconds()), 0)
    horas, resto = divmod(segundos, 3600)
    minutos, segundos = divmod(resto, 60)
    if horas:
        return f"{horas} h {minutos} min"
    if minutos:
        return f"{minutos} min {segundos} s"
    return f"{segundos} s"


def resumo_do_erro(erro: str | None) -> str:
    """O erro do worker em uma linha; a cota esgotada da API ganha uma frase em português."""
    if not erro:
        return ""
    if "RESOURCE_EXHAUSTED" in erro or erro.startswith("429"):
        return "Cota da API esgotada (429): o pedido volta a funcionar quando a cota renovar."
    linha = erro.strip().splitlines()[0]
    return linha if len(linha) <= TAMANHO_DO_ERRO else linha[: TAMANHO_DO_ERRO - 1] + "…"


def tabela_jobs(jobs: list[Job]) -> list[dict]:
    return [
        {
            "Job": j.id,
            "Tipo": acao_do_job(j),
            "Pedido": ", ".join(str(v) for v in j.parametros.values()),
            "Status": STATUS_JOB[j.status],
            "Criado em": j.criado_em,
            "Concluído em": j.concluido_em,
            "Resultado ou erro": resumo_do_erro(j.erro) or _resumo(j.resultado),
        }
        for j in jobs
    ]


def tabela_sincronizacoes(jobs: list[Job]) -> list[dict]:
    """Os jobs de sincronização, com o que a diferença fez no índice (SPEC-015)."""
    linhas = []
    for j in jobs:
        r = j.resultado or {}
        if j.erro:
            resumo = resumo_do_erro(j.erro)
        elif r.get("sem_mudancas"):
            resumo = "sem mudanças"
        else:
            resumo = "indexação completa" if r and not r.get("incremental") else ""
        linhas.append(
            {
                "Job": j.id,
                "Repositório": j.parametros.get("repositorio", ""),
                "Pedido por": "agenda" if j.solicitado_por == SOLICITANTE_AGENDA else "manual",
                "Criado em": j.criado_em,
                "Status": STATUS_JOB[j.status],
                "Novos": r.get("chunks_novos"),
                "Atualizados": r.get("chunks_atualizados"),
                "Removidos": r.get("chunks_removidos"),
                "Resultado ou erro": resumo,
            }
        )
    return linhas


def _resumo(resultado: dict | None) -> str:
    if not resultado:
        return ""
    return ", ".join(f"{k}: {v}" for k, v in resultado.items() if k != "erros")


def acao_do_job(job: Job) -> str:
    """O nome da ação na página, a partir do tipo e dos parâmetros do job."""
    if job.tipo is TipoJob.REMOCAO:
        return "remover"
    if job.tipo is TipoJob.INGESTAO and "reprocessar" in job.parametros:
        return "reindexar" if job.parametros["reprocessar"] else "sincronizar"
    return "ingerir" if job.tipo is TipoJob.INGESTAO else TIPO_JOB[job.tipo]
