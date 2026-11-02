"""Autoria na prata e na ingestão: handles, ativos A5 e e-mail que nunca entra (SPEC-008)."""

from datetime import UTC, datetime

from rag_fabrica.aplicacao.ingestao.ativos import montar_ativos
from rag_fabrica.aplicacao.ingestao.ingerir import Ingerir
from rag_fabrica.dominio import (
    Arquivo,
    Captura,
    ClasseAtivo,
    Comentario,
    Discussao,
    MensagemCommit,
    TipoFonte,
)
from rag_fabrica.dominio.ingestao.autoria import SEM_CONTA
from tests import fakes

DATA = datetime(2026, 3, 1, 10, tzinfo=UTC)
EMAIL = "ana.silva@ifc.edu.br"
MENSAGENS = [
    MensagemCommit("a1a1", DATA, "Cria o login", ["src/auth/login.py", "README.md"], autor="id-ana"),
    MensagemCommit("a2a2", DATA, "Ajusta o login", ["src/auth/login.py"], autor="id-ana"),
    MensagemCommit("b1b1", DATA, "Tela", ["web/tela.js"], autor="id-beto"),
    MensagemCommit("s1s1", DATA, "Docs", ["README.md"], autor="id-sem"),
]
LOGINS = {"id-ana": "ana", "id-beto": "beto", "id-sem": None}
ARQUIVOS = {"src/auth/login.py": "def login(): pass", "web/tela.js": "tela()", "README.md": "# Portal"}


def _captura():
    return Captura(fakes.REPO, "abc123", [Arquivo(c, t) for c, t in ARQUIVOS.items()])


def _por_caminho(ativos):
    return {a.caminho: a for a in ativos}


def test_arquivo_leva_os_autores_do_caminho():
    ativos = _por_caminho(montar_ativos(_captura(), [], MENSAGENS, LOGINS)[0])
    assert ativos["src/auth/login.py"].autores == ("@ana",)
    assert ativos["README.md"].autores == ("@ana", SEM_CONTA)


def test_discussao_e_comentario_dizem_quem_escreveu():
    issue = Discussao(TipoFonte.ISSUE, 12, "Login trava", "Trava.", "closed", DATA,
                      [Comentario("Era o SQLite.", DATA, autor="beto"), Comentario("ok", DATA)], autor="ana")
    [ativo] = [a for a in montar_ativos(_captura(), [issue], [])[0] if a.tipo_fonte is TipoFonte.ISSUE]
    assert "Aberta por @ana em 2026-03-01." in ativo.texto
    assert "Comentário de @beto, em 2026-03-01:" in ativo.texto
    assert "Comentário, em 2026-03-01:\nok" in ativo.texto
    assert ativo.autores == ("@ana",)


def test_commit_leva_o_handle_no_cabecalho():
    ativos = _por_caminho(montar_ativos(_captura(), [], MENSAGENS, LOGINS)[0])
    assert ativos["commit/a1a1"].cabecalho == "Commit a1a1 (2026-03-01) por @ana: Cria o login"
    assert ativos["commit/s1s1"].cabecalho.startswith(f"Commit s1s1 (2026-03-01) por {SEM_CONTA}:")
    assert ativos["commit/a1a1"].autores == ("@ana",)


def test_sem_logins_nao_ha_autoria_nem_ativos_a5():
    ativos = montar_ativos(_captura(), [], MENSAGENS)[0]
    assert all(a.autores == () for a in ativos)
    assert not [a for a in ativos if a.classe is ClasseAtivo.AUTORIA]
    assert _por_caminho(ativos)["commit/a1a1"].cabecalho == "Commit a1a1 (2026-03-01): Cria o login"


def test_ativos_a5_do_repositorio_e_dos_diretorios_ate_dois_niveis():
    ativos = _por_caminho(montar_ativos(_captura(), [], MENSAGENS, LOGINS)[0])
    a5 = {c: a for c, a in ativos.items() if a.classe is ClasseAtivo.AUTORIA}
    assert set(a5) == {"autoria", "autoria/src", "autoria/src/auth", "autoria/web"}
    repo = a5["autoria"]
    assert repo.tipo_fonte is TipoFonte.AUTORIA and repo.sha == "abc123"
    assert "@ana: 2 commits" in repo.texto and "@beto: 1 commit" in repo.texto
    assert repo.autores[0] == "@ana"
    assert "src/auth/" in a5["autoria/src/auth"].texto and "@beto" not in a5["autoria/src/auth"].texto


def _caso(identidades, mensagens=MENSAGENS):
    return Ingerir(
        coletor=fakes.ColetorFalso(ARQUIVOS, sha="abc123"),
        embedder=fakes.EmbedderFalso(),
        indice=fakes.IndiceFalso(),
        catalogo=fakes.CatalogoFalso(),
        relogio=fakes.RelogioFalso(),
        historico=fakes.HistoricoFalso({}, mensagens={fakes.REPO.nome_completo: list(mensagens)}),
        rastreador=fakes.RastreadorFalso(),
        identidades=identidades,
    )


def test_ingestao_pede_um_sha_por_autor_e_conta_commits_sem_handle():
    identidades = fakes.IdentidadesFalsas({"a1a1": "ana", "b1b1": "beto"})
    caso = _caso(identidades)
    resultado = caso(fakes.REPO)
    [(shas, atualizar)] = identidades.pedidos
    assert sorted(shas) == ["a1a1", "b1b1", "s1s1"] and atualizar
    assert resultado.commits_sem_handle == 1
    chunks = [c for c, _ in caso._indice.colecoes[resultado.indexado.colecao]]
    login = next(c for c in chunks if c.caminho == "src/auth/login.py")
    assert login.autores == ("@ana",)
    assert ClasseAtivo.AUTORIA in resultado.ativos_por_classe


def test_reprocessar_nao_chama_a_rede_para_os_autores():
    identidades = fakes.IdentidadesFalsas({"a1a1": "ana"})
    caso = _caso(identidades)
    caso(fakes.REPO)
    caso(fakes.REPO, reprocessar=True)
    assert [a for _, a in identidades.pedidos] == [True, False]


def test_email_nunca_chega_ao_indice():
    """O adaptador git troca o e-mail pelo id opaco; aqui o id plantado não pode ser e-mail."""
    identidades = fakes.IdentidadesFalsas({"a1a1": "ana"})
    caso = _caso(identidades)
    resultado = caso(fakes.REPO)
    chunks = [c for c, _ in caso._indice.colecoes[resultado.indexado.colecao]]
    assert all(EMAIL not in c.texto and "id-ana" not in c.texto for c in chunks)
    assert all("id-" not in a for c in chunks for a in c.autores)


def test_resumo_a5_do_repositorio_em_bom_portugues():
    """Fecha a pendência "Português do ativo A5" (SPEC-038)."""
    ativos = _por_caminho(montar_ativos(_captura(), [], MENSAGENS, LOGINS)[0])
    repo, pasta = ativos["autoria"], ativos["autoria/src"]
    assert repo.cabecalho == f"Autoria do repositório em {fakes.REPO.nome_completo}"
    assert "Quem mais fez commits no repositório," in repo.texto
    assert pasta.cabecalho == f"Autoria de src/ em {fakes.REPO.nome_completo}"
    assert "Quem mais fez commits em src/," in pasta.texto
    assert " de o " not in repo.texto and " em o " not in repo.texto
