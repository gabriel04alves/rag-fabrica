from datetime import UTC, datetime

import pytest

from rag_fabrica.dominio import (
    ClasseAtivo,
    Chunk,
    Comentario,
    Discussao,
    Fonte,
    MensagemCommit,
    Repositorio,
    TipoFonte,
)


def test_classes_da_taxonomia_adr_0015():
    assert [c.name for c in ClasseAtivo] == [
        "CODIGO",
        "DOCUMENTACAO",
        "RACIOCINIO",
        "REUNIOES",
        "AUTORIA",
    ]
    assert ClasseAtivo("raciocinio") is ClasseAtivo.RACIOCINIO


def test_repositorio_a_partir_do_nome_completo():
    repo = Repositorio.de_nome_completo("fabrica-ifc/portal")
    assert (repo.owner, repo.nome) == ("fabrica-ifc", "portal")
    assert repo.nome_completo == "fabrica-ifc/portal"
    assert repo.url == "https://github.com/fabrica-ifc/portal"


@pytest.mark.parametrize("invalido", ["portal", "a/b/c", "/portal", "fabrica/"])
def test_repositorio_recusa_nome_invalido(invalido):
    with pytest.raises(ValueError):
        Repositorio.de_nome_completo(invalido)


def test_permalink_no_sha_com_intervalo_de_linhas():
    fonte = Fonte(
        repositorio=Repositorio("fabrica-ifc", "portal"),
        caminho="src/app.py",
        sha="abc123",
        linha_inicial=10,
        linha_final=42,
        classe=ClasseAtivo.CODIGO,
        tipo_fonte=TipoFonte.CODIGO,
    )
    assert fonte.permalink() == (
        "https://github.com/fabrica-ifc/portal/blob/abc123/src/app.py#L10-L42"
    )


def test_chunk_gera_id_estavel_e_fonte():
    chunk = Chunk(
        repositorio=Repositorio("fabrica-ifc", "portal"),
        caminho="README.md",
        classe=ClasseAtivo.DOCUMENTACAO,
        sha="abc123",
        linha_inicial=1,
        linha_final=60,
        texto="# Portal",
        hash_ativo="h1",
        tipo_fonte=TipoFonte.DOC,
    )
    assert chunk.id == "README.md:1-60"
    assert chunk.fonte().permalink().endswith("/README.md#L1-L60")
    assert chunk.fonte().classe is ClasseAtivo.DOCUMENTACAO
    assert chunk.fonte().tipo_fonte is TipoFonte.DOC


def _fonte(tipo: TipoFonte, caminho: str, classe=ClasseAtivo.RACIOCINIO) -> Fonte:
    return Fonte(
        repositorio=Repositorio("fabrica-ifc", "portal"),
        caminho=caminho,
        sha="abc1234def",
        linha_inicial=1,
        linha_final=30,
        classe=classe,
        tipo_fonte=tipo,
    )


@pytest.mark.parametrize(
    ("tipo", "caminho", "link", "rotulo"),
    [
        (TipoFonte.CODIGO, "src/app.py", "/blob/abc1234def/src/app.py#L1-L30", "src/app.py, L1–L30"),
        (TipoFonte.DOC, "README.md", "/blob/abc1234def/README.md#L1-L30", "README.md, L1–L30"),
        (TipoFonte.ISSUE, "issues/12", "/issues/12", "issue #12"),
        (TipoFonte.PR, "pull/7", "/pull/7", "PR #7"),
        (TipoFonte.COMMIT, "commit/abc1234def", "/commit/abc1234def", "commit abc1234"),
        (TipoFonte.MAPA, "mapa", "/tree/abc1234def", "mapa do repositório"),
    ],
)
def test_link_e_rotulo_dependem_do_tipo_de_fonte(tipo, caminho, link, rotulo):
    fonte = _fonte(tipo, caminho)
    assert fonte.permalink() == "https://github.com/fabrica-ifc/portal" + link
    assert fonte.rotulo() == rotulo


def test_localizador_de_discussao_e_commit_e_o_caminho_no_github():
    data = datetime(2026, 3, 1, tzinfo=UTC)
    issue = Discussao(TipoFonte.ISSUE, 12, "Bug", "corpo", "closed", data, [])
    pr = Discussao(TipoFonte.PR, 7, "Feat", "", "merged", data, [Comentario("ok", data, "src/app.py")])
    assert issue.localizador == "issues/12"
    assert pr.localizador == "pull/7"
    assert MensagemCommit("abc", data, "fix", []).localizador == "commit/abc"


def test_discussao_so_e_issue_ou_pr():
    with pytest.raises(ValueError):
        Discussao(TipoFonte.COMMIT, 1, "x", "", "open", datetime(2026, 1, 1, tzinfo=UTC), [])


def test_fonte_do_chunk_marca_so_o_ramo_que_nao_e_o_padrao():
    from dataclasses import replace

    from tests.fakes import chunk

    base = replace(chunk("a.py", "x"), ramo="dev")
    assert base.fonte(ramo_padrao="main").ramo == "dev"
    assert base.fonte(ramo_padrao="dev").ramo == ""
    assert base.fonte().ramo == ""


def test_mapa_nao_e_arquivo_e_a_captura_comeca_sem_arvore():
    from rag_fabrica.dominio import Captura

    assert not TipoFonte.MAPA.e_arquivo
    assert Captura(Repositorio("fabrica-ifc", "portal"), "abc", []).arvore == ()
