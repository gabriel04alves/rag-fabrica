from rag_fabrica.aplicacao.ingerir import Ingerir
from rag_fabrica.cli import worker
from tests import fakes


def _ingerir(arquivos):
    return Ingerir(
        fakes.ColetorFalso(arquivos, sha="abc123"),
        fakes.EmbedderFalso(),
        fakes.IndiceFalso(),
        fakes.CatalogoFalso(),
        fakes.RelogioFalso(),
    )


def test_ingerir_imprime_sha_collection_e_contagem(monkeypatch, capsys):
    monkeypatch.setattr(worker, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(worker, "montar_worker", lambda _: _ingerir({"README.md": "# Oi", "a.py": "x = 1"}))
    assert worker.main(["ingerir", "fabrica-ifc/portal"]) == 0
    saida = capsys.readouterr().out
    assert "fabrica-ifc/portal" in saida and "abc123" in saida
    assert "codigo: 1" in saida and "documentacao: 1" in saida


def test_falha_sai_com_codigo_1_e_mensagem(monkeypatch, capsys):
    monkeypatch.setattr(worker, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(worker, "montar_worker", lambda _: _ingerir({"uv.lock": "x"}))
    assert worker.main(["ingerir", "fabrica-ifc/portal"]) == 1
    assert "nenhum arquivo ingerível" in capsys.readouterr().err


def test_nome_invalido_sai_com_codigo_1(monkeypatch, capsys):
    monkeypatch.setattr(worker, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(worker, "montar_worker", lambda _: _ingerir({}))
    assert worker.main(["ingerir", "portal"]) == 1
    assert "owner/nome" in capsys.readouterr().err
