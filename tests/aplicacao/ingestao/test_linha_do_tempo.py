"""Linha do tempo do repositório: a atividade por mês como ativo A3, só por regras (SPEC-025)."""

from datetime import UTC, datetime

from rag_fabrica.aplicacao.ingestao.ativos import MAXIMO_TITULOS_MES, montar_ativos
from rag_fabrica.aplicacao.ingestao.chunking import JANELA_PADRAO, janelas_com_cabecalho
from rag_fabrica.aplicacao.segredos import MASCARA
from rag_fabrica.dominio import Captura, ClasseAtivo, Discussao, MensagemCommit, TipoFonte
from tests import fakes

TOKEN = "ghp_" + "Z9y8X7w6V5" * 4


def _dia(texto: str) -> datetime:
    return datetime.fromisoformat(texto).replace(tzinfo=UTC)


def _commit(sha: str, data: str) -> MensagemCommit:
    return MensagemCommit(sha, datetime.fromisoformat(data), f"commit {sha}", [])


def _issue(numero, titulo, aberta, fechada=None, estado="open"):
    return Discussao(TipoFonte.ISSUE, numero, titulo, "", estado, _dia(aberta), [],
                     fechada_em=_dia(fechada) if fechada else None)


def _pr(numero, titulo, aberto, integrado=None, estado="merged"):
    return Discussao(TipoFonte.PR, numero, titulo, "", estado, _dia(aberto), [],
                     integrada_em=_dia(integrado) if integrado else None,
                     fechada_em=_dia(integrado) if integrado else None)


def _linhas_do_tempo(discussoes=(), mensagens=()):
    captura = Captura(fakes.REPO, "abc1234def", [])
    ativos, segredos = montar_ativos(captura, list(discussoes), list(mensagens))
    return [a for a in ativos if a.tipo_fonte is TipoFonte.LINHA_DO_TEMPO], segredos


DISCUSSOES = [
    _issue(1, "Definir layout", "2024-03-05", fechada="2024-04-02", estado="closed"),
    _pr(2, "Estrutura inicial", "2024-03-01", integrado="2024-03-03"),
    _pr(3, "Página de despesas", "2024-03-20", integrado="2024-03-28"),
    _pr(4, "Ideia abandonada", "2024-03-21", estado="closed"),
]
COMMITS = [
    _commit("a1", "2024-03-02T10:00:00-03:00"),
    _commit("a2", "2024-03-10T10:00:00-03:00"),
    # 31 de março à noite em Brasília: o mês é o que o git registrou, não o UTC
    _commit("a3", "2024-03-31T22:00:00-03:00"),
    _commit("b1", "2024-06-01T09:00:00-03:00"),
]


def test_atividade_por_mes_com_commits_prs_integrados_e_issues():
    [linha], _ = _linhas_do_tempo(DISCUSSOES, COMMITS)
    assert linha.texto == (
        "Linha do tempo (histórico do desenvolvimento) de fabrica-ifc/portal, de 2024-03 a 2024-06\n"
        "Por mês: commits em todos os ramos, PRs integrados e issues abertas e fechadas.\n"
        "\n"
        "2024-03: 3 commits.\n"
        "  PRs integrados: #2 Estrutura inicial; #3 Página de despesas.\n"
        "  Issues abertas: #1 Definir layout.\n"
        "2024-04: sem commits.\n"
        "  Issues fechadas: #1 Definir layout.\n"
        "2024-06: 1 commit."
    )
    assert "Ideia abandonada" not in linha.texto  # fechado sem integrar
    assert linha.cabecalho == linha.texto.splitlines()[0]
    assert (linha.caminho, linha.sha, linha.data) == ("linha-do-tempo/2024-03/2024-06", "abc1234def", "2024-03-01")


def test_e_da_classe_a3_e_o_filtro_de_outra_classe_a_tira():
    [linha], _ = _linhas_do_tempo(DISCUSSOES, COMMITS)
    assert linha.classe is ClasseAtivo.RACIOCINIO
    sem_a3 = [a for a in [linha] if a.classe is not ClasseAtivo.RACIOCINIO]
    assert sem_a3 == []


def test_titulo_com_segredo_sai_mascarado():
    [linha], segredos = _linhas_do_tempo([_issue(9, f"Vazou {TOKEN}", "2024-05-01")])
    assert TOKEN not in linha.texto and MASCARA in linha.texto
    assert segredos == 1


def test_mesma_entrada_da_o_mesmo_texto():
    assert _linhas_do_tempo(DISCUSSOES, COMMITS) == _linhas_do_tempo(list(reversed(DISCUSSOES)), COMMITS[::-1])


def test_camada_bruta_sem_as_datas_poe_pr_e_issue_no_mes_de_abertura():
    antigos = [_pr(5, "Sem data", "2024-02-10"), _issue(6, "Velha", "2024-02-11", estado="closed")]
    [linha], _ = _linhas_do_tempo(antigos)
    assert "2024-02: sem commits.\n  PRs integrados: #5 Sem data.\n  Issues abertas: #6 Velha.\n" \
           "  Issues fechadas: #6 Velha." in linha.texto


def test_teto_de_titulos_por_mes_e_categoria():
    prs = [_pr(n, f"PR {n}", "2024-01-02", integrado="2024-01-03") for n in range(1, MAXIMO_TITULOS_MES + 4)]
    [linha], _ = _linhas_do_tempo(prs)
    assert f"#{MAXIMO_TITULOS_MES} PR {MAXIMO_TITULOS_MES}" in linha.texto
    assert f"#{MAXIMO_TITULOS_MES + 1} " not in linha.texto
    assert "; e mais 3." in linha.texto


def test_titulo_longo_e_cortado():
    [linha], _ = _linhas_do_tempo([_issue(1, "x" * 300, "2024-01-02")])
    assert "x" * 300 not in linha.texto and "…" in linha.texto


def test_repositorio_grande_vira_periodos_consecutivos_cada_um_num_chunk():
    discussoes = [
        _pr(100 * ano + mes, f"Funcionalidade longa de nome {ano}-{mes}" + " detalhe" * 6,
            f"{ano}-{mes:02d}-02", integrado=f"{ano}-{mes:02d}-03")
        for ano in range(2019, 2025) for mes in range(1, 13)
    ]
    commits = [_commit(f"c{ano}{mes}", f"{ano}-{mes:02d}-05T10:00:00+00:00")
               for ano in range(2019, 2025) for mes in range(1, 13)]
    linhas, _ = _linhas_do_tempo(discussoes, commits)
    assert len(linhas) > 1
    periodos = [tuple(a.caminho.split("/")[1:]) for a in linhas]
    assert periodos[0][0] == "2019-01" and periodos[-1][1] == "2024-12"
    for (_, fim), (inicio, _) in zip(periodos, periodos[1:]):
        assert inicio > fim  # consecutivos, sem sobrepor nem pular mês com atividade
    for ativo in linhas:
        assert len(janelas_com_cabecalho(ativo.texto, JANELA_PADRAO, ativo.cabecalho)) == 1
        inicio, fim = ativo.caminho.split("/")[1:]
        assert ativo.cabecalho.endswith(f"de {inicio} a {fim}")
        assert ativo.data == f"{inicio}-01"
    meses = [l[:7] for a in linhas for l in a.texto.splitlines() if l[:4].isdigit()]
    assert len(meses) == 72 and meses == sorted(meses)


def test_sem_atividade_nao_ha_linha_do_tempo():
    assert _linhas_do_tempo() == ([], 0)


def test_periodo_de_um_mes_so():
    [linha], _ = _linhas_do_tempo(mensagens=[_commit("a1", "2024-03-02T10:00:00-03:00")])
    assert linha.cabecalho.endswith("de fabrica-ifc/portal, em 2024-03")
    assert linha.caminho == "linha-do-tempo/2024-03/2024-03"
