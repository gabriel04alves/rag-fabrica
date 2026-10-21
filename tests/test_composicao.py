from dataclasses import replace
from pathlib import Path

import pytest

from rag_fabrica import composicao
from rag_fabrica.adaptadores import github
from rag_fabrica.adaptadores.sqlite import FilaSqlite, PerfisSqlite
from rag_fabrica.aplicacao.execucao import ExecutarProximoJob
from rag_fabrica.aplicacao.ingerir import Ingerir
from rag_fabrica.aplicacao.responder import Responder
from rag_fabrica.dominio import Papel, Repositorio, RepositorioPausado, StatusJob
from tests.adaptadores.test_github import Servidor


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
        _env(tmp_path, f"GEMINI_API_KEY=chave\nGEMINI_MODELO_GERADOR=m\nRAG_SAL_PSEUDONIMO=sal\nRAG_DIR_DADOS={tmp_path}/d\n")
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
        _env(tmp_path, f"GEMINI_API_KEY=k\nGEMINI_MODELO_GERADOR=m\nRAG_SAL_PSEUDONIMO=sal\nRAG_DIR_DADOS={tmp_path}/d\n")
    )
    worker = composicao.montar_worker(config)
    assert isinstance(worker.ingerir, Ingerir)
    assert isinstance(worker.executar, ExecutarProximoJob)
    servicos = composicao.montar_app(config)
    assert isinstance(servicos.responder, Responder)
    assert servicos.listar_repositorios() == []
    assert servicos.usuario.papel is Papel.ADMIN
    assert servicos.listar_projetos() == []
    assert servicos.listar_conversas(servicos.usuario) == []
    assert servicos.painel_de_uso(servicos.usuario, 7).por_dia[-1][1] == 0
    assert composicao.FUSO.key == "America/Sao_Paulo"
    assert (tmp_path / "d" / "catalogo.db").exists()


def test_le_a_organizacao(tmp_path):
    config = composicao.carregar_configuracao(_env(tmp_path, "GEMINI_API_KEY=k\nGITHUB_ORG=fabrica-ifc\n"))
    assert config.github_org == "fabrica-ifc"


def test_inventario_sem_token_falha_no_job_com_mensagem(tmp_path):
    config = composicao.carregar_configuracao(
        _env(tmp_path, f"GEMINI_API_KEY=k\nGEMINI_MODELO_GERADOR=m\nRAG_SAL_PSEUDONIMO=sal\nGITHUB_ORG=fabrica-ifc\nRAG_DIR_DADOS={tmp_path}/d\n")
    )
    composicao.montar_app(config).solicitar_inventario(composicao.usuario_local())
    job = composicao.montar_worker(config).executar()
    assert job.status is StatusJob.ERRO and "GITHUB_TOKEN" in job.erro


def test_ingestao_sem_token_falha_no_job_com_mensagem(tmp_path):
    config = composicao.carregar_configuracao(
        _env(tmp_path, f"GEMINI_API_KEY=k\nGEMINI_MODELO_GERADOR=m\nRAG_SAL_PSEUDONIMO=sal\nRAG_DIR_DADOS={tmp_path}/d\n")
    )
    composicao.montar_app(config).solicitar_ingestao(composicao.usuario_local(), [Repositorio("fabrica-ifc", "portal")])
    job = composicao.montar_worker(config).executar()
    assert job.status is StatusJob.ERRO and "GITHUB_TOKEN" in job.erro


def test_token_nao_vaza_para_jobs_quando_a_api_falha(tmp_path, monkeypatch):
    token = "ghp_tokenDoEnvQueNaoPodeVazar"
    servidor = Servidor(lambda corpo, cab: (401, {"message": f"Bad credentials {cab['Authorization']}"}))
    try:
        monkeypatch.setattr(github, "URL_GRAPHQL", servidor.url)
        config = composicao.carregar_configuracao(
            _env(tmp_path, f"GEMINI_API_KEY=k\nGEMINI_MODELO_GERADOR=m\nRAG_SAL_PSEUDONIMO=sal\nGITHUB_TOKEN={token}\n"
                           f"GITHUB_ORG=fabrica-ifc\nRAG_DIR_DADOS={tmp_path}/d\n")
        )
        app = composicao.montar_app(config)
        app.solicitar_inventario(app.usuario)
        job = composicao.montar_worker(config).executar()
    finally:
        servidor.fechar()
    assert job.status is StatusJob.ERRO and "401" in job.erro
    gravados = FilaSqlite(tmp_path / "d" / "catalogo.db").listar(10)
    assert token not in repr(gravados)
    assert token not in (tmp_path / "d" / "catalogo.db").read_bytes().decode("latin-1")


def test_app_exige_modelo_gerador(tmp_path):
    config = composicao.carregar_configuracao(_env(tmp_path, f"GEMINI_API_KEY=k\nRAG_SAL_PSEUDONIMO=sal\nRAG_DIR_DADOS={tmp_path}/d\n"))
    with pytest.raises(composicao.ConfiguracaoInvalida, match="GEMINI_MODELO_GERADOR"):
        composicao.montar_app(config)


def test_app_e_worker_gerenciam_repositorios(tmp_path):
    """SPEC-005: pausa e remoção pela composição real, com SQLite e Chroma em disco."""
    config = composicao.carregar_configuracao(
        _env(tmp_path, f"GEMINI_API_KEY=k\nGEMINI_MODELO_GERADOR=m\nRAG_SAL_PSEUDONIMO=sal\nRAG_DIR_DADOS={tmp_path}/d\n")
    )
    app = composicao.montar_app(config)
    repo = Repositorio("fabrica-ifc", "portal")
    app.pausar_repositorio(app.usuario, repo, True)
    with pytest.raises(RepositorioPausado):
        app.solicitar_sincronizacao(app.usuario, repo)
    with pytest.raises(RepositorioPausado):
        app.solicitar_reindexacao(app.usuario, repo)
    app.solicitar_remocao(app.usuario, repo)
    (estado,) = app.estado_dos_repositorios(app.usuario)
    assert estado.pausado and estado.ocupado

    job = composicao.montar_worker(config).executar()

    assert job.status is StatusJob.CONCLUIDO
    assert job.resultado == {"colecao": None, "removida": False}
    assert app.estado_dos_repositorios(app.usuario) == []


def _config_app(tmp_path, extra: str = ""):
    return composicao.carregar_configuracao(
        _env(tmp_path, f"GEMINI_API_KEY=k\nRAG_SAL_PSEUDONIMO=sal\nRAG_DIR_DADOS={tmp_path}/d\n{extra}")
    )


def test_app_exige_o_sal_do_pseudonimo(tmp_path):
    config = composicao.carregar_configuracao(
        _env(tmp_path, f"GEMINI_API_KEY=k\nGEMINI_MODELO_GERADOR=m\nRAG_DIR_DADOS={tmp_path}/d\n")
    )
    with pytest.raises(composicao.ConfiguracaoInvalida, match="RAG_SAL_PSEUDONIMO"):
        composicao.montar_app(config)


def test_sal_nao_aparece_no_repr(tmp_path):
    assert "sal-secreto" not in repr(
        composicao.carregar_configuracao(_env(tmp_path, "GEMINI_API_KEY=k\nRAG_SAL_PSEUDONIMO=sal-secreto\n"))
    )


def test_semente_do_perfil_usa_o_modelo_do_env_uma_vez(tmp_path):
    """SPEC-006: o `.env` semeia a versão 1; depois, o modelo é o do perfil (ADR-0021)."""
    composicao.montar_app(_config_app(tmp_path, "GEMINI_MODELO_GERADOR=modelo-a\n"))
    composicao.montar_app(_config_app(tmp_path, "GEMINI_MODELO_GERADOR=modelo-b\n"))
    app = composicao.montar_app(_config_app(tmp_path))  # sem modelo no .env: o perfil basta
    [perfil] = PerfisSqlite(tmp_path / "d" / "catalogo.db").listar()
    assert (perfil.versao, perfil.parametros.modelo) == (1, "modelo-a")

    nova = app.criar_versao_perfil(app.usuario, replace(perfil.parametros, temperatura=0.5))
    assert nova.versao == 2
