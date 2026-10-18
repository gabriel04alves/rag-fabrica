from datetime import UTC, datetime

import pytest

from rag_fabrica.aplicacao.ingerir import Ingerir, nome_colecao
from rag_fabrica.dominio import (
    ClasseAtivo,
    Comentario,
    Discussao,
    MensagemCommit,
    Repositorio,
    TipoFonte,
)
from tests import fakes

DATA = datetime(2026, 3, 1, tzinfo=UTC)
ISSUE = Discussao(TipoFonte.ISSUE, 12, "Login trava", "Trava com dois workers.", "closed", DATA,
                  [Comentario(f"Comentário {i}: " + "x" * 80, DATA) for i in range(60)])
PR = Discussao(TipoFonte.PR, 7, "Troca o banco", "Fecha #12.", "merged", DATA, [], completa=False)
COMMIT = MensagemCommit("f00dbabe1234", DATA, "Troca o SQLite pelo Postgres", ["src/banco.py"])

ARQUIVOS = {
    "README.md": "# Portal\nComo rodar o portal.",
    "src/app.py": "\n".join(f"linha_{i} = {i}" for i in range(1, 101)),
    "package-lock.json": "{}",
    ".env": "SEGREDO=1",
    "logo.svg": "<svg/>",
}


def _caso(arquivos=ARQUIVOS, discussoes=(), mensagens=()):
    return Ingerir(
        coletor=fakes.ColetorFalso(arquivos, sha="abc123"),
        embedder=fakes.EmbedderFalso(),
        indice=fakes.IndiceFalso(),
        catalogo=fakes.CatalogoFalso(),
        relogio=fakes.RelogioFalso(),
        historico=fakes.HistoricoFalso({}, mensagens={fakes.REPO.nome_completo: list(mensagens)}),
        rastreador=fakes.RastreadorFalso(list(discussoes)),
    )


def _ingerir(arquivos=ARQUIVOS, discussoes=(), mensagens=()):
    caso = _caso(arquivos, discussoes, mensagens)
    return caso(fakes.REPO).indexado, caso._indice, caso._catalogo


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


def test_repositorio_sem_ativo_ingerivel_falha_alto():
    with pytest.raises(ValueError, match="nenhum ativo"):
        _ingerir({"package-lock.json": "{}"})


def test_issues_prs_e_commits_entram_como_a3_na_mesma_collection():
    indexado, indice, _ = _ingerir(discussoes=[ISSUE, PR], mensagens=[COMMIT])
    chunks = [c for c, _ in indice.colecoes[indexado.colecao]]
    a3 = {(c.caminho, c.tipo_fonte) for c in chunks if c.classe is ClasseAtivo.RACIOCINIO}
    assert a3 == {
        ("issues/12", TipoFonte.ISSUE),
        ("pull/7", TipoFonte.PR),
        ("commit/f00dbabe1234", TipoFonte.COMMIT),
    }
    # todo chunk tem classe do Enum e o tipo de fonte certo para ela (RF15)
    for c in chunks:
        assert isinstance(c.classe, ClasseAtivo)
        assert (c.classe is ClasseAtivo.RACIOCINIO) == (not c.tipo_fonte.e_arquivo)
    commit = next(c for c in chunks if c.tipo_fonte is TipoFonte.COMMIT)
    assert commit.sha == "f00dbabe1234"
    assert commit.fonte().permalink().endswith("/commit/f00dbabe1234")


def test_issue_longa_repete_o_cabecalho_em_cada_chunk():
    indexado, indice, _ = _ingerir(discussoes=[ISSUE])
    chunks = [c for c, _ in indice.colecoes[indexado.colecao] if c.caminho == "issues/12"]
    assert len(chunks) > 1
    assert all(c.texto.startswith("Issue #12: Login trava (closed)") for c in chunks)
    assert len({c.id for c in chunks}) == len(chunks)


def test_resultado_traz_contagens_segredos_e_indice():
    token = "ghp_" + "Q1w2E3r4T5" * 4
    caso = _caso(
        {**ARQUIVOS, "src/cfg.py": f"TOKEN = '{token}'"},
        discussoes=[ISSUE, PR],
        mensagens=[COMMIT],
    )
    resultado = caso(fakes.REPO)
    assert resultado.ativos_por_classe == {
        ClasseAtivo.DOCUMENTACAO: 1,
        ClasseAtivo.CODIGO: 2,
        ClasseAtivo.RACIOCINIO: 3,
    }
    assert resultado.ativos_por_tipo == {
        TipoFonte.DOC: 1, TipoFonte.CODIGO: 2, TipoFonte.ISSUE: 1, TipoFonte.PR: 1, TipoFonte.COMMIT: 1
    }
    assert resultado.segredos_mascarados == 1
    assert resultado.discussoes_truncadas == 1
    assert resultado.parametros_indice == caso._indice.configuracao(resultado.indexado.colecao)
    assert resultado.indexado.chunks_por_classe[ClasseAtivo.RACIOCINIO] >= 3
    chunks = [c for c, _ in caso._indice.colecoes[resultado.indexado.colecao]]
    assert all(token not in c.texto for c in chunks)


def test_reprocessar_le_so_a_camada_bruta():
    caso = _caso(discussoes=[ISSUE])
    caso(fakes.REPO)
    caso(fakes.REPO, reprocessar=True)
    assert caso._coletor.atualizacoes == [True, False]
    assert caso._rastreador.atualizacoes == [True, False]
