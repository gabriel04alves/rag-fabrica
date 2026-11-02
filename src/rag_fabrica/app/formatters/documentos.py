"""Documentos enviados em linhas de tabela, sem o texto (RF04, RF18, ADR-0022)."""

from rag_fabrica.app.formatters.jobs import resumo_do_erro
from rag_fabrica.app.formatters.rotulos import rotulo_classe
from rag_fabrica.aplicacao.gestao.documentos import EstadoDocumento
from rag_fabrica.dominio import ClasseAtivo, StatusJob


# No upload, a classe aparece pelo nome e pelo código da tese (ADR-0022).
ROTULO_CLASSE_DOCUMENTO = {c: rotulo_classe(c) for c in (ClasseAtivo.DOCUMENTACAO, ClasseAtivo.REUNIOES)}


_SITUACAO_DOCUMENTO = {
    StatusJob.PENDENTE: "na fila",
    StatusJob.EXECUTANDO: "indexando",
    StatusJob.ERRO: "erro",
}


def situacao_documento(estado: EstadoDocumento) -> str:
    if estado.removendo:
        return "removendo"
    job = estado.ultimo_job
    if job and job.status in _SITUACAO_DOCUMENTO:
        return _SITUACAO_DOCUMENTO[job.status]
    return "indexado" if estado.documento.indexado else "sem índice"


def tabela_documentos(
    estados: list[EstadoDocumento], projetos: dict[int, str] | None = None
) -> list[dict]:
    """Os documentos, sem o texto (RF18). Com `projetos` (id: nome), mostra os vínculos."""
    linhas = []
    for e in estados:
        d = e.documento
        linha = {
            "Documento": d.nome,
            "Classe": ROTULO_CLASSE_DOCUMENTO.get(d.classe, d.classe.value),
            "Formato": d.formato.value,
            "Versão": d.versao,
            "Descrição": d.descricao,
        }
        if projetos is not None:
            linha["Projetos"] = ", ".join(sorted(projetos.get(p, str(p)) for p in d.projetos))
        linha |= {
            "Situação": situacao_documento(e),
            "Partes": d.partes or None,
            "Chunks": d.chunks or None,
            "Indexado em": d.indexado_em,
            "Erro": resumo_do_erro(e.erro),
        }
        linhas.append(linha)
    return linhas
