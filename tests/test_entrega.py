"""Confere os arquivos da entrega com Docker Compose (SPEC-009, RNF05, RNF07)."""

from pathlib import Path

from rag_fabrica.composicao import CHAVES

RAIZ = Path(__file__).resolve().parents[1]

# O único valor do .env.example: o padrão de desenvolvimento, sobreposto no contêiner.
VALORES_PADRAO = {"RAG_DIR_DADOS": "dados"}


def _variaveis_do_exemplo() -> dict[str, str]:
    linhas = (RAIZ / ".env.example").read_text(encoding="utf-8").splitlines()
    pares = (linha.split("=", 1) for linha in linhas if linha.strip() and not linha.lstrip().startswith("#"))
    return {chave.strip(): valor.strip() for chave, valor in pares}


def test_env_example_lista_as_chaves_da_composicao():
    assert set(_variaveis_do_exemplo()) == set(CHAVES)


def test_env_example_nao_tem_valores():
    preenchidas = {k: v for k, v in _variaveis_do_exemplo().items() if v and VALORES_PADRAO.get(k) != v}
    assert preenchidas == {}



def _padroes_ignorados() -> set[str]:
    linhas = (RAIZ / "docker" / "Dockerfile.dockerignore").read_text(encoding="utf-8").splitlines()
    return {linha.strip() for linha in linhas if linha.strip() and not linha.startswith("#")}


def test_dockerignore_deixa_segredos_e_dados_fora_da_imagem():
    padroes = _padroes_ignorados()
    assert {".env", ".env.*", "!.env.example", "dados/", ".venv/", ".git/"} <= padroes


def test_imagem_nao_guarda_a_saida_em_buffer():
    # Sem isso, `docker compose logs worker` fica vazio (verificação da SPEC-009).
    assert "PYTHONUNBUFFERED=1" in (RAIZ / "docker" / "Dockerfile").read_text(encoding="utf-8")


def test_imagem_base_fixada_por_digest():
    # Tag como 3.13-slim muda com o tempo; o digest não (revisão acadêmica da SPEC-009).
    linha = next(l for l in (RAIZ / "docker" / "Dockerfile").read_text(encoding="utf-8").splitlines() if l.startswith("FROM "))
    assert linha.startswith("FROM python:3.13-slim-bookworm@sha256:")


def test_compose_monta_o_env_em_vez_de_virar_variavel_do_conteiner():
    # Com `env_file`, as chaves aparecem no `docker inspect` (revisão acadêmica da SPEC-009).
    compose = (RAIZ / "docker" / "compose.yaml").read_text(encoding="utf-8")
    assert "env_file" not in compose
    assert "source: ../.env" in compose and "target: /app/.env" in compose
    assert "read_only: true" in compose and "create_host_path: false" in compose


def test_compose_sobe_o_app_pelo_lancador_do_login():
    # O `servidor.py` entrega a seção `[auth]` ao Streamlit em memória (SPEC-014).
    compose = (RAIZ / "docker" / "compose.yaml").read_text(encoding="utf-8")
    assert "src/rag_fabrica/app/servidor.py" in compose
    assert "src/rag_fabrica/app/main.py" not in compose


def _servicos_do_compose():
    import yaml

    return yaml.safe_load((RAIZ / "docker" / "compose.yaml").read_text(encoding="utf-8"))["services"]


def test_compose_limita_cpu_e_memoria_do_app_e_do_worker_por_variaveis_com_padrao():
    # SPEC-049: sem limite, o OOM do kernel escolhe a vítima no host inteiro.
    servicos = _servicos_do_compose()
    for servico, prefixo in (("app", "RAG_APP"), ("worker", "RAG_WORKER")):
        s = servicos[servico]
        assert s["cpus"].startswith(f"${{{prefixo}_CPUS:-")
        assert s["mem_limit"].startswith(f"${{{prefixo}_MEMORIA:-")
        # Sem o teto de swap, o limite de memória deixaria o contêiner paginar em vez de parar.
        assert s["memswap_limit"] == s["mem_limit"]


def test_compose_iguala_as_threads_do_embedder_as_cpus_do_servico():
    servicos = _servicos_do_compose()
    for servico, prefixo in (("app", "RAG_APP"), ("worker", "RAG_WORKER")):
        ambiente = servicos[servico]["environment"]
        assert ambiente["RAG_EMBEDDER_THREADS"] == servicos[servico]["cpus"]
        assert ambiente["RAG_DIR_DADOS"] == "/dados" and ambiente["HF_HOME"] == "/modelos"
    assert servicos["worker"]["environment"]["RAG_WORKER_MEMORIA_MAX_MB"].startswith("${RAG_WORKER_MEMORIA_MAX_MB:-")


def test_compose_gira_os_logs_dos_dois_servicos():
    for servico in _servicos_do_compose().values():
        opcoes = servico["logging"]["options"]
        assert opcoes["max-size"] and opcoes["max-file"]


def test_nenhum_secrets_toml_versionado():
    # O segredo do OAuth fica só no `.env` (RNF05, SPEC-014).
    assert not list(RAIZ.glob(".streamlit/secrets.toml"))
    assert not list((RAIZ / "src").rglob("secrets.toml"))


def test_pesos_do_embedder_local_ficam_num_volume_e_o_torch_e_so_cpu():
    # SPEC-032: os pesos baixam uma vez, fora da imagem, e o PyTorch não traz CUDA.
    compose = (RAIZ / "docker" / "compose.yaml").read_text(encoding="utf-8")
    assert "HF_HOME: /modelos" in compose and "- modelos:/modelos" in compose
    pyproject = (RAIZ / "pyproject.toml").read_text(encoding="utf-8")
    assert 'torch = { index = "pytorch-cpu" }' in pyproject
    assert "download.pytorch.org/whl/cpu" in pyproject


def _processos_do_procfile() -> dict[str, str]:
    # SPEC-054: o Fabroku (Dokku) lê o `Procfile` da raiz; o Compose segue para a máquina local.
    linhas = (RAIZ / "Procfile").read_text(encoding="utf-8").splitlines()
    pares = (linha.split(":", 1) for linha in linhas if linha.strip() and not linha.startswith("#"))
    return {nome.strip(): comando.strip() for nome, comando in pares}


def test_procfile_declara_so_o_web_e_o_worker():
    assert set(_processos_do_procfile()) == {"web", "worker"}


def test_procfile_web_usa_as_opcoes_do_app_do_compose_com_a_porta_do_dokku():
    web = _processos_do_procfile()["web"].split()
    compose = _servicos_do_compose()["app"]["command"]
    esperado = [
        "--server.port=$PORT" if parte.startswith("--server.port=") else parte for parte in compose
    ]
    assert web == esperado


def test_procfile_worker_e_o_comando_do_worker_do_compose():
    assert _processos_do_procfile()["worker"].split() == _servicos_do_compose()["worker"]["command"]
