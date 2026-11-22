from datetime import UTC, datetime

from rag_fabrica.dominio import (
    Compartilhamento,
    CompartilhamentoInvalido,
    CompartilhamentoRevogado,
    Fonte,
    Mensagem,
    PapelMensagem,
    Resposta,
    hash_do_token,
    sem_consulta,
)

QUANDO = datetime(2026, 11, 22, tzinfo=UTC)


def test_hash_do_token_e_estavel_e_nao_contem_o_token():
    token = "abc-123_token"
    assert hash_do_token(token) == hash_do_token(token)
    assert hash_do_token(token) != hash_do_token(token + "x")
    assert token not in hash_do_token(token)
    assert len(hash_do_token(token)) == 64  # SHA-256 em hexadecimal


def test_compartilhamento_ativo_ate_ser_revogado():
    ativo = Compartilhamento(1, 7, 4, QUANDO)
    assert ativo.ativo
    assert not Compartilhamento(1, 7, 4, QUANDO, revogado_em=QUANDO).ativo


def test_sem_consulta_tira_o_id_da_consulta_e_mantem_o_resto():
    fonte = Fonte.__new__(Fonte)  # o conteúdo da fonte não importa aqui
    resposta = Resposta("texto", [fonte], consulta_id=9)
    mensagem = Mensagem(PapelMensagem.ASSISTENTE, "texto", QUANDO, resposta)
    copia = sem_consulta(mensagem)
    assert copia.resposta.consulta_id is None
    assert copia.resposta.fontes == [fonte]
    assert copia.texto == "texto" and copia.criada_em == QUANDO


def test_sem_consulta_deixa_a_pergunta_como_esta():
    pergunta = Mensagem(PapelMensagem.USUARIO, "e no frontend?", QUANDO)
    assert sem_consulta(pergunta) is pergunta


def test_erros_do_link_sao_recusas_em_portugues():
    # A interface trata `ValueError` como recusa com mensagem; o texto é para o usuário.
    assert issubclass(CompartilhamentoInvalido, ValueError)
    assert issubclass(CompartilhamentoRevogado, ValueError)
    assert "link" in str(CompartilhamentoInvalido())
    assert "revog" in str(CompartilhamentoRevogado())
