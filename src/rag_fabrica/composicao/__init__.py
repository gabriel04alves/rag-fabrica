"""Composição: lê o `.env` e liga cada adaptador à sua porta (RNF05).

Só `settings.py` lê configuração. Os segredos saem daqui só para dentro dos
adaptadores, nunca para a interface, o log ou o banco.
"""

from rag_fabrica.composicao import factories
from rag_fabrica.composicao.factories import MODELOS_LOCAIS
from rag_fabrica.composicao.login import (
    GOOGLE_OIDC,
    ID_LOCAL,
    TAMANHO_MINIMO_COOKIE,
    segredos_do_login,
    usuario_local,
)
from rag_fabrica.composicao.servicos_app import FUSO, ServicosApp, montar_app
from rag_fabrica.composicao.servicos_worker import ServicosWorker, montar_worker
from rag_fabrica.composicao.settings import (
    CHAVES,
    VARIAVEIS_ESFORCO,
    VARIAVEIS_PAPEL,
    Configuracao,
    ConfiguracaoInvalida,
    ModoLogin,
    Provedor,
    TipoEmbedder,
    carregar_configuracao,
)

__all__ = [
    "CHAVES",
    "FUSO",
    "GOOGLE_OIDC",
    "ID_LOCAL",
    "MODELOS_LOCAIS",
    "TAMANHO_MINIMO_COOKIE",
    "VARIAVEIS_ESFORCO",
    "VARIAVEIS_PAPEL",
    "Configuracao",
    "ConfiguracaoInvalida",
    "ModoLogin",
    "Provedor",
    "ServicosApp",
    "ServicosWorker",
    "TipoEmbedder",
    "carregar_configuracao",
    "factories",
    "montar_app",
    "montar_worker",
    "segredos_do_login",
    "usuario_local",
]
