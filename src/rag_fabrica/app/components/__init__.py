"""Peças reutilizáveis do Streamlit: ícones, campos, navegação, tabela e estados da tela (SPEC-030)."""

from rag_fabrica.app.components.icones import (
    ICONES,
    SELO_GERAL,
    com_selos,
)
from rag_fabrica.app.components.campos import (
    CAMPOS,
    ESCOLHA,
    ESCOLHAS,
    rotulo,
)
from rag_fabrica.app.components.navegacao import (
    CHAT,
    PAGINAS_ADMIN,
    PERFIL,
    configuracoes,
    menu_da_conta,
)
from rag_fabrica.app.components.tabela import (
    COR_DISPONIVEL,
    COR_FORA,
    COR_NO_INDICE,
    DISPONIVEL,
    FORA_DO_INDICE,
    VAZIO,
    colorir_situacao,
    colunas_de_data,
    cor_da_situacao,
    tabela,
)
from rag_fabrica.app.components.estados import (
    aviso_modo_local,
    confirmar_remocao,
    estado_vazio,
    falha,
)

__all__ = [
    "CAMPOS",
    "CHAT",
    "COR_DISPONIVEL",
    "COR_FORA",
    "COR_NO_INDICE",
    "DISPONIVEL",
    "ESCOLHA",
    "ESCOLHAS",
    "FORA_DO_INDICE",
    "ICONES",
    "PAGINAS_ADMIN",
    "PERFIL",
    "SELO_GERAL",
    "VAZIO",
    "aviso_modo_local",
    "colorir_situacao",
    "colunas_de_data",
    "com_selos",
    "configuracoes",
    "confirmar_remocao",
    "cor_da_situacao",
    "estado_vazio",
    "falha",
    "menu_da_conta",
    "rotulo",
    "tabela",
]
