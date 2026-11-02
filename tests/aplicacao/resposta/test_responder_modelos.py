"""O `responder` com o mapa de modelos do perfil versionado (SPEC-026: RF19, RNF03)."""

from dataclasses import replace

import pytest

from rag_fabrica.aplicacao.ingestao.ingerir import Ingerir
from rag_fabrica.aplicacao.resposta.prompt import INSTRUCOES_REESCRITA
from rag_fabrica.aplicacao.resposta.responder import Responder
from rag_fabrica.dominio import MapaModelos, Mensagem, Papel, PapelMensagem, Usuario
from rag_fabrica.dominio.resposta.agentes import PapelAgente
from rag_fabrica.portas import ProvedorIndisponivel
from tests import fakes
from tests.aplicacao.resposta.test_responder import ARQUIVOS

USUARIO = Usuario("ana@ifc.edu.br", Papel.USUARIO)
INSTANTE = fakes.RelogioFalso().agora()
HISTORICO = [
    Mensagem(PapelMensagem.USUARIO, "Como funciona o login?", INSTANTE),
    Mensagem(PapelMensagem.ASSISTENTE, "Pelo src/login.py [1].", INSTANTE),
]


@pytest.fixture
def ambiente():
    embedder, indice, catalogo = fakes.EmbedderFalso(), fakes.IndiceFalso(), fakes.CatalogoFalso()
    ingerir = Ingerir(
        fakes.ColetorFalso(ARQUIVOS, sha="abc123"), embedder, indice, catalogo, fakes.RelogioFalso(), **fakes.sem_a3()
    )
    ingerir(fakes.REPO)
    return embedder, indice, catalogo


def _com_mapa(cadeias: dict) -> object:
    return replace(fakes.PARAMETROS, modelos=MapaModelos.de(cadeias))


def _responder(ambiente, perfis, geradores, fallback=True):
    embedder, indice, catalogo = ambiente
    padrao = fakes.GeradorFalso("do perfil [1]")
    caso = Responder(
        embedder, indice, padrao, catalogo, fakes.RelogioFalso(), perfis, fakes.PseudonimizadorFalso(),
        provedores=fakes.ProvedoresFalsos(geradores), fallback=fallback,
    )
    return caso, padrao, catalogo


def test_modo_simples_usa_a_cadeia_do_papel_resposta_e_registra_a_versao(ambiente):
    resposta = fakes.GeradorFalso("pelo mapa [1]")
    perfis = fakes.PerfisFalso()
    perfis.criar_versao(_com_mapa({PapelAgente.RESPOSTA: ["p1:resposta"]}), INSTANTE)
    caso, padrao, catalogo = _responder(ambiente, perfis, {"p1:resposta": resposta})

    caso(USUARIO, "login", catalogo.listar_repositorios())

    assert padrao.chamadas == [] and [m for *_, m, _ in resposta.chamadas] == ["resposta"]
    consulta = catalogo.consultas[-1]
    assert consulta.perfil_versao == 2
    assert [(e.papel, e.modelo) for e in consulta.etapas] == [(PapelAgente.RESPOSTA, "p1:resposta")]


def test_modo_simples_reescreve_com_o_papel_resposta(ambiente):
    resposta = fakes.GeradorFalso("Como funciona o login?")
    perfis = fakes.PerfisFalso(_com_mapa({PapelAgente.RESPOSTA: ["p1:resposta"]}))
    caso, padrao, catalogo = _responder(ambiente, perfis, {"p1:resposta": resposta})

    caso(USUARIO, "E a senha?", catalogo.listar_repositorios(), historico=HISTORICO)

    assert padrao.chamadas == []
    assert resposta.chamadas[0][0] == INSTRUCOES_REESCRITA and len(resposta.chamadas) == 2


def test_sem_mapa_ou_sem_o_papel_vale_o_modelo_do_perfil(ambiente):
    outro = fakes.GeradorFalso("não deveria")
    for parametros in (fakes.PARAMETROS, _com_mapa({PapelAgente.COMPOSITOR: ["p1:forte"]})):
        caso, padrao, catalogo = _responder(ambiente, fakes.PerfisFalso(parametros), {"p1:forte": outro})
        caso(USUARIO, "login", catalogo.listar_repositorios())
        assert padrao.chamadas[0][2] == fakes.PARAMETROS.modelo
    assert outro.chamadas == []


def test_versao_fixada_usa_o_mapa_dela_mesmo_com_versao_nova(ambiente):
    """A rodada da SPEC-010 fixa a versão e desliga o fallback (RF19)."""
    da_2, da_3, reserva = (fakes.GeradorFalso("ok [1]") for _ in range(3))
    perfis = fakes.PerfisFalso()
    perfis.criar_versao(_com_mapa({PapelAgente.RESPOSTA: ["p1:a", "p2:reserva"]}), INSTANTE)
    perfis.criar_versao(_com_mapa({PapelAgente.RESPOSTA: ["p1:b"]}), INSTANTE)
    geradores = {"p1:a": da_2, "p1:b": da_3, "p2:reserva": reserva}
    caso, _, catalogo = _responder(ambiente, perfis, geradores, fallback=False)
    escopo = catalogo.listar_repositorios()

    caso(USUARIO, "login", escopo, versao_perfil=2)
    assert len(da_2.chamadas) == 1 and da_3.chamadas == []
    assert catalogo.consultas[-1].perfil_versao == 2

    # Sem fallback, só o primeiro modelo da cadeia responde: a sobrecarga derruba a pergunta.
    da_2.erro = ProvedorIndisponivel("p1 respondeu 503 ao gerar com a")
    with pytest.raises(ProvedorIndisponivel):
        caso(USUARIO, "login", escopo, versao_perfil=2)
    assert reserva.chamadas == []
    assert [e.modelo for e in catalogo.consultas[-1].etapas] == ["p1:a"]


def test_versao_fixada_inexistente_e_recusada(ambiente):
    caso, padrao, catalogo = _responder(ambiente, fakes.PerfisFalso(), {})
    with pytest.raises(ValueError, match="versão 7"):
        caso(USUARIO, "login", catalogo.listar_repositorios(), versao_perfil=7)
    assert padrao.chamadas == []


class GeradorQueMudaOPerfil(fakes.GeradorFalso):
    """Na primeira chamada, o admin cria outra versão no meio da pergunta."""

    def __init__(self, perfis, parametros):
        super().__init__("Como funciona o login? [1]")
        self.perfis, self.parametros = perfis, parametros

    def gerar(self, *args, **kwargs):
        if not self.chamadas:
            self.perfis.criar_versao(self.parametros, INSTANTE)
        return super().gerar(*args, **kwargs)


def test_o_mapa_e_lido_uma_vez_por_pergunta(ambiente):
    perfis = fakes.PerfisFalso(_com_mapa({PapelAgente.RESPOSTA: ["p1:a"]}))
    da_1 = GeradorQueMudaOPerfil(perfis, _com_mapa({PapelAgente.RESPOSTA: ["p1:b"]}))
    da_2 = fakes.GeradorFalso("não deveria")
    caso, _, catalogo = _responder(ambiente, perfis, {"p1:a": da_1, "p1:b": da_2})

    caso(USUARIO, "E a senha?", catalogo.listar_repositorios(), historico=HISTORICO)

    assert len(da_1.chamadas) == 2 and da_2.chamadas == []
    consulta = catalogo.consultas[-1]
    assert consulta.perfil_versao == 1 and {e.modelo for e in consulta.etapas} == {"p1:a"}


def test_provedor_do_mapa_sem_chave_vira_consulta_com_erro(ambiente):
    perfis = fakes.PerfisFalso(_com_mapa({PapelAgente.RESPOSTA: ["p2:m"]}))
    embedder, indice, catalogo = ambiente
    caso = Responder(
        embedder, indice, fakes.GeradorFalso("ok"), catalogo, fakes.RelogioFalso(), perfis,
        fakes.PseudonimizadorFalso(), provedores=fakes.ProvedoresFalsos(sem_chave={"p2": "P2_API_KEY"}),
    )

    with pytest.raises(ValueError, match="P2_API_KEY"):
        caso(USUARIO, "login", catalogo.listar_repositorios())

    assert "P2_API_KEY" in catalogo.consultas[-1].erro
