"""Os casos de uso dos documentos enviados pelo admin (RF04, RF11, RF15).

O app só confere o formato e guarda o original; a extração, a máscara e o
embedding ficam com o worker, num job `documento` (RF02). O documento é
guardado uma vez, pelo hash do conteúdo, e vinculado a vários projetos.
"""

from .edicao import (
    DesvincularDocumento,
    EditarDescricao,
    ReindexarDocumento,
    SolicitarRemocaoDocumento,
    VincularDocumento,
)
from .envio import Envio, EnviarDocumento, EnviarVersao
from .formato import FORMATOS_ACEITOS, TAMANHO_MAXIMO, formato_do_arquivo
from .leitura import AbrirDocumento, BaixarOriginal, EstadoDocumento, ListarDocumentos

__all__ = [
    "FORMATOS_ACEITOS",
    "TAMANHO_MAXIMO",
    "AbrirDocumento",
    "BaixarOriginal",
    "DesvincularDocumento",
    "EditarDescricao",
    "EnviarDocumento",
    "EnviarVersao",
    "Envio",
    "EstadoDocumento",
    "ListarDocumentos",
    "ReindexarDocumento",
    "SolicitarRemocaoDocumento",
    "VincularDocumento",
    "formato_do_arquivo",
]
