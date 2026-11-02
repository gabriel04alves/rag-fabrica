"""API pública do contexto ingestao."""

from rag_fabrica.dominio.ingestao.ativo import (
    Ativo,
)
from rag_fabrica.dominio.ingestao.autoria import (
    SEM_CONTA,
    AUTORES_POR_CAMINHO,
    handle,
    e_bot,
    Contribuicao,
    contribuicoes,
    autores_por_caminho,
)
from rag_fabrica.dominio.ingestao.captura import (
    Arquivo,
    Captura,
    Comentario,
    Discussao,
    MensagemCommit,
)
from rag_fabrica.dominio.ingestao.chunk import (
    Chunk,
    RepositorioIndexado,
    ResultadoIngestao,
    Estimativa,
)
from rag_fabrica.dominio.ingestao.diferenca import (
    DiferencaIndice,
    diferenca_do_indice,
)
from rag_fabrica.dominio.ingestao.documentos import (
    CLASSES_DE_DOCUMENTO,
    ORIGEM_DOCUMENTOS,
    DESCRICAO_MAXIMA,
    ROTA_DOCUMENTO,
    FormatoDocumento,
    FormatoRecusado,
    DocumentoSemTexto,
    Parte,
    Documento,
    VersaoDocumento,
)
from rag_fabrica.dominio.ingestao.fontes import (
    TipoFonte,
    Fonte,
)
from rag_fabrica.dominio.ingestao.inventario import (
    MetadadosRepositorio,
    Commit,
    ClasseRamo,
    NOMES_PRINCIPAIS,
    NOMES_INTEGRACAO,
    LIMITE_EM_ANDAMENTO,
    Ramo,
    classificar_ramos,
    ramo_citavel,
    Discussoes,
    Atividade,
    semestre,
    ano,
    atividade_por_periodo,
    LinhaInventario,
)
from rag_fabrica.dominio.ingestao.repositorio import (
    Repositorio,
)

__all__ = [
    "Ativo",
    "SEM_CONTA",
    "AUTORES_POR_CAMINHO",
    "handle",
    "e_bot",
    "Contribuicao",
    "contribuicoes",
    "autores_por_caminho",
    "Arquivo",
    "Captura",
    "Comentario",
    "Discussao",
    "MensagemCommit",
    "Chunk",
    "RepositorioIndexado",
    "ResultadoIngestao",
    "Estimativa",
    "DiferencaIndice",
    "diferenca_do_indice",
    "CLASSES_DE_DOCUMENTO",
    "ORIGEM_DOCUMENTOS",
    "DESCRICAO_MAXIMA",
    "ROTA_DOCUMENTO",
    "FormatoDocumento",
    "FormatoRecusado",
    "DocumentoSemTexto",
    "Parte",
    "Documento",
    "VersaoDocumento",
    "TipoFonte",
    "Fonte",
    "MetadadosRepositorio",
    "Commit",
    "ClasseRamo",
    "NOMES_PRINCIPAIS",
    "NOMES_INTEGRACAO",
    "LIMITE_EM_ANDAMENTO",
    "Ramo",
    "classificar_ramos",
    "ramo_citavel",
    "Discussoes",
    "Atividade",
    "semestre",
    "ano",
    "atividade_por_periodo",
    "LinhaInventario",
    "Repositorio",
]
