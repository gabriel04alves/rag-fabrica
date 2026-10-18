import pytest

from rag_fabrica.aplicacao.ingerir import Ingerir, nome_colecao
from rag_fabrica.dominio import ClasseAtivo, Repositorio
from tests import fakes

ARQUIVOS = {
    "README.md": "# Portal\nComo rodar o portal.",
    "src/app.py": "\n".join(f"linha_{i} = {i}" for i in range(1, 101)),
    "package-lock.json": "{}",
    ".env": "SEGREDO=1",
    "logo.svg": "<svg/>",
}


def _ingerir(arquivos=ARQUIVOS):
    indice = fakes.IndiceFalso()
    catalogo = fakes.CatalogoFalso()
    caso = Ingerir(
        coletor=fakes.ColetorFalso(arquivos, sha="abc123"),
        embedder=fakes.EmbedderFalso(),
        indice=indice,
        catalogo=catalogo,
        relogio=fakes.RelogioFalso(),
    )
    return caso(fakes.REPO), indice, catalogo


def test_nome_da_collection_traz_repositorio_embedding_e_chunking():
    assert (
        nome_colecao(Repositorio("Fabrica.IFC", "portal_web"), "gemini-embedding-001-768", "janela-60-15")
        == "repo-fabrica-ifc-portal-web__gemini-embedding-001-768__janela-60-15"
    )


def test_ingere_codigo_e_documentacao_numa_collection_propria():
    indexado, indice, _ = _ingerir()
    chunks = [c for c, _ in indice.colecoes[indexado.colecao]]
    assert {c.caminho for c in chunks} == {"README.md", "src/app.py"}
    assert indexado.colecao == "repo-fabrica-ifc-portal__falso-64__janela-60-15"


def test_chunks_trazem_classe_do_enum_sha_e_linhas():
    indexado, indice, _ = _ingerir()
    chunks = [c for c, _ in indice.colecoes[indexado.colecao]]
    readme = next(c for c in chunks if c.caminho == "README.md")
    assert readme.classe is ClasseAtivo.DOCUMENTACAO
    assert all(isinstance(c.classe, ClasseAtivo) for c in chunks)
    assert {c.sha for c in chunks} == {"abc123"}
    codigo = sorted((c.linha_inicial, c.linha_final) for c in chunks if c.caminho == "src/app.py")
    assert codigo == [(1, 60), (46, 100)]


def test_registra_o_repositorio_no_catalogo_com_contagem_por_classe():
    indexado, _, catalogo = _ingerir()
    assert catalogo.listar_repositorios() == [indexado]
    assert indexado.sha == "abc123"
    assert indexado.chunks_por_classe == {ClasseAtivo.CODIGO: 2, ClasseAtivo.DOCUMENTACAO: 1}


def test_repositorio_sem_arquivo_ingerivel_falha_alto():
    with pytest.raises(ValueError, match="nenhum arquivo"):
        _ingerir({"package-lock.json": "{}"})
