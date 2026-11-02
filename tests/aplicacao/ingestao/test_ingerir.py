from datetime import UTC, datetime

import pytest

from rag_fabrica.aplicacao.ingestao.colecoes import nome_colecao
from rag_fabrica.aplicacao.ingestao.ingerir import Ingerir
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
        ("linha-do-tempo/2026-03/2026-03", TipoFonte.LINHA_DO_TEMPO),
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
        ClasseAtivo.RACIOCINIO: 4,
    }
    assert resultado.ativos_por_tipo == {
        TipoFonte.DOC: 1, TipoFonte.CODIGO: 2, TipoFonte.ISSUE: 1, TipoFonte.PR: 1, TipoFonte.COMMIT: 1,
        TipoFonte.LINHA_DO_TEMPO: 1,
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


def _caso_de_ramos(por_ramo):
    caso = _caso()
    caso._coletor = fakes.ColetorFalso(por_ramo=por_ramo)
    return caso


MAIN = {"README.md": "# Portal\nComo rodar.", "src/app.py": "x = 1\ny = 2"}


def test_codigo_so_em_dev_entra_como_a1_com_os_ramos():
    caso = _caso_de_ramos({"main": {"README.md": "# Portal"}, "dev": {"src/app.py": "x = 1"}})
    resultado = caso(fakes.REPO)
    chunks = [c for c, _ in caso._indice.colecoes[resultado.indexado.colecao]]
    [app] = [c for c in chunks if c.caminho == "src/app.py"]
    assert app.classe is ClasseAtivo.CODIGO
    assert (app.ramos, app.ramo, app.sha) == (("dev",), "dev", "ponta-dev")
    assert app.blob.startswith("blob-")
    # uma collection por repositório, com o ramo só como metadado (ADR-0003)
    assert list(caso._indice.colecoes) == [resultado.indexado.colecao]
    assert [r.nome for r in resultado.indexado.ramos] == ["main", "dev"]


def test_blob_igual_em_varios_ramos_vira_um_so_conjunto_de_chunks():
    caso = _caso_de_ramos({"main": MAIN, "dev": MAIN | {"src/app.py": "x = 1\ny = 3"}})
    resultado = caso(fakes.REPO)
    chunks = [c for c, _ in caso._indice.colecoes[resultado.indexado.colecao]]
    readmes = [c for c in chunks if c.caminho == "README.md"]
    assert len(readmes) == 1 and readmes[0].ramos == ("dev", "main")
    # o app.py mudou no dev: duas versões, com ids diferentes
    assert len([c for c in chunks if c.caminho == "src/app.py"]) == 2
    assert len({c.id for c in chunks}) == len(chunks)
    assert resultado.blobs_distintos == 3


def test_ramo_sem_blob_novo_nao_acrescenta_texto_ao_embedding():
    so_main = _caso_de_ramos({"main": MAIN})
    so_main(fakes.REPO)
    com_copia = _caso_de_ramos({"main": MAIN, "feat/copia": MAIN})
    resultado = com_copia(fakes.REPO)
    assert sum(com_copia._embedder.lotes) == sum(so_main._embedder.lotes)
    assert resultado.textos_embeddados == sum(so_main._embedder.lotes)


def test_texto_repetido_em_caminhos_diferentes_e_embeddado_uma_vez():
    caso = _caso({"a/util.py": "def soma(a, b):\n    return a + b", "b/util.py": "def soma(a, b):\n    return a + b"})
    resultado = caso(fakes.REPO)
    vetores = caso._indice.colecoes[resultado.indexado.colecao]
    assert len(vetores) == 2 and vetores[0][1] == vetores[1][1]
    assert sum(caso._embedder.lotes) == resultado.textos_embeddados == 1


def test_estimar_conta_sem_embedding_nem_indice():
    caso = _caso_de_ramos({"main": MAIN, "dev": MAIN | {"src/novo.py": "z = 3"}})
    estimativa = caso.estimar(fakes.REPO, atualizar=False)
    assert (estimativa.ramos, estimativa.blobs_distintos, estimativa.chunks) == (2, 3, 3)
    assert estimativa.textos_a_embeddar == 3 and estimativa.caracteres > 0
    assert caso._embedder.lotes == [] and caso._indice.colecoes == {}
    assert caso._catalogo.listar_repositorios() == []
    assert caso._coletor.atualizacoes == [False]


def test_conta_caminhos_distintos_por_classe_alem_das_versoes():
    """Métrica do KM B2: arquivos (caminhos) e versões são contagens diferentes (revisão da SPEC-024)."""
    caso = _caso_de_ramos({"main": MAIN, "dev": MAIN | {"src/app.py": "x = 1\ny = 3"}})
    resultado = caso(fakes.REPO)
    assert resultado.ativos_por_classe[ClasseAtivo.CODIGO] == 2  # duas versões do app.py
    assert resultado.arquivos_por_classe == {ClasseAtivo.CODIGO: 1, ClasseAtivo.DOCUMENTACAO: 1}


def test_mapa_do_repositorio_entra_no_indice_como_a1_citavel():
    """SPEC-038: um ativo mapa por repositório, contado no catálogo (RF15) e citável (RF12)."""
    caso = _caso()
    caso._coletor.arvore = ("README.md", "src/app.py", "logo.png")
    resultado = caso(fakes.REPO)
    assert resultado.ativos_por_tipo[TipoFonte.MAPA] == 1
    assert resultado.ativos_por_classe[ClasseAtivo.CODIGO] == 2  # src/app.py e o mapa
    chunks = [c for c, _ in caso._indice.colecoes[resultado.indexado.colecao]]
    [mapa] = [c for c in chunks if c.tipo_fonte is TipoFonte.MAPA]
    assert (mapa.classe, mapa.caminho, mapa.sha) == (ClasseAtivo.CODIGO, "mapa", "abc123")
    assert mapa.texto.startswith("Mapa do repositório fabrica-ifc/portal")
    assert mapa.fonte().permalink() == "https://github.com/fabrica-ifc/portal/tree/abc123"
    assert resultado.indexado.chunks_por_classe[ClasseAtivo.CODIGO] == 1 + sum(
        c.caminho == "src/app.py" for c in chunks
    )
    # o mapa não é arquivo: não conta nas versões nem nos caminhos da métrica do KM B2
    assert resultado.blobs_distintos == 2
    assert resultado.arquivos_por_classe[ClasseAtivo.CODIGO] == 1


def test_reprocessar_gera_o_mapa_de_novo_sem_rede():
    caso = _caso()
    caso._coletor.arvore = ("src/app.py",)
    primeiro = caso(fakes.REPO)
    segundo = caso(fakes.REPO, reprocessar=True)
    assert caso._coletor.atualizacoes == [True, False]
    assert primeiro.ativos_por_tipo[TipoFonte.MAPA] == segundo.ativos_por_tipo[TipoFonte.MAPA] == 1


def test_chunks_dos_a3_levam_a_data_do_ativo():
    indexado, indice, _ = _ingerir(discussoes=[PR], mensagens=[COMMIT])
    datas = {c.caminho: c.data for c, _ in indice.colecoes[indexado.colecao]}
    assert datas["pull/7"] == "2026-03-01" and datas["commit/f00dbabe1234"] == "2026-03-01"
    assert datas["README.md"] == ""
