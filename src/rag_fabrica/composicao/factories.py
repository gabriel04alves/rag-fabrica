"""Fábricas: criam cada adaptador a partir da configuração (RNF05, ADR-0021, ADR-0023).

O app e o worker as chamam pelo módulo (`factories.embedder(config)`), para que
os testes troquem uma fábrica sem tocar o resto da montagem.
"""

from rag_fabrica.adaptadores.documentos import ArmazemEmDisco
from rag_fabrica.adaptadores.embedder_local import EmbedderEmbeddingGemma, EmbedderHarrier
from rag_fabrica.adaptadores.gemini import EmbedderGemini, GeradorGemini, cliente_gemini
from rag_fabrica.adaptadores.openai_compativel import URL_GROQ, URL_OLLAMA, GeradorOpenAICompativel
from rag_fabrica.adaptadores.provedores import ProvedoresConfigurados
from rag_fabrica.adaptadores.sqlite import CatalogoSqlite, DocumentosSqlite, FilaSqlite
from rag_fabrica.composicao.settings import Configuracao, Provedor, TipoEmbedder
from rag_fabrica.dominio import ProvedorGeracao
from rag_fabrica.portas import Embedder, Gerador

# Os embedders locais (ADR-0023): id no Hugging Face, revisão dos pesos fixada
# num commit e dimensão. Trocar a revisão é trocar de modelo, e o índice tem
# de ser refeito (`rag-worker reindexar`).
MODELOS_LOCAIS = {
    EmbedderEmbeddingGemma: ("google/embeddinggemma-2", "914f7f89142e33e77833254d9c9b90c3cef7303b", 768),
    EmbedderHarrier: ("microsoft/harrier-oss-v1-0.6b", "f9b9dc8d367d443f2479d27aa5d8d2850c0774ee", 1024),
}


def catalogo(config: Configuracao) -> CatalogoSqlite:
    return CatalogoSqlite(config.dir_dados / "catalogo.db")


def fila(config: Configuracao) -> FilaSqlite:
    return FilaSqlite(
        config.dir_dados / "catalogo.db",
        max_executando=config.ingestoes_simultaneas,
        limite_ativos=config.fila_maxima,
    )


def documentos(config: Configuracao) -> DocumentosSqlite:
    return DocumentosSqlite(config.dir_dados / "catalogo.db")


def armazem(config: Configuracao) -> ArmazemEmDisco:
    # O original fica na camada bruta, ao lado dos clones (ADR-0009).
    return ArmazemEmDisco(config.dir_dados / "bruto")


def embedder(config: Configuracao) -> Embedder:
    """O mesmo embedder no app e no worker: a consulta usa o modelo do índice."""
    if config.embedder is TipoEmbedder.GEMINI:
        return EmbedderGemini(cliente_gemini(config.gemini_api_key))
    classe = EmbedderHarrier if config.embedder is TipoEmbedder.HARRIER else EmbedderEmbeddingGemma
    modelo, revisao, dimensao = MODELOS_LOCAIS[classe]
    return classe(modelo, revisao, dimensao, threads=config.embedder_threads)


def gerador_gemini(config: Configuracao) -> GeradorGemini:
    """O gerador do perfil, na Gemini."""
    return GeradorGemini(cliente_gemini(config.gemini_api_key))


def provedores(config: Configuracao, gemini: Gerador) -> ProvedoresConfigurados:
    """Os provedores de geração, com a chave entregue aqui e nunca exibida (ADR-0018, RNF05).

    A Gemini usa o gerador do perfil; o Ollama não tem chave e conta como configurado.
    """
    return ProvedoresConfigurados(
        [
            (ProvedorGeracao(Provedor.GEMINI.value, "GEMINI_API_KEY", True), lambda: gemini),
            (
                ProvedorGeracao(Provedor.GROQ.value, "GROQ_API_KEY", config.groq_api_key is not None),
                lambda: GeradorOpenAICompativel(URL_GROQ, config.groq_api_key, Provedor.GROQ),
            ),
            (
                ProvedorGeracao(Provedor.OLLAMA.value, None, True),
                lambda: GeradorOpenAICompativel(config.ollama_url, None, Provedor.OLLAMA),
            ),
        ]
    )
