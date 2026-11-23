"""Os arquivos da avaliação em disco (SPEC-057)."""

import pytest

from rag_fabrica.adaptadores.avaliacao import ArquivosAvaliacao


def test_le_as_linhas_do_golden(tmp_path):
    golden = tmp_path / "golden.jsonl"
    golden.write_text('{"a": 1}\n\n{"b": 2}\n', encoding="utf-8")
    assert ArquivosAvaliacao(golden).linhas_do_golden() == ['{"a": 1}', "", '{"b": 2}']


def test_golden_ausente():
    with pytest.raises(FileNotFoundError):
        ArquivosAvaliacao(__import__("pathlib").Path("/nao/existe.jsonl")).linhas_do_golden()
