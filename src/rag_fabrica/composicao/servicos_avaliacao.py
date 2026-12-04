"""Serviços da avaliação: validação do golden, rodada, julgamento e relatórios (SPEC-057).

A avaliação só lê o índice (RF19): nada aqui monta a ingestão nem o worker, e o
import-linter confere.
"""

from pathlib import Path

from rag_fabrica.adaptadores.avaliacao import ArquivosAvaliacao
from rag_fabrica.adaptadores.chroma import IndiceChroma
from rag_fabrica.adaptadores.openai_compativel import URL_GROQ
from rag_fabrica.adaptadores.sistema.ambiente import AmbienteLocal
from rag_fabrica.adaptadores.sistema.pseudonimo import PseudonimizadorHmac
from rag_fabrica.adaptadores.sistema.relogio import RelogioSistema
from rag_fabrica.adaptadores.sqlite import PerfisSqlite
from rag_fabrica.adaptadores.sqlite.uso import LeituraUsoSqlite
from rag_fabrica.aplicacao.avaliacao.estimativa import EstimarRodada
from rag_fabrica.aplicacao.avaliacao.julgamento import JulgarRodada
from rag_fabrica.aplicacao.avaliacao.relatorio import GerarRelatorio
from rag_fabrica.aplicacao.avaliacao.rodada import RodarAvaliacao
from rag_fabrica.aplicacao.avaliacao.uso import RelatorioDeUso
from rag_fabrica.aplicacao.avaliacao.validacao import ValidarGolden
from rag_fabrica.aplicacao.resposta.responder import Responder
from rag_fabrica.composicao import factories
from rag_fabrica.composicao.settings import Configuracao, ConfiguracaoInvalida
from rag_fabrica.dominio.resposta.agentes import ModoResposta


def montar_validacao(config: Configuracao) -> ValidarGolden:
    """Sem embedder: a validação só lê os chunks do índice."""
    return ValidarGolden(
        armazem(config),
        factories.catalogo(config),
        IndiceChroma(config.dir_dados / "chroma"),
        factories.documentos(config),
    )


def armazem(config: Configuracao) -> ArquivosAvaliacao:
    """O golden versionado e as rodadas no volume, ao lado do índice (`RAG_DIR_DADOS/avaliacao`)."""
    return ArquivosAvaliacao(config.golden, config.dir_dados / "avaliacao")


def montar_rodada(config: Configuracao) -> RodarAvaliacao:
    """O mesmo `Responder` do app, no modo multiagente e sem fallback entre modelos (RF19, ADR-0028).

    Carrega o embedder, como o app e o worker: a rodada roda com os dois parados.
    """
    if not config.sal_pseudonimo:
        raise ConfiguracaoInvalida("Defina RAG_SAL_PSEUDONIMO no .env (veja o .env.example)")
    catalogo = factories.catalogo(config)
    relogio = RelogioSistema()
    perfis = PerfisSqlite(config.dir_dados / "catalogo.db")
    indice = IndiceChroma(config.dir_dados / "chroma")
    embedder = factories.embedder(config)
    gemini = factories.gerador_gemini(config)
    responder = Responder(
        embedder=embedder,
        indice=indice,
        gerador=gemini,
        catalogo=catalogo,
        relogio=relogio,
        perfis=perfis,
        pseudonimizador=PseudonimizadorHmac(config.sal_pseudonimo),
        modo=ModoResposta.MULTIAGENTE,
        provedores=factories.provedores(config, gemini),
        fallback=False,
    )
    return RodarAvaliacao(
        armazem(config),
        responder,
        catalogo,
        factories.documentos(config),
        perfis,
        factories.fila(config),
        indice,
        embedder,
        AmbienteLocal(Path.cwd(), config.dir_dados / "bruto"),
        relogio,
    )


def montar_estimativa(config: Configuracao) -> EstimarRodada:
    """Sem embedder nem índice: só o golden, as saídas e o perfil."""
    return EstimarRodada(armazem(config), PerfisSqlite(config.dir_dados / "catalogo.db"))


def montar_relatorio(config: Configuracao) -> GerarRelatorio:
    """Sem embedder, índice nem LLM: só o golden, as saídas e o cache dos julgamentos."""
    return GerarRelatorio(armazem(config))


def juiz(config: Configuracao):
    """O juiz do RAGAS, com a chave do provedor; importado só aqui, porque o RAGAS é pesado.

    A chave vai direto ao adaptador e nunca sai dele (RNF05).
    """
    from rag_fabrica.adaptadores.ragas import URL_GEMINI_OPENAI, JuizRagas

    provedor, _, modelo = config.modelo_juiz.partition(":")
    if provedor == "groq":
        if not config.groq_api_key:
            raise ConfiguracaoInvalida("Defina GROQ_API_KEY no .env para o juiz na Groq (veja o .env.example)")
        return JuizRagas(provedor, modelo, URL_GROQ, config.groq_api_key)
    return JuizRagas(provedor, modelo, URL_GEMINI_OPENAI, config.gemini_api_key)


def montar_julgamento(config: Configuracao) -> JulgarRodada:
    """O juiz do RAGAS sobre as saídas guardadas; sem embedder nem índice."""
    return JulgarRodada(armazem(config), juiz(config), PerfisSqlite(config.dir_dados / "catalogo.db"), RelogioSistema())


def montar_uso(banco: Path) -> RelatorioDeUso:
    """A cópia do `catalogo.db` do teste, aberta só para leitura; não usa o `.env`."""
    return RelatorioDeUso(LeituraUsoSqlite(banco))
