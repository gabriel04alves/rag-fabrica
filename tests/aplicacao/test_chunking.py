from rag_fabrica.aplicacao.ingestao.chunking import JANELA_PADRAO, Janela, janelas, janelas_com_cabecalho


def _texto(n: int, largura: int = 10) -> str:
    return "\n".join(f"{i:0{largura}d}" for i in range(1, n + 1))


def test_nome_da_janela_padrao():
    assert JANELA_PADRAO.nome == "janela-60-15"


def test_arquivo_curto_vira_um_chunk():
    resultado = janelas("a\nb\nc", JANELA_PADRAO)
    assert resultado == [(1, 3, "a\nb\nc")]


def test_janela_desliza_com_sobreposicao():
    resultado = janelas(_texto(130, 3), Janela(linhas=60, sobreposicao=15, max_caracteres=10_000))
    assert [(a, b) for a, b, _ in resultado] == [(1, 60), (46, 105), (91, 130)]
    primeiro = resultado[0][2].splitlines()
    assert primeiro[0] == "001" and primeiro[-1] == "060"


def test_teto_de_caracteres_encurta_a_janela():
    janela = Janela(linhas=60, sobreposicao=15, max_caracteres=200)
    resultado = janelas(_texto(100, 39), janela)  # 40 caracteres por linha com o \n
    assert all(len(texto) <= 200 for _, _, texto in resultado)
    assert resultado[0][:2] == (1, 5)
    assert resultado[-1][1] == 100


def test_linha_maior_que_o_teto_e_truncada():
    resultado = janelas("x" * 500 + "\nfim", Janela(60, 15, max_caracteres=100))
    assert resultado[0] == (1, 1, "x" * 100)
    assert resultado[-1][1] == 2


def test_janela_padrao_respeita_2048_tokens_no_pior_caso():
    # Pior caso estimado: 2 caracteres por token.
    resultado = janelas(_texto(500, 200), JANELA_PADRAO)
    assert all(len(texto) / 2 <= 2048 for _, _, texto in resultado)


def test_ignora_janelas_so_com_espacos():
    assert janelas("\n\n   \n", JANELA_PADRAO) == []


def test_cabecalho_se_repete_a_partir_do_segundo_chunk():
    janela = Janela(linhas=60, sobreposicao=15, max_caracteres=10_000)
    resultado = janelas_com_cabecalho(_texto(100, 3), janela, "Issue #12: Login trava")
    assert [(a, b) for a, b, _ in resultado] == [(1, 60), (46, 100)]
    assert resultado[0][2].startswith("001\n")  # o primeiro já começa no cabeçalho do ativo
    assert resultado[1][2].startswith("Issue #12: Login trava\n046\n")


def test_teto_desconta_o_cabecalho():
    janela = Janela(linhas=60, sobreposicao=15, max_caracteres=100)
    cabecalho = "PR #7: título"
    for _, _, texto in janelas_com_cabecalho(_texto(200, 9), janela, cabecalho):
        assert len(texto) <= 100


def test_sem_cabecalho_e_a_janela_comum():
    assert janelas_com_cabecalho("a\nb", JANELA_PADRAO, "") == janelas("a\nb", JANELA_PADRAO)
