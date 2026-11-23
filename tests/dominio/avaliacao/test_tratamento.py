"""O que sai antes do juiz da fidelidade (SPEC-057)."""

from rag_fabrica.dominio.avaliacao import tratar

NOTA = "Parte desta resposta vem de ramos em andamento (feat-x), que ainda não estão no principal nem na integração."


def test_tira_geral_mermaid_e_notas_e_conta_o_que_saiu():
    texto = (
        "O login fica em src/login.py [1]. Um JWT é um token assinado [geral].\n\n"
        "```mermaid\nflowchart LR\n  A --> B\n```\n\n"
        "- O token vale 1 dia [2].\n- Tokens curtos são boa prática [Geral].\n\n" + NOTA
    )
    tratada = tratar(texto, [NOTA, "aviso que não está no texto"])
    assert tratada.texto == "O login fica em src/login.py [1]. - O token vale 1 dia [2]."
    assert (tratada.frases_gerais, tratada.diagramas, tratada.notas) == (2, 1, 1)
    assert tratada.original == len(texto) and 0 < tratada.fracao_removida < 1


def test_resposta_sem_nada_a_tirar_fica_igual_no_conteudo():
    tratada = tratar("O login fica em src/login.py [1].")
    assert tratada.texto == "O login fica em src/login.py [1]." and tratada.fracao_removida == 0


def test_resposta_so_de_geral_fica_vazia():
    assert tratar("Um serializer converte objetos [geral].").texto == ""
