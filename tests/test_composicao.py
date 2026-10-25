from dataclasses import replace
from pathlib import Path

import pytest

from rag_fabrica import composicao
from rag_fabrica.adaptadores import github
from rag_fabrica.adaptadores.sqlite import FilaSqlite, PerfisSqlite
from rag_fabrica.aplicacao.execucao import ExecutarProximoJob
from rag_fabrica.aplicacao.ingerir import Ingerir
from rag_fabrica.aplicacao.responder import Responder
from rag_fabrica.dominio import ClasseAtivo, Papel, Repositorio, RepositorioPausado, StatusJob
from tests.adaptadores.test_github import Servidor


def _env(tmp_path: Path, texto: str) -> Path:
    # Sem login configurado, os testes que não são do login usam o modo local.
    if "RAG_LOGIN" not in texto:
        texto += "RAG_LOGIN=local\n"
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
    assert composicao.usuario_local().papel is Papel.ADMIN
    assert servicos.listar_projetos(composicao.usuario_local()) == []
    assert servicos.listar_conversas(composicao.usuario_local()) == []
    with pytest.raises(ValueError):  # o feedback lê `consultas` do mesmo banco (RF17)
        servicos.avaliar_resposta(composicao.usuario_local(), 1, None)
    assert servicos.painel_de_uso(composicao.usuario_local(), 7).por_dia[-1][1] == 0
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
        app.solicitar_inventario(composicao.usuario_local())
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
    app.pausar_repositorio(composicao.usuario_local(), repo, True)
    with pytest.raises(RepositorioPausado):
        app.solicitar_sincronizacao(composicao.usuario_local(), repo)
    with pytest.raises(RepositorioPausado):
        app.solicitar_reindexacao(composicao.usuario_local(), repo)
    app.solicitar_remocao(composicao.usuario_local(), repo)
    (estado,) = app.estado_dos_repositorios(composicao.usuario_local())
    assert estado.pausado and estado.ocupado

    job = composicao.montar_worker(config).executar()

    assert job.status is StatusJob.CONCLUIDO
    assert job.resultado == {"colecao": None, "removida": False}
    assert app.estado_dos_repositorios(composicao.usuario_local()) == []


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

    nova = app.criar_versao_perfil(composicao.usuario_local(), replace(perfil.parametros, temperatura=0.5))
    assert nova.versao == 2


# Login (SPEC-014): Google por padrão, modo local só quando pedido.

LOGIN = (
    "RAG_LOGIN=google\nGOOGLE_CLIENT_ID=id-do-cliente\nGOOGLE_CLIENT_SECRET=segredo-do-cliente\n"
    f"RAG_COOKIE_SECRET={'c' * 32}\nRAG_URL_PUBLICA=https://rag.fabrica.example/\n"
    "RAG_ADMINS=Ana@Gmail.com, bia@gmail.com\n"
)


def _config_login(tmp_path, extra: str):
    return _config_app(tmp_path, "GEMINI_MODELO_GERADOR=m\n" + extra)


def test_le_o_login_do_env(tmp_path):
    config = _config_login(tmp_path, LOGIN)
    assert config.modo_login is composicao.ModoLogin.GOOGLE
    assert config.admins == ("Ana@Gmail.com", "bia@gmail.com")
    assert "segredo-do-cliente" not in repr(config)
    assert "c" * 32 not in repr(config)


def test_segredos_do_login_vao_para_o_streamlit_em_memoria(tmp_path):
    auth = composicao.segredos_do_login(_config_login(tmp_path, LOGIN))["auth"]
    assert auth["redirect_uri"] == "https://rag.fabrica.example/oauth2callback"
    assert auth["cookie_secret"] == "c" * 32
    assert auth["google"]["client_id"] == "id-do-cliente"
    assert auth["google"]["client_secret"] == "segredo-do-cliente"
    assert auth["google"]["server_metadata_url"].startswith("https://accounts.google.com/")


def test_app_com_google_semeia_os_admins_do_env(tmp_path):
    app = composicao.montar_app(_config_login(tmp_path, LOGIN))
    assert app.modo_login is composicao.ModoLogin.GOOGLE
    from rag_fabrica.dominio import ConsentimentoPendente

    with pytest.raises(ConsentimentoPendente):
        app.entrar("ana@gmail.com", email_verificado=True)


@pytest.mark.parametrize(
    ("trocar", "por", "mensagem"),
    [
        ("GOOGLE_CLIENT_ID=id-do-cliente\n", "", "GOOGLE_CLIENT_ID"),
        ("GOOGLE_CLIENT_SECRET=segredo-do-cliente\n", "", "GOOGLE_CLIENT_SECRET"),
        (f"RAG_COOKIE_SECRET={'c' * 32}\n", "RAG_COOKIE_SECRET=curto\n", "32"),
        ("https://rag.fabrica.example/", "http://rag.fabrica.example/", "HTTPS"),
        ("RAG_ADMINS=Ana@Gmail.com, bia@gmail.com\n", "", "RAG_ADMINS"),
    ],
)
def test_login_incompleto_diz_o_que_falta_sem_mostrar_segredos(tmp_path, trocar, por, mensagem):
    with pytest.raises(composicao.ConfiguracaoInvalida, match=mensagem) as erro:
        composicao.montar_app(_config_login(tmp_path, LOGIN.replace(trocar, por)))
    assert "segredo-do-cliente" not in str(erro.value)


def test_sem_nenhuma_config_de_login_o_app_exige_o_google(tmp_path):
    with pytest.raises(composicao.ConfiguracaoInvalida, match="RAG_LOGIN=local"):
        composicao.montar_app(_config_login(tmp_path, "RAG_LOGIN=google\n"))


def test_localhost_aceita_http(tmp_path):
    extra = LOGIN.replace("https://rag.fabrica.example/", "http://localhost:8501")
    auth = composicao.segredos_do_login(_config_login(tmp_path, extra))["auth"]
    assert auth["redirect_uri"] == "http://localhost:8501/oauth2callback"


def test_admins_ja_cadastrados_dispensam_o_env(tmp_path):
    composicao.montar_app(_config_login(tmp_path, LOGIN))
    sem_admins = LOGIN.replace("RAG_ADMINS=Ana@Gmail.com, bia@gmail.com\n", "")
    composicao.montar_app(_config_login(tmp_path, sem_admins))


def test_modo_local_entra_como_o_admin_local_sem_credenciais(tmp_path):
    config = _config_login(tmp_path, "RAG_LOGIN=local\n")
    assert composicao.segredos_do_login(config) == {}
    app = composicao.montar_app(config)
    assert app.modo_login is composicao.ModoLogin.LOCAL
    from rag_fabrica.dominio import ConsentimentoPendente

    with pytest.raises(ConsentimentoPendente):
        app.entrar(composicao.ID_LOCAL, email_verificado=True)


def test_modo_de_login_desconhecido_e_recusado(tmp_path):
    with pytest.raises(composicao.ConfiguracaoInvalida, match="RAG_LOGIN"):
        _config_login(tmp_path, "RAG_LOGIN=senha\n")


def test_app_envia_documento_e_o_worker_indexa(tmp_path, monkeypatch):
    """SPEC-016: upload pelo app, original no disco e indexação pelo worker, com SQLite e Chroma reais."""
    from tests import fakes

    monkeypatch.setattr(composicao, "_embedder", lambda config: fakes.EmbedderFalso())
    config = composicao.carregar_configuracao(
        _env(tmp_path, f"GEMINI_API_KEY=k\nGEMINI_MODELO_GERADOR=m\nRAG_SAL_PSEUDONIMO=sal\nRAG_DIR_DADOS={tmp_path}/d\n")
    )
    app = composicao.montar_app(config)
    admin = composicao.usuario_local()
    projeto = app.criar_projeto(admin, "Portal")
    envio = app.enviar_documento(
        admin, projeto.id, "Guia.md", "# Deploy\nUse docker compose.".encode(), ClasseAtivo.DOCUMENTACAO
    )
    assert (tmp_path / "d" / "bruto" / "documentos" / f"{envio.documento.hash}.md").exists()

    job = composicao.montar_worker(config).executar()

    assert job.status is StatusJob.CONCLUIDO, job.erro
    [estado] = app.listar_documentos(admin, projeto.id)
    assert estado.documento.indexado and estado.documento.chunks == 1
    documento, partes = app.abrir_documento(admin, envio.documento.id)
    assert [p.titulo for p in partes] == ["Deploy"]
    assert app.baixar_original(admin, documento.id).startswith(b"# Deploy")


def _config_embedder(tmp_path, linha: str = ""):
    return composicao.carregar_configuracao(_env(tmp_path, f"GEMINI_API_KEY=k\n{linha}"))


def test_embedder_padrao_e_o_embeddinggemma_local(tmp_path):
    from rag_fabrica.adaptadores.local import EmbedderEmbeddingGemma

    config = _config_embedder(tmp_path)
    assert config.embedder is composicao.TipoEmbedder.EMBEDDINGGEMMA
    embedder = composicao._embedder(config)
    assert isinstance(embedder, EmbedderEmbeddingGemma)
    modelo, revisao, dimensao = composicao.MODELOS_LOCAIS[EmbedderEmbeddingGemma]
    assert (embedder.revisao, embedder.dimensao) == (revisao, dimensao) == (revisao, 768)
    assert len(revisao) == 40  # a revisão é um commit do Hugging Face, não um ramo


@pytest.mark.parametrize(
    ("valor", "classe", "dimensao"),
    [("harrier", "EmbedderHarrier", 1024), ("GEMINI", "EmbedderGemini", 768)],
)
def test_rag_embedder_escolhe_o_adaptador(tmp_path, valor, classe, dimensao):
    embedder = composicao._embedder(_config_embedder(tmp_path, f"RAG_EMBEDDER={valor}\n"))
    assert type(embedder).__name__ == classe and embedder.dimensao == dimensao


def test_rag_embedder_desconhecido_e_recusado(tmp_path):
    with pytest.raises(composicao.ConfiguracaoInvalida, match="RAG_EMBEDDER"):
        _config_embedder(tmp_path, "RAG_EMBEDDER=ollama\n")


def test_app_e_worker_usam_o_mesmo_embedder_da_configuracao(tmp_path, monkeypatch):
    from tests import fakes

    criados = []
    monkeypatch.setattr(composicao, "_embedder", lambda config: criados.append(config.embedder) or fakes.EmbedderFalso())
    config = composicao.carregar_configuracao(
        _env(tmp_path, f"GEMINI_API_KEY=k\nGEMINI_MODELO_GERADOR=m\nRAG_SAL_PSEUDONIMO=sal\nRAG_DIR_DADOS={tmp_path}/d\nRAG_EMBEDDER=harrier\n")
    )
    composicao.montar_app(config)
    composicao.montar_worker(config)
    assert criados == [composicao.TipoEmbedder.HARRIER] * 2


def test_nome_de_modelo_de_embedding_so_nos_adaptadores_e_na_composicao():
    """ADR-0021: o núcleo, a interface e as CLIs não conhecem modelo de embedding."""
    raiz = Path(composicao.__file__).parent
    nomes = ("embeddinggemma", "harrier", "gemini-embedding")
    achados = [
        str(arquivo.relative_to(raiz))
        for arquivo in raiz.rglob("*.py")
        if arquivo.parent.name != "adaptadores" and arquivo.name != "composicao.py"
        and any(n in arquivo.read_text().lower() for n in nomes)
    ]
    assert achados == []


def test_modo_multiagente_ligado_por_padrao_e_desligado_por_off(tmp_path):
    from rag_fabrica.dominio.agentes import ModoResposta

    ligado = composicao.montar_app(_config_app(tmp_path, "GEMINI_MODELO_GERADOR=m\n"))
    assert ligado.responder._modo is ModoResposta.MULTIAGENTE

    desligado = composicao.montar_app(_config_app(tmp_path, "GEMINI_MODELO_GERADOR=m\nMODO_MULTIAGENTE=off\n"))
    assert desligado.responder._modo is ModoResposta.SIMPLES


def test_modo_multiagente_invalido_e_recusado(tmp_path):
    with pytest.raises(composicao.ConfiguracaoInvalida, match="MODO_MULTIAGENTE aceita on ou off"):
        _config_app(tmp_path, "MODO_MULTIAGENTE=talvez\n")


def test_nivel_vale_para_os_papeis_dele_e_o_papel_ausente_usa_o_perfil(tmp_path):
    from rag_fabrica.adaptadores.openai_compativel import GeradorOpenAICompativel
    from rag_fabrica.dominio.agentes import PapelAgente

    config = _config_app(
        tmp_path,
        "GEMINI_MODELO_GERADOR=m\nRAG_MODELO_LEVE=groq:llama-leve\nRAG_MODELO_MEDIO=ollama:qwen-medio\nGROQ_API_KEY=gsk_x\n"
        "OLLAMA_URL=http://ollama:11434/v1\n",
    )
    seletor = composicao.montar_app(config).responder._seletor

    [leve] = seletor.para(PapelAgente.ORQUESTRADOR).modelos
    assert seletor.para(PapelAgente.REESCRITA).modelos == (leve,)
    assert (leve.modelo, leve.identificador) == ("llama-leve", "groq:llama-leve")
    assert isinstance(leve.gerador, GeradorOpenAICompativel)
    [medio] = seletor.para(PapelAgente.VERIFICADOR).modelos
    assert (medio.modelo, medio.identificador) == ("qwen-medio", "ollama:qwen-medio")
    assert medio.gerador._url == "http://ollama:11434/v1/chat/completions"
    assert seletor.para(PapelAgente.COMPOSITOR) is None  # o modelo do perfil, na Gemini


def test_papel_vale_acima_do_nivel_e_aceita_cadeia(tmp_path):
    """SPEC-042: `RAG_MODELO_<PAPEL>` com vírgulas dá a ordem de tentativa."""
    from rag_fabrica.dominio.agentes import PapelAgente

    config = _config_app(
        tmp_path,
        "GEMINI_MODELO_GERADOR=m\nRAG_MODELO_MEDIO=gemini:lite\nGROQ_API_KEY=gsk_x\n"
        "RAG_MODELO_CODIGO= groq:qwen , gemini:lite \nRAG_MODELO_FORTE=gemini:flash,groq:oss\n",
    )
    seletor = composicao.montar_app(config).responder._seletor

    codigo = seletor.para(PapelAgente.CODIGO).modelos
    assert [m.identificador for m in codigo] == ["groq:qwen", "gemini:lite"]
    assert [m.identificador for m in seletor.para(PapelAgente.PORQUE).modelos] == ["gemini:lite"]
    assert [m.identificador for m in seletor.para(PapelAgente.COMPOSITOR).modelos] == ["gemini:flash", "groq:oss"]
    # um gerador por provedor, compartilhado entre os papéis
    groq = codigo[0].gerador
    assert seletor.para(PapelAgente.COMPOSITOR).modelos[1].gerador is groq


def test_modelo_na_gemini_usa_o_mesmo_gerador(tmp_path):
    from rag_fabrica.adaptadores.gemini import GeradorGemini
    from rag_fabrica.dominio.agentes import PapelAgente

    servicos = composicao.montar_app(_config_app(tmp_path, "GEMINI_MODELO_GERADOR=m\nRAG_MODELO_FORTE=gemini:flash-x\n"))

    [forte] = servicos.responder._seletor.para(PapelAgente.COMPOSITOR).modelos
    assert isinstance(forte.gerador, GeradorGemini) and forte.gerador is servicos.responder._gerador
    assert forte.identificador == "gemini:flash-x"


@pytest.mark.parametrize("valor", ["groq:a,,gemini:b", "gemini:b,openai:x"])
def test_cadeia_mal_escrita_diz_a_variavel_sem_o_valor(tmp_path, valor):
    with pytest.raises(composicao.ConfiguracaoInvalida) as erro:
        _config_app(tmp_path, f"RAG_MODELO_VERIFICADOR={valor}\nGROQ_API_KEY=gsk_x\n")
    assert "RAG_MODELO_VERIFICADOR aceita" in str(erro.value)
    assert "openai:x" not in str(erro.value)


def test_groq_sem_chave_num_papel_diz_a_variavel(tmp_path):
    with pytest.raises(composicao.ConfiguracaoInvalida, match="GROQ_API_KEY .* RAG_MODELO_COMPOSITOR"):
        _config_app(tmp_path, "RAG_MODELO_COMPOSITOR=gemini:f,groq:llama\n")


@pytest.mark.parametrize("valor", ["llama", "openai:gpt", "groq:", ":x"])
def test_modelo_mal_escrito_diz_a_variavel_sem_o_valor(tmp_path, valor):
    with pytest.raises(composicao.ConfiguracaoInvalida) as erro:
        _config_app(tmp_path, f"RAG_MODELO_MEDIO={valor}\n")
    assert str(erro.value) == (
        "RAG_MODELO_MEDIO aceita gemini:<modelo>, groq:<modelo>, ollama:<modelo>, separados por vírgula"
        " na ordem de tentativa (veja o .env.example)"
    )


def test_groq_sem_chave_diz_o_que_falta(tmp_path):
    with pytest.raises(composicao.ConfiguracaoInvalida, match="GROQ_API_KEY .* RAG_MODELO_LEVE"):
        _config_app(tmp_path, "RAG_MODELO_LEVE=groq:llama\n")


def test_chave_da_groq_nao_aparece_no_repr(tmp_path):
    config = _config_app(tmp_path, "RAG_MODELO_LEVE=groq:llama\nGROQ_API_KEY=gsk_segredo\n")
    assert "gsk_segredo" not in repr(config)
