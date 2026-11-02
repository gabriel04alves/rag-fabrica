"""`responder` com histórico: reescrita, abstenção e no máximo duas chamadas (SPEC-007)."""

from dataclasses import replace
from datetime import UTC, datetime

import pytest

from rag_fabrica.aplicacao.resposta.prompt import INSTRUCOES, INSTRUCOES_REESCRITA
from rag_fabrica.aplicacao.resposta.responder import RESPOSTA_SEM_TRECHOS, Responder
from rag_fabrica.dominio import Mensagem, PapelMensagem, Papel, Projeto, Usuario
from tests.aplicacao.resposta.test_responder import ambiente  # noqa: F401
from tests import fakes

USUARIO = Usuario("ana@ifc.edu.br", Papel.USUARIO)
QUANDO = datetime(2026, 10, 19, tzinfo=UTC)
HISTORICO = [
    Mensagem(PapelMensagem.USUARIO, "Como funciona o login?", QUANDO),
    Mensagem(PapelMensagem.ASSISTENTE, "O login chama autenticar [1].", QUANDO),
]
PROJETO = Projeto(3, "Portal", [fakes.REPO])


class GeradorRoteiro(fakes.GeradorFalso):
    """Devolve a reescrita na primeira chamada e a resposta na segunda."""

    def __init__(self, reescrita: str, resposta: str):
        super().__init__(resposta)
        self.reescrita = reescrita

    def gerar(self, instrucoes, conteudo, modelo, temperatura):
        geracao = super().gerar(instrucoes, conteudo, modelo, temperatura)
        if instrucoes == INSTRUCOES_REESCRITA:
            return replace(geracao, texto=self.reescrita)
        return geracao


def _caso(ambiente, gerador, limiar=2.0):  # noqa: F811
    embedder, indice, catalogo = ambiente
    perfis = fakes.PerfisFalso(replace(fakes.PARAMETROS, limiar=limiar))
    caso = Responder(embedder, indice, gerador, catalogo, fakes.RelogioFalso(), perfis, fakes.PseudonimizadorFalso())
    return caso, catalogo


def test_sem_historico_faz_uma_so_chamada(ambiente):  # noqa: F811
    gerador = GeradorRoteiro("nunca", "ok [1]")
    caso, catalogo = _caso(ambiente, gerador)
    caso(USUARIO, "Como funciona o login?", catalogo.listar_repositorios())
    assert [c[0] for c in gerador.chamadas] == [INSTRUCOES]
    assert catalogo.consultas[-1].pergunta_reescrita is None


def test_com_historico_reescreve_e_depois_responde(ambiente):  # noqa: F811
    gerador = GeradorRoteiro("Como rodar o portal com docker?", "Use docker compose up [1].")
    caso, catalogo = _caso(ambiente, gerador)
    resposta = caso(USUARIO, "e para rodar?", catalogo.listar_repositorios(), historico=HISTORICO)
    assert [c[0] for c in gerador.chamadas] == [INSTRUCOES_REESCRITA, INSTRUCOES]
    reescrita, conteudo = gerador.chamadas[0][1], gerador.chamadas[1][1]
    assert "Como funciona o login?" in reescrita and "e para rodar?" in reescrita
    assert "Pergunta: Como rodar o portal com docker?" in conteudo
    assert "<historico>" in conteudo
    # A busca usou a reescrita: o README do docker veio entre os trechos.
    assert "docker compose up" in conteudo
    assert resposta.fontes and not resposta.abstencao
    consulta = catalogo.consultas[-1]
    assert consulta.pergunta == "e para rodar?"
    assert consulta.pergunta_reescrita == "Como rodar o portal com docker?"
    assert consulta.tokens_entrada == 200 and consulta.tokens_saida == 40


def test_reescrita_vazia_busca_com_a_pergunta_original(ambiente):  # noqa: F811
    gerador = GeradorRoteiro("   ", "ok [1]")
    caso, catalogo = _caso(ambiente, gerador)
    caso(USUARIO, "login", catalogo.listar_repositorios(), historico=HISTORICO)
    assert "Pergunta: login" in gerador.chamadas[-1][1]


def test_abstencao_nao_chama_o_gerador_da_resposta(ambiente):  # noqa: F811
    gerador = GeradorRoteiro("Qual o deploy do projeto Inexistente?", "nunca")
    caso, catalogo = _caso(ambiente, gerador, limiar=0.0)
    resposta = caso(USUARIO, "e o Inexistente?", catalogo.listar_repositorios(), historico=HISTORICO)
    assert [c[0] for c in gerador.chamadas] == [INSTRUCOES_REESCRITA]
    assert resposta.abstencao and resposta.texto == RESPOSTA_SEM_TRECHOS and resposta.fontes == []


def test_pergunta_sobre_projeto_inexistente_recebe_abstencao(ambiente):  # noqa: F811
    gerador = GeradorRoteiro("", "nunca")
    caso, catalogo = _caso(ambiente, gerador, limiar=0.3)
    resposta = caso(USUARIO, "Qual o cronograma do projeto Zeppelin?", catalogo.listar_repositorios())
    assert resposta.abstencao and gerador.chamadas == []
    assert catalogo.consultas[-1].resposta.abstencao


@pytest.mark.parametrize("historico", [[], HISTORICO])
def test_nunca_passa_de_duas_chamadas(ambiente, historico):  # noqa: F811
    gerador = GeradorRoteiro("login", "ok [1]")
    caso, catalogo = _caso(ambiente, gerador)
    for _ in range(3):
        caso(USUARIO, "login", catalogo.listar_repositorios(), historico=historico)
    assert len(gerador.chamadas) == 3 * (2 if historico else 1)


def test_registra_projeto_e_conversa(ambiente):  # noqa: F811
    gerador = GeradorRoteiro("", "ok [1]")
    caso, catalogo = _caso(ambiente, gerador)
    caso(USUARIO, "login", catalogo.listar_repositorios(), projeto=PROJETO, conversa_id=9)
    consulta = catalogo.consultas[-1]
    assert (consulta.projeto_id, consulta.projeto, consulta.conversa_id) == (3, "Portal", 9)


def test_pergunta_com_segredo_pede_alerta_sem_mascarar(ambiente):  # noqa: F811
    gerador = GeradorRoteiro("", "ok [1]")
    caso, catalogo = _caso(ambiente, gerador)
    token = "ghp_" + "a" * 36
    caso(USUARIO, f"login com o token {token}", catalogo.listar_repositorios())
    conteudo = gerador.chamadas[-1][1]
    assert "alerte" in conteudo and token in conteudo


def test_fonte_de_outro_ramo_sai_com_o_ramo(ambiente):  # noqa: F811
    embedder, indice, catalogo = ambiente
    escopo = catalogo.listar_repositorios()
    colecao = escopo[0].colecao
    indice.colecoes[colecao] = [(replace(c, ramo="feat/x"), v) for c, v in indice.colecoes[colecao]]
    escopo = [replace(escopo[0], ramos=fakes.RAMOS)]
    gerador = GeradorRoteiro("", "ok [1]")
    caso, _ = _caso(ambiente, gerador)
    resposta = caso(USUARIO, "login", escopo)
    assert resposta.fontes[0].ramo == "feat/x"


def test_marcador_do_modelo_vira_abstencao_sem_fontes(ambiente):  # noqa: F811
    from rag_fabrica.aplicacao.resposta.prompt import MARCADOR_ABSTENCAO

    gerador = GeradorRoteiro("", f"{MARCADOR_ABSTENCAO}\nOs trechos não falam do projeto Zeppelin.")
    caso, catalogo = _caso(ambiente, gerador)
    resposta = caso(USUARIO, "Qual o cronograma do projeto Zeppelin?", catalogo.listar_repositorios())
    assert resposta.abstencao and resposta.fontes == []
    assert resposta.texto.startswith(RESPOSTA_SEM_TRECHOS)
    assert "Zeppelin" in resposta.texto and MARCADOR_ABSTENCAO not in resposta.texto
    assert catalogo.consultas[-1].resposta.abstencao
    # Os trechos consultados ficam no log, para a avaliação da recuperação.
    assert catalogo.consultas[-1].trechos


def test_marcador_no_meio_da_resposta_nao_e_abstencao(ambiente):  # noqa: F811
    from rag_fabrica.aplicacao.resposta.prompt import MARCADOR_ABSTENCAO

    gerador = GeradorRoteiro("", f"O login chama autenticar [1]. {MARCADOR_ABSTENCAO}")
    caso, catalogo = _caso(ambiente, gerador)
    assert not caso(USUARIO, "login", catalogo.listar_repositorios()).abstencao


def test_origem_da_abstencao_fica_registrada(ambiente):  # noqa: F811
    from rag_fabrica.aplicacao.resposta.prompt import MARCADOR_ABSTENCAO
    from rag_fabrica.dominio import OrigemAbstencao

    gerador = GeradorRoteiro("", f"{MARCADOR_ABSTENCAO} nada")
    caso, catalogo = _caso(ambiente, gerador)
    assert caso(USUARIO, "Zeppelin?", catalogo.listar_repositorios()).origem_abstencao is OrigemAbstencao.MODELO
    caso_limiar, _ = _caso(ambiente, gerador, limiar=0.0)
    assert caso_limiar(USUARIO, "Zeppelin?", catalogo.listar_repositorios()).origem_abstencao is OrigemAbstencao.LIMIAR
    gerador.resposta = "ok [1]"
    assert caso(USUARIO, "login", catalogo.listar_repositorios()).origem_abstencao is None


def test_citacao_em_lista_vira_citacoes_separadas_e_renumeradas(ambiente):  # noqa: F811
    gerador = GeradorRoteiro("", "")
    caso, catalogo = _caso(ambiente, gerador)
    escopo = catalogo.listar_repositorios()
    gerador.resposta = "Usa Python [3, 1] e docker [2 ,3]."
    resposta = caso(USUARIO, "login banco docker", escopo)
    assert resposta.texto == "Usa Python [1][2] e docker [3][1]."
    assert len(resposta.fontes) == 3 and resposta.fontes_citadas


def _com_autores(ambiente, autores):  # noqa: F811
    embedder, indice, catalogo = ambiente
    colecao = catalogo.listar_repositorios()[0].colecao
    indice.colecoes[colecao] = [(replace(c, autores=autores), v) for c, v in indice.colecoes[colecao]]


def test_fonte_leva_os_autores_do_chunk(ambiente):  # noqa: F811
    _com_autores(ambiente, ("@ana",))
    gerador = GeradorRoteiro("", "ok [1]")
    caso, catalogo = _caso(ambiente, gerador)
    resposta = caso(USUARIO, "login", catalogo.listar_repositorios())
    assert resposta.fontes[0].autores == ("@ana",)


def test_abstencao_pelo_limiar_sugere_quem_trabalhou_na_area(ambiente):  # noqa: F811
    from rag_fabrica.dominio.ingestao.autoria import SEM_CONTA

    _com_autores(ambiente, ("@ana", SEM_CONTA, "@beto"))
    gerador = GeradorRoteiro("", "nunca")
    caso, catalogo = _caso(ambiente, gerador, limiar=0.0)
    resposta = caso(USUARIO, "login", catalogo.listar_repositorios())
    assert resposta.abstencao and gerador.chamadas == []
    assert resposta.autores_sugeridos == ("@ana", "@beto")
    assert "Quem trabalhou na área: @ana, @beto." in resposta.texto


def test_abstencao_pelo_modelo_tambem_sugere(ambiente):  # noqa: F811
    from rag_fabrica.aplicacao.resposta.prompt import MARCADOR_ABSTENCAO

    _com_autores(ambiente, ("@ana",))
    gerador = GeradorRoteiro("", f"{MARCADOR_ABSTENCAO} falta o deploy")
    caso, catalogo = _caso(ambiente, gerador)
    resposta = caso(USUARIO, "login", catalogo.listar_repositorios())
    assert resposta.abstencao and resposta.autores_sugeridos == ("@ana",)
    assert resposta.texto.endswith("Quem trabalhou na área: @ana.")


def test_abstencao_sem_autoria_nao_sugere(ambiente):  # noqa: F811
    gerador = GeradorRoteiro("", "nunca")
    caso, catalogo = _caso(ambiente, gerador, limiar=0.0)
    resposta = caso(USUARIO, "login", catalogo.listar_repositorios())
    assert resposta.autores_sugeridos == () and "Quem trabalhou" not in resposta.texto
