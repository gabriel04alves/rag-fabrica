"""As conferências que os casos de uso dos documentos repetem: documento, projeto, fila e descrição (RF04, RF18)."""

from rag_fabrica.aplicacao.segredos import sem_segredos
from rag_fabrica.dominio import DESCRICAO_MAXIMA, Documento, Job, TipoJob, Usuario
from rag_fabrica.portas import CatalogoProjetos, Documentos, Fila, Relogio


def exigir_documento(documentos: Documentos, documento_id: int) -> Documento:
    documento = documentos.obter(documento_id)
    if documento is None:
        raise ValueError(f"Documento {documento_id} não existe")
    return documento


def exigir_projeto(catalogo: CatalogoProjetos, projeto_id: int) -> None:
    if not any(p.id == projeto_id for p in catalogo.listar_projetos()):
        raise ValueError(f"Projeto {projeto_id} não existe")


def enfileirar(
    fila: Fila, relogio: Relogio, usuario: Usuario, documento: Documento, tipo: TipoJob = TipoJob.DOCUMENTO
) -> Job:
    return fila.enfileirar(tipo, {"documento_id": documento.id}, usuario.id, relogio.agora())


def conferir_descricao(descricao: str) -> str:
    """Opcional, curta e sem segredos: ela aparece na tela e vai para o índice (RF18)."""
    descricao = " ".join(descricao.split())
    if len(descricao) > DESCRICAO_MAXIMA:
        raise ValueError(f"A descrição passa de {DESCRICAO_MAXIMA} caracteres")
    return sem_segredos(descricao)


def exigir_sem_remocao(fila: Fila, documento: Documento) -> Job | None:
    """O último job do documento; recusa se a remoção está na fila."""
    ultimo = fila.ultimos_por_documento().get(documento.id)
    if ultimo is not None and ultimo.ativo and ultimo.tipo is TipoJob.REMOCAO_DOCUMENTO:
        raise ValueError(f"{documento.nome} está sendo removido")
    return ultimo
