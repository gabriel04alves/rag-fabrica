"""Camada prata: ativos classificados e mascarados (RF15, RF18)."""

from datetime import UTC, datetime

from rag_fabrica.aplicacao.ingestao.ativos import montar_ativos
from rag_fabrica.aplicacao.segredos import MASCARA
from rag_fabrica.dominio import (
    Arquivo,
    Captura,
    ClasseAtivo,
    Comentario,
    Discussao,
    MensagemCommit,
    TipoFonte,
)
from tests import fakes

DATA = datetime(2026, 3, 1, 10, tzinfo=UTC)
TOKEN = "ghp_" + "Z9y8X7w6V5" * 4


def _captura(arquivos):
    return Captura(fakes.REPO, "abc123", [Arquivo(c, t) for c, t in arquivos.items()])


def test_arquivos_seguem_a_classificacao_e_o_ruido_sai():
    ativos, _ = montar_ativos(_captura({"README.md": "# Portal", "src/app.py": "x = 1", "uv.lock": "x"}), [], [])
    assert [(a.caminho, a.classe, a.tipo_fonte, a.sha) for a in ativos] == [
        ("README.md", ClasseAtivo.DOCUMENTACAO, TipoFonte.DOC, "abc123"),
        ("src/app.py", ClasseAtivo.CODIGO, TipoFonte.CODIGO, "abc123"),
    ]
    assert ativos[0].texto == "# Portal" and ativos[0].cabecalho == ""


def test_issue_e_pr_viram_a3_com_cabecalho_e_comentarios():
    issue = Discussao(TipoFonte.ISSUE, 12, "Login trava", "Trava com dois workers.", "closed", DATA,
                      [Comentario("Era o SQLite.", DATA)])
    pr = Discussao(TipoFonte.PR, 7, "Troca o banco", "", "merged", DATA,
                   [Comentario("Por que não pool?", DATA, "src/banco.py")])
    ativos, _ = montar_ativos(_captura({}), [issue, pr], [])
    a_issue, a_pr, _linha_do_tempo = ativos
    assert (a_issue.caminho, a_issue.classe, a_issue.tipo_fonte) == ("issues/12", ClasseAtivo.RACIOCINIO, TipoFonte.ISSUE)
    assert a_issue.cabecalho == "Issue #12: Login trava (closed)"
    assert a_issue.texto.splitlines()[0] == a_issue.cabecalho
    assert "Trava com dois workers." in a_issue.texto and "Era o SQLite." in a_issue.texto
    assert a_issue.sha == "abc123"
    assert (a_pr.caminho, a_pr.tipo_fonte) == ("pull/7", TipoFonte.PR)
    assert a_pr.cabecalho == "PR #7: Troca o banco (merged)"
    assert "Comentário de revisão em src/banco.py" in a_pr.texto


def test_commit_vira_a3_com_mensagem_e_arquivos():
    commit = MensagemCommit("f00dbabe1234", DATA, "Troca o banco\n\nO SQLite travava.",
                            [f"src/m{i}.py" for i in range(25)])
    ativo, _linha_do_tempo = montar_ativos(_captura({}), [], [commit])[0]
    assert (ativo.caminho, ativo.classe, ativo.tipo_fonte, ativo.sha) == (
        "commit/f00dbabe1234", ClasseAtivo.RACIOCINIO, TipoFonte.COMMIT, "f00dbabe1234"
    )
    assert ativo.cabecalho == "Commit f00dbab (2026-03-01): Troca o banco"
    assert "O SQLite travava." in ativo.texto
    assert "src/m19.py" in ativo.texto and "src/m20.py" not in ativo.texto
    assert "e mais 5" in ativo.texto


def test_commit_leva_os_ramos_que_o_contem():
    """SPEC-043: o filtro de ramo da SPEC-044 passa a valer para os commits."""
    commit = MensagemCommit("f00dbabe1234", DATA, "Troca o banco", [], ramos=("dev", "main"))
    ativo, _linha_do_tempo = montar_ativos(_captura({}), [], [commit])[0]
    assert ativo.ramos == ("dev", "main")
    assert not ativo.em_andamento and ativo.ramo == ""


def test_pr_leva_os_ramos_e_a_issue_nao():
    issue = Discussao(TipoFonte.ISSUE, 12, "Login trava", "", "open", DATA, [])
    pr = Discussao(TipoFonte.PR, 7, "Troca o banco", "", "merged", DATA, [], ramos=("feature/pg", "dev"))
    a_issue, a_pr, _linha_do_tempo = montar_ativos(_captura({}), [issue, pr], [])[0]
    assert a_pr.ramos == ("feature/pg", "dev") and a_issue.ramos == ()


def test_segredos_saem_do_texto_e_do_cabecalho_antes_do_chunk():
    issue = Discussao(TipoFonte.ISSUE, 1, f"token {TOKEN}", f"usei {TOKEN}", "open", DATA, [])
    commit = MensagemCommit("abc", DATA, f"remove {TOKEN}", [])
    ativos, segredos = montar_ativos(_captura({"src/cfg.py": f"T = '{TOKEN}'"}), [issue], [commit])
    assert all(TOKEN not in a.texto and TOKEN not in a.cabecalho for a in ativos)
    assert all(MASCARA in a.texto for a in ativos)
    assert segredos == 4  # arquivo, título, corpo e commit


def test_arquivo_de_varios_ramos_cita_o_padrao_ou_a_ponta_mais_recente():
    captura = fakes.ColetorFalso(por_ramo={
        "main": {"README.md": "# Portal"},
        "dev": {"README.md": "# Portal", "src/app.py": "x = 1"},
    }).capturar(fakes.REPO)
    ativos, _ = montar_ativos(captura, [], [])
    por_caminho = {a.caminho: a for a in ativos}
    readme, app = por_caminho["README.md"], por_caminho["src/app.py"]
    assert (readme.ramos, readme.ramo, readme.sha) == (("dev", "main"), "main", "ponta-main")
    assert (app.ramos, app.ramo, app.sha) == (("dev",), "dev", "ponta-dev")
    assert app.blob.startswith("blob-") and app.classe is ClasseAtivo.CODIGO
    # issues e PRs continuam citando a ponta do ramo padrão
    assert captura.sha == "ponta-main"


def test_issue_pr_e_commit_levam_a_data_e_arquivo_nao():
    issue = Discussao(TipoFonte.ISSUE, 3, "Bug", "", "open", datetime(2024, 5, 15, 23, tzinfo=UTC), [])
    pr = Discussao(TipoFonte.PR, 8, "Feat", "", "merged", datetime(2024, 5, 16, tzinfo=UTC), [])
    commit = MensagemCommit("f00dbabe1234", datetime.fromisoformat("2024-05-17T22:00:00-03:00"), "fix", [])
    ativos, _ = montar_ativos(_captura({"src/app.py": "x = 1"}), [issue, pr], [commit])
    datas = {a.caminho: a.data for a in ativos if a.tipo_fonte is not TipoFonte.LINHA_DO_TEMPO}
    # o commit fica no dia que o git registrou, como no cabeçalho
    assert datas == {"src/app.py": "", "issues/3": "2024-05-15", "pull/8": "2024-05-16",
                     "commit/f00dbabe1234": "2024-05-17"}
