"""Adaptador git testado contra um repositório local, sem rede."""

import subprocess
from pathlib import Path

import pytest

from rag_fabrica.adaptadores.git import ColetorGit, ambiente_com_token
from rag_fabrica.dominio import Repositorio

REPO = Repositorio("fabrica-ifc", "portal")


def _git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-c", "user.name=teste", "-c", "user.email=teste@exemplo.invalid", *args],
        cwd=cwd, check=True, capture_output=True, text=True,
    ).stdout.strip()


@pytest.fixture
def origem(tmp_path) -> Path:
    raiz = tmp_path / "origem" / "fabrica-ifc" / "portal"
    raiz.mkdir(parents=True)
    _git(raiz, "init", "-q", "-b", "main")
    (raiz / "README.md").write_text("# Portal\n")
    (raiz / "src").mkdir()
    (raiz / "src" / "app.py").write_text("print('oi')\n")
    (raiz / "logo.bin").write_bytes(b"\x89PNG\x00\xff\xfe")
    (raiz / ".gitignore").write_text("ignorado.txt\n")
    (raiz / "ignorado.txt").write_text("fora do git\n")
    _git(raiz, "add", ".")
    _git(raiz, "commit", "-q", "-m", "inicial")
    return raiz


def _coletor(tmp_path) -> ColetorGit:
    return ColetorGit(tmp_path / "bruto", token=None, url_base=(tmp_path / "origem").as_uri())


def test_clona_na_camada_bruta_e_le_os_arquivos_versionados(tmp_path, origem):
    captura = _coletor(tmp_path).capturar(REPO)
    assert (tmp_path / "bruto" / "fabrica-ifc" / "portal" / ".git").is_dir()
    assert captura.sha == _git(origem, "rev-parse", "HEAD")
    conteudos = {a.caminho: a.conteudo for a in captura.arquivos}
    assert conteudos == {
        ".gitignore": "ignorado.txt\n",
        "README.md": "# Portal\n",
        "src/app.py": "print('oi')\n",
    }


def test_segunda_captura_atualiza_o_clone(tmp_path, origem):
    coletor = _coletor(tmp_path)
    coletor.capturar(REPO)
    (origem / "NOVO.md").write_text("novo\n")
    _git(origem, "add", ".")
    _git(origem, "commit", "-q", "-m", "novo")
    captura = coletor.capturar(REPO)
    assert captura.sha == _git(origem, "rev-parse", "HEAD")
    assert "NOVO.md" in {a.caminho for a in captura.arquivos}


def test_token_vai_no_cabecalho_e_nunca_na_url():
    ambiente = ambiente_com_token({"PATH": "/bin"}, "tok")
    assert ambiente["GIT_CONFIG_KEY_0"] == "http.extraHeader"
    assert ambiente["GIT_CONFIG_VALUE_0"].startswith("Authorization: Basic ")
    assert "tok" not in ambiente["GIT_CONFIG_VALUE_0"]  # vai em base64
    assert ambiente["PATH"] == "/bin"


def test_sem_token_o_ambiente_nao_muda():
    assert ambiente_com_token({"PATH": "/bin"}, None) == {"PATH": "/bin"}


def test_historico_le_o_git_log_sem_expor_o_email(tmp_path, origem):
    subprocess.run(
        ["git", "-c", "user.name=Outra Pessoa", "-c", "user.email=outra@exemplo.invalid",
         "commit", "-q", "--allow-empty", "-m", "segundo", "--date=2025-08-01T10:00:00+00:00"],
        cwd=origem, check=True, env={"GIT_COMMITTER_DATE": "2025-08-01T10:00:00+00:00", "PATH": "/usr/bin:/bin"},
    )
    coletor = _coletor(tmp_path)
    coletor.capturar(REPO)
    commits = coletor.commits(REPO)
    assert len(commits) == 2
    # do mais antigo ao mais recente na história: o último é o datado de 2025
    assert commits[1].data.year == 2025 and commits[1].data.tzinfo is not None
    assert commits[0].autor != commits[1].autor
    assert all("@" not in c.autor and "exemplo" not in c.autor for c in commits)


def test_historico_sem_clone_falha_com_mensagem(tmp_path):
    with pytest.raises(RuntimeError, match="camada bruta"):
        _coletor(tmp_path).commits(REPO)


def test_historico_le_todos_os_ramos(tmp_path, origem):
    _git(origem, "switch", "-q", "-c", "dev")
    (origem / "src" / "novo.py").write_text("x = 1\n")
    _git(origem, "add", ".")
    _git(origem, "commit", "-q", "-m", "trabalho no dev")
    _git(origem, "switch", "-q", "main")
    coletor = _coletor(tmp_path)
    captura = coletor.capturar(REPO)
    # os arquivos vêm de todos os ramos (ADR-0017, SPEC-024)
    assert {a.caminho: a.ramos for a in captura.arquivos}["src/novo.py"] == ("dev",)
    # os commits vêm de todos os ramos, sem repetir
    assert len(coletor.commits(REPO)) == 2
    ramos = {r.nome: r for r in coletor.ramos(REPO)}
    assert set(ramos) == {"main", "dev"}
    assert ramos["main"].padrao and not ramos["dev"].padrao
    assert ramos["dev"].ultimo_commit >= ramos["main"].ultimo_commit
    # a ponta de cada ramo, para reproduzir a contagem (RNF03)
    assert ramos["main"].sha == _git(origem, "rev-parse", "main")
    assert ramos["dev"].sha == _git(origem, "rev-parse", "dev")


def test_repositorio_vazio_falha_com_mensagem_clara(tmp_path):
    vazio = tmp_path / "origem" / "fabrica-ifc" / "portal"
    vazio.mkdir(parents=True)
    _git(vazio, "init", "-q", "-b", "main")
    coletor = _coletor(tmp_path)
    for _ in range(2):  # no clone novo e no clone que já existe
        with pytest.raises(RuntimeError) as erro:
            coletor.capturar(REPO)
        assert str(erro.value) == "repositório vazio, sem commits"


def test_captura_sem_atualizar_nao_faz_fetch(tmp_path, origem):
    coletor = _coletor(tmp_path)
    primeira = coletor.capturar(REPO)
    (origem / "NOVO.md").write_text("novo\n")
    _git(origem, "add", ".")
    _git(origem, "commit", "-q", "-m", "novo")
    # reprocessar lê só a camada bruta (ADR-0009)
    captura = coletor.capturar(REPO, atualizar=False)
    assert captura.sha == primeira.sha
    assert "NOVO.md" not in {a.caminho for a in captura.arquivos}


def test_captura_sem_atualizar_exige_o_clone(tmp_path, origem):
    with pytest.raises(RuntimeError, match="camada bruta"):
        _coletor(tmp_path).capturar(REPO, atualizar=False)


def test_mensagens_de_todos_os_ramos_sem_merges_e_sem_repetir(tmp_path, origem):
    _git(origem, "switch", "-q", "-c", "dev")
    (origem / "src" / "banco.py").write_text("x = 1\n")
    _git(origem, "add", ".")
    _git(origem, "commit", "-q", "-m", "Troca o SQLite pelo Postgres\n\nO SQLite travava com dois workers.")
    _git(origem, "switch", "-q", "main")
    (origem / "README.md").write_text("# Portal\n\nNovo.\n")
    _git(origem, "commit", "-q", "-am", "docs: atualiza o README")
    _git(origem, "merge", "-q", "--no-ff", "dev", "-m", "Merge branch 'dev'")
    coletor = _coletor(tmp_path)
    coletor.capturar(REPO)

    mensagens = coletor.mensagens(REPO)

    # inicial, o do dev e o do main; o merge fica de fora, e o commit do dev,
    # que está nos dois ramos, aparece uma vez
    assert sorted(m.mensagem.splitlines()[0] for m in mensagens) == [
        "Troca o SQLite pelo Postgres",
        "docs: atualiza o README",
        "inicial",
    ]
    por_titulo = {m.mensagem.splitlines()[0]: m for m in mensagens}
    dev = por_titulo["Troca o SQLite pelo Postgres"]
    assert dev.mensagem == "Troca o SQLite pelo Postgres\n\nO SQLite travava com dois workers."
    assert dev.arquivos == ["src/banco.py"]
    assert dev.sha == _git(origem, "rev-parse", "dev")
    assert dev.data.tzinfo is not None
    assert sorted(por_titulo["inicial"].arquivos) == [".gitignore", "README.md", "logo.bin", "src/app.py"]


def test_mensagens_trazem_os_ramos_que_contem_o_commit(tmp_path, origem):
    """SPEC-043: o commit guarda os ramos do remoto que o contêm, em ordem de nome."""
    _git(origem, "switch", "-q", "-c", "feature/banco")
    (origem / "src" / "banco.py").write_text("x = 1\n")
    _git(origem, "add", ".")
    _git(origem, "commit", "-q", "-m", "Banco novo")
    _git(origem, "switch", "-q", "main")
    _git(origem, "switch", "-q", "-c", "dev")
    _git(origem, "switch", "-q", "main")
    coletor = _coletor(tmp_path)
    coletor.capturar(REPO)

    por_titulo = {m.mensagem.splitlines()[0]: m for m in coletor.mensagens(REPO)}

    assert por_titulo["inicial"].ramos == ("dev", "feature/banco", "main")
    assert por_titulo["Banco novo"].ramos == ("feature/banco",)


def test_captura_le_todos_os_ramos_sem_checkout(tmp_path, origem):
    """Cada par caminho e blob vem uma vez, com os ramos que o contêm (SPEC-024)."""
    _git(origem, "switch", "-q", "-c", "dev")
    (origem / "src" / "app.py").write_text("print('dev')\n")
    (origem / "src" / "so_dev.py").write_text("x = 1\n")
    _git(origem, "add", ".")
    _git(origem, "commit", "-q", "-m", "trabalho no dev")
    _git(origem, "switch", "-q", "main")
    coletor = _coletor(tmp_path)

    captura = coletor.capturar(REPO)

    versoes = sorted((a.caminho, a.ramos, a.conteudo) for a in captura.arquivos)
    assert versoes == [
        (".gitignore", ("dev", "main"), "ignorado.txt\n"),
        ("README.md", ("dev", "main"), "# Portal\n"),
        ("src/app.py", ("dev",), "print('dev')\n"),
        ("src/app.py", ("main",), "print('oi')\n"),
        ("src/so_dev.py", ("dev",), "x = 1\n"),
    ]
    blobs = {(a.caminho, a.ramos): a.blob for a in captura.arquivos}
    assert blobs[("src/app.py", ("dev",))] == _git(origem, "rev-parse", "dev:src/app.py")
    assert blobs[("src/app.py", ("main",))] != blobs[("src/app.py", ("dev",))]
    assert captura.sha == _git(origem, "rev-parse", "main")
    pontas = {r.nome: (r.sha, r.padrao) for r in captura.ramos}
    assert pontas == {
        "main": (_git(origem, "rev-parse", "main"), True),
        "dev": (_git(origem, "rev-parse", "dev"), False),
    }
    # sem checkout: a árvore de trabalho do clone não ganha o arquivo do dev
    assert not (tmp_path / "bruto" / "fabrica-ifc" / "portal" / "src" / "so_dev.py").exists()


def test_captura_ignora_link_simbolico(tmp_path, origem):
    (origem / "atalho.py").symlink_to("src/app.py")
    _git(origem, "add", ".")
    _git(origem, "commit", "-q", "-m", "atalho")
    captura = _coletor(tmp_path).capturar(REPO)
    assert "atalho.py" not in {a.caminho for a in captura.arquivos}


def test_mensagens_trazem_o_autor_opaco_e_nunca_o_email(tmp_path, origem):
    subprocess.run(
        ["git", "-c", "user.name=Outra Pessoa", "-c", "user.email=Outra@Exemplo.invalid",
         "commit", "-q", "--allow-empty", "-m", "segundo"],
        cwd=origem, check=True,
    )
    coletor = _coletor(tmp_path)
    coletor.capturar(Repositorio("fabrica-ifc", "portal"))
    mensagens = coletor.mensagens(Repositorio("fabrica-ifc", "portal"))
    commits = coletor.commits(Repositorio("fabrica-ifc", "portal"))
    autores = {m.autor for m in mensagens}
    assert len(autores) == 2
    # O mesmo id do inventário, que já não expõe o e-mail.
    assert autores == {c.autor for c in commits}
    assert not any("@" in m.autor or "exemplo" in m.autor.lower() for m in mensagens)


def test_arvore_e_o_ramo_padrao_inteiro_com_binarios_e_sem_links(tmp_path, origem):
    """A árvore do mapa do repositório (SPEC-038): só o ramo padrão, no SHA ingerido."""
    (origem / "atalho.py").symlink_to("src/app.py")
    _git(origem, "add", ".")
    _git(origem, "commit", "-q", "-m", "atalho")
    _git(origem, "switch", "-q", "-c", "dev")
    (origem / "src" / "so_dev.py").write_text("x = 1\n")
    _git(origem, "add", ".")
    _git(origem, "commit", "-q", "-m", "trabalho no dev")
    _git(origem, "switch", "-q", "main")

    captura = _coletor(tmp_path).capturar(REPO)

    assert captura.arvore == (".gitignore", "README.md", "logo.bin", "src/app.py")
    # o reprocessamento lê a mesma árvore do clone, sem rede
    assert _coletor(tmp_path).capturar(REPO, atualizar=False).arvore == captura.arvore


def _origem_com_arquivo_grande(origem: Path) -> str:
    """Um arquivo de texto de 5 KB no ramo padrão e noutro ramo; devolve o blob."""
    (origem / "dados.csv").write_text("a,b\n" * 1280)
    _git(origem, "add", ".")
    _git(origem, "commit", "-q", "-m", "dados")
    _git(origem, "branch", "outro")
    return _git(origem, "rev-parse", "HEAD:dados.csv")


def test_blob_acima_do_teto_nao_e_lido_e_continua_na_arvore(tmp_path, origem):
    blob = _origem_com_arquivo_grande(origem)
    coletor = ColetorGit(tmp_path / "bruto", token=None, url_base=(tmp_path / "origem").as_uri(), tamanho_maximo=2048)
    lidos = []
    executar = coletor._executar
    coletor._executar = lambda cwd, args, entrada=None: (
        lidos.append(entrada) if args[:1] == ["cat-file"] else None
    ) or executar(cwd, args, entrada)

    captura = coletor.capturar(REPO)

    assert "dados.csv" not in {a.caminho for a in captura.arquivos}
    assert "dados.csv" in captura.arvore
    assert all(blob.encode() not in entrada for entrada in lidos)


def test_teto_nao_muda_o_resto_da_captura(tmp_path, origem):
    _origem_com_arquivo_grande(origem)
    url = (tmp_path / "origem").as_uri()
    sem_teto = ColetorGit(tmp_path / "a", token=None, url_base=url).capturar(REPO)
    com_teto = ColetorGit(tmp_path / "b", token=None, url_base=url, tamanho_maximo=2048).capturar(REPO)

    assert [a for a in sem_teto.arquivos if a.caminho != "dados.csv"] == com_teto.arquivos
    assert "dados.csv" in {a.caminho for a in sem_teto.arquivos}  # sem teto, nada muda
    assert (sem_teto.sha, sem_teto.ramos, sem_teto.arvore) == (com_teto.sha, com_teto.ramos, com_teto.arvore)


def test_arquivo_no_teto_exato_ainda_e_lido(tmp_path, origem):
    tamanho = len((origem / "README.md").read_bytes())
    coletor = ColetorGit(tmp_path / "bruto", token=None, url_base=(tmp_path / "origem").as_uri(), tamanho_maximo=tamanho)
    assert "README.md" in {a.caminho for a in coletor.capturar(REPO).arquivos}


def test_clone_novo_nao_faz_checkout_da_copia_de_trabalho(tmp_path, origem):
    # Nada lê a cópia de trabalho: os arquivos saem das árvores dos ramos (SPEC-049).
    _coletor(tmp_path).capturar(REPO)
    clone = tmp_path / "bruto" / "fabrica-ifc" / "portal"
    assert sorted(p.name for p in clone.iterdir()) == [".git"]


def test_clone_antigo_com_checkout_continua_funcionando_com_a_mesma_captura(tmp_path, origem):
    novo = _coletor(tmp_path).capturar(REPO)

    antigo_raiz = tmp_path / "antigo"
    destino = antigo_raiz / "bruto" / "fabrica-ifc" / "portal"
    destino.parent.mkdir(parents=True)
    _git(destino.parent, "clone", "-q", (tmp_path / "origem" / "fabrica-ifc" / "portal").as_uri(), "portal")
    assert (destino / "README.md").exists()  # o clone antigo tem a cópia de trabalho
    (origem / "NOVO.md").write_text("novo\n")
    _git(origem, "add", ".")
    _git(origem, "commit", "-q", "-m", "novo")

    antigo = ColetorGit(antigo_raiz / "bruto", token=None, url_base=(tmp_path / "origem").as_uri())
    atualizado = antigo.capturar(REPO)
    assert {a.caminho for a in atualizado.arquivos} == {a.caminho for a in novo.arquivos} | {"NOVO.md"}
    sem_novo = [a for a in atualizado.arquivos if a.caminho != "NOVO.md"]
    assert sem_novo == novo.arquivos
