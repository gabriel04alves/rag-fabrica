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


def test_registro_e_saidas_da_rodada(tmp_path):
    arquivos = ArquivosAvaliacao(tmp_path / "g.jsonl", tmp_path / "rodadas")
    assert arquivos.ler_registro("r1") is None and arquivos.saidas("r1") == []
    arquivos.gravar_registro("r1", {"rodada": "r1", "texto": "ação"})
    arquivos.gravar_registro("r1", {"rodada": "r1", "situacao": "concluida"})
    assert arquivos.ler_registro("r1") == {"rodada": "r1", "situacao": "concluida"}
    arquivos.acrescentar_saida("r1", {"n": 1})
    arquivos.acrescentar_saida("r1", {"n": 2})
    assert arquivos.saidas("r1") == [{"n": 1}, {"n": 2}]
    assert sorted(p.name for p in (tmp_path / "rodadas" / "r1").iterdir()) == ["registro.json", "saidas.jsonl"]


@pytest.mark.parametrize("nome", ["../fora", "", "a/b", ".oculta"])
def test_nome_de_rodada_nao_sai_da_pasta(tmp_path, nome):
    with pytest.raises(ValueError, match="rodada"):
        ArquivosAvaliacao(tmp_path / "g.jsonl", tmp_path).saidas(nome)


def test_nan_nao_vira_json(tmp_path):
    with pytest.raises(ValueError):
        ArquivosAvaliacao(tmp_path / "g.jsonl", tmp_path).acrescentar_saida("r1", {"d": float("nan")})


def test_relatorios_so_com_os_dois_nomes(tmp_path):
    arquivos = ArquivosAvaliacao(tmp_path / "g.jsonl", tmp_path)
    caminho = arquivos.gravar_relatorio("r1", "relatorio.md", "# ok\n")
    assert (tmp_path / "r1" / "relatorio.md").read_text(encoding="utf-8") == "# ok\n" and caminho.endswith(".md")
    with pytest.raises(ValueError):
        arquivos.gravar_relatorio("r1", "../x.md", "")
