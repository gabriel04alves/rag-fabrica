import pytest

from rag_fabrica.dominio import (
    ClasseAtivo,
    Chunk,
    Fonte,
    Repositorio,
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
    )
    assert chunk.id == "README.md:1-60"
    assert chunk.fonte().permalink().endswith("/README.md#L1-L60")
    assert chunk.fonte().classe is ClasseAtivo.DOCUMENTACAO
