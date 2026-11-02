"""Um repositório com um ativo de cada tipo de fonte, para os testes do modo multiagente."""

from dataclasses import replace
from datetime import UTC, datetime

from rag_fabrica.dominio import ClasseAtivo, RepositorioIndexado, TipoFonte
from tests import fakes

COLECAO = "repo-fabrica-ifc-portal__falso-64__janela-60-15"
OUTRA = "repo-fabrica-ifc-api__falso-64__janela-60-15"


def _a3(caminho, texto, tipo, data):
    return replace(fakes.chunk(caminho, texto, ClasseAtivo.RACIOCINIO, tipo), data=data)


CODIGO = replace(fakes.chunk("src/login.py", "def login token jwt autenticar usuario"), autores=("@ana",))
DOC = fakes.chunk("README.md", "login token jwt documentacao como rodar", ClasseAtivo.DOCUMENTACAO)
ISSUE = _a3("issues/7", "Issue #7: por que jwt no login token", TipoFonte.ISSUE, "2024-05-02")
COMMIT = _a3("commit/abc1234", "trocar sessao por jwt token login", TipoFonte.COMMIT, "2024-04-10")
AUTORIA = replace(
    fakes.chunk("autoria/src", "Autoria de src/: @ana e @bruno no login token", ClasseAtivo.AUTORIA, TipoFonte.AUTORIA),
    autores=("@ana", "@bruno"),
)
MAPA = fakes.chunk("mapa", "Mapa do repositório: src/ login.py README.md", ClasseAtivo.CODIGO, TipoFonte.MAPA)
LINHA_1 = replace(
    _a3("linha-do-tempo/2024-03/2024-08", "Linha do tempo março a agosto", TipoFonte.LINHA_DO_TEMPO, "2024-03-01"),
    linha_inicial=1, linha_final=10,
)
LINHA_2 = replace(
    _a3("linha-do-tempo/2024-09/2025-01", "Linha do tempo setembro a janeiro", TipoFonte.LINHA_DO_TEMPO, "2024-09-01"),
    linha_inicial=11, linha_final=20,
)
TODOS = [CODIGO, DOC, ISSUE, COMMIT, AUTORIA, MAPA, LINHA_2, LINHA_1]


def indexar(indice: fakes.IndiceFalso, embedder: fakes.EmbedderFalso, chunks=TODOS, colecao=COLECAO) -> RepositorioIndexado:
    indice.substituir(colecao, chunks, embedder.embeddar_documentos([c.texto for c in chunks]))
    return RepositorioIndexado(
        repositorio=chunks[0].repositorio,
        sha="sha1",
        colecao=colecao,
        chunks_por_classe={},
        ingerido_em=datetime(2026, 10, 1, tzinfo=UTC),
        ramos=fakes.RAMOS,
    )
