from pathlib import Path

import pytest

from rag_fabrica import composicao
from rag_fabrica.aplicacao.ingerir import Ingerir
from rag_fabrica.aplicacao.responder import Responder


def _env(tmp_path: Path, texto: str) -> Path:
    arquivo = tmp_path / ".env"
    arquivo.write_text(texto)
    return arquivo


@pytest.fixture(autouse=True)
def ambiente_limpo(monkeypatch):
    for chave in composicao.CHAVES:
        monkeypatch.delenv(chave, raising=False)


def test_le_o_env(tmp_path):
    config = composicao.carregar_configuracao(
        _env(tmp_path, f"GEMINI_API_KEY=chave\nGEMINI_MODELO_GERADOR=m\nRAG_DIR_DADOS={tmp_path}/d\n")
    )
    assert config.gemini_api_key == "chave"
    assert config.modelo_gerador == "m"
    assert config.github_token is None
    assert config.dir_dados == tmp_path / "d"


def test_variavel_do_processo_tem_precedencia(tmp_path, monkeypatch):
    monkeypatch.setenv("GEMINI_MODELO_GERADOR", "do-processo")
    config = composicao.carregar_configuracao(_env(tmp_path, "GEMINI_API_KEY=k\nGEMINI_MODELO_GERADOR=do-env\n"))
    assert config.modelo_gerador == "do-processo"


def test_chave_ausente_falha_sem_mostrar_valores(tmp_path):
    with pytest.raises(composicao.ConfiguracaoInvalida, match="GEMINI_API_KEY"):
        composicao.carregar_configuracao(_env(tmp_path, "GITHUB_TOKEN=segredo\n"))


def test_segredos_nao_aparecem_no_repr(tmp_path):
    config = composicao.carregar_configuracao(
        _env(tmp_path, "GEMINI_API_KEY=chave-secreta\nGITHUB_TOKEN=token-secreto\n")
    )
    assert "chave-secreta" not in repr(config)
    assert "token-secreto" not in repr(config)


def test_monta_worker_e_app(tmp_path):
    config = composicao.carregar_configuracao(
        _env(tmp_path, f"GEMINI_API_KEY=k\nGEMINI_MODELO_GERADOR=m\nRAG_DIR_DADOS={tmp_path}/d\n")
    )
    assert isinstance(composicao.montar_worker(config), Ingerir)
    servicos = composicao.montar_app(config)
    assert isinstance(servicos.responder, Responder)
    assert servicos.listar_repositorios() == []
    assert (tmp_path / "d" / "catalogo.db").exists()


def test_app_exige_modelo_gerador(tmp_path):
    config = composicao.carregar_configuracao(_env(tmp_path, f"GEMINI_API_KEY=k\nRAG_DIR_DADOS={tmp_path}/d\n"))
    with pytest.raises(composicao.ConfiguracaoInvalida, match="GEMINI_MODELO_GERADOR"):
        composicao.montar_app(config)
