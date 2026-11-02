"""Ramo citável e identidade das versões de arquivo (SPEC-024, ADR-0017)."""

from datetime import UTC, datetime

import pytest

from rag_fabrica.dominio import Chunk, ClasseAtivo, Ramo, Repositorio, TipoFonte, ramo_citavel


def _ramo(nome: str, dia: int, padrao: bool = False) -> Ramo:
    return Ramo(nome, datetime(2026, 3, dia, tzinfo=UTC), padrao, f"ponta-{nome}")


RAMOS = [_ramo("main", 1, padrao=True), _ramo("dev", 20), _ramo("feat/login", 10)]


def test_cita_o_ramo_padrao_quando_o_blob_esta_nele():
    assert ramo_citavel(("dev", "main"), RAMOS).nome == "main"


def test_fora_do_padrao_cita_a_ponta_mais_recente():
    assert ramo_citavel(("feat/login", "dev"), RAMOS).nome == "dev"
    assert ramo_citavel(("feat/login",), RAMOS).sha == "ponta-feat/login"


def test_empate_na_data_decide_pelo_nome():
    ramos = [_ramo("main", 1, padrao=True), _ramo("b", 5), _ramo("a", 5)]
    assert ramo_citavel(("b", "a"), ramos).nome == "a"


def test_blob_sem_ramo_conhecido_e_erro():
    with pytest.raises(ValueError):
        ramo_citavel(("sumiu",), RAMOS)


def test_id_do_chunk_de_arquivo_inclui_o_blob():
    chunk = Chunk(
        repositorio=Repositorio("fabrica-ifc", "portal"),
        caminho="src/app.py",
        classe=ClasseAtivo.CODIGO,
        sha="ponta-dev",
        linha_inicial=1,
        linha_final=60,
        texto="print()",
        hash_ativo="h1",
        tipo_fonte=TipoFonte.CODIGO,
        blob="0123456789abcdef0123",
        ramos=("dev",),
        ramo="dev",
    )
    assert chunk.id == "src/app.py@0123456789ab:1-60"
