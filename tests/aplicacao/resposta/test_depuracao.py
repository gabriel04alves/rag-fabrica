"""O modo desenvolvedor: o rastro de cada passo de uma pergunta, só para admin (SPEC-039)."""

from dataclasses import replace

import pytest

from rag_fabrica.aplicacao.resposta.chamadas import Chamadas
from rag_fabrica.aplicacao.resposta.responder import Responder
from rag_fabrica.dominio import AcessoNegado, Papel, Usuario
from rag_fabrica.dominio.resposta.agentes import ModoResposta, PapelAgente, SituacaoEtapa
from rag_fabrica.dominio.resposta.depuracao import TipoEvento
from rag_fabrica.portas import ModeloEscolhido
from tests import fakes
from tests.aplicacao.resposta.multiagente import mundo as mundo_multiagente
from tests.aplicacao.resposta.multiagente.test_fluxo import RESPOSTAS, GeradorDosPapeis
from tests.aplicacao.chat.test_conversas import ANA, mundo  # noqa: F401 (fixture)

TOKEN = "ghp_" + "a1B2c3D4e5" * 3 + "f6G7h8"


def _escolhido(gerador):
    return ModeloEscolhido(gerador, "modelo-x", "prov:modelo-x")


def test_cada_chamada_avisa_o_observador_com_entrada_saida_e_etapa():
    observador = fakes.ObservadorFalso()
    chamadas = Chamadas(fakes.RelogioFalso(passo=0.5), observador=observador)

    chamadas.gerar(PapelAgente.ORQUESTRADOR, _escolhido(fakes.GeradorFalso("{}")), "instr", "conteudo", 0.0)

    [_, evento] = observador.eventos
    assert evento.tipo is TipoEvento.CHAMADA and evento.papel is PapelAgente.ORQUESTRADOR
    assert (evento.instrucoes, evento.entrada, evento.saida) == ("instr", "conteudo", "{}")
    assert evento.etapa == chamadas.etapas[0]
    assert evento.etapa.latencia_ms == 500 and evento.etapa.modelo == "prov:modelo-x"


def test_entrada_e_saida_saem_com_os_segredos_mascarados():
    observador = fakes.ObservadorFalso()
    chamadas = Chamadas(observador=observador)

    chamadas.gerar(PapelAgente.RESPOSTA, _escolhido(fakes.GeradorFalso(f"o token é {TOKEN}")), "i", TOKEN, 0.0)

    for evento in observador.eventos:
        assert TOKEN not in evento.entrada and TOKEN not in evento.saida


def test_falha_e_orcamento_tambem_avisam():
    observador = fakes.ObservadorFalso()
    gerador = fakes.GeradorFalso("ok")
    gerador.erro = RuntimeError("cota")
    chamadas = Chamadas(fakes.RelogioFalso(), teto=1, observador=observador)

    with pytest.raises(RuntimeError):
        chamadas.gerar(PapelAgente.ORQUESTRADOR, _escolhido(gerador), "i", "c", 0.0)
    with pytest.raises(Exception):
        chamadas.gerar(PapelAgente.COMPOSITOR, _escolhido(gerador), "i", "c", 0.0)

    fechadas = [e for e in observador.eventos if e.tipo is TipoEvento.CHAMADA]
    assert [e.etapa.situacao for e in fechadas] == [SituacaoEtapa.FALHA, SituacaoEtapa.ORCAMENTO]
    assert fechadas[0].saida == "" and "cota" in fechadas[0].etapa.erro
    # Só a chamada feita teve início; a recusada pelo teto não foi chamada.
    assert [e.etapa.ordem for e in observador.eventos if e.tipo is TipoEvento.INICIO] == [1]


def test_o_inicio_da_chamada_vem_antes_com_papel_modelo_e_entrada():
    observador = fakes.ObservadorFalso()
    gerador = fakes.GeradorFalso("{}")
    chamadas = Chamadas(fakes.RelogioFalso(), observador=observador)

    def gerar(*argumentos, **nomeados):
        # Durante a chamada, o painel já sabe o que está rodando.
        assert [e.tipo for e in observador.eventos] == [TipoEvento.INICIO]
        return fakes.GeradorFalso.gerar(gerador, *argumentos, **nomeados)

    gerador.gerar = gerar
    chamadas.gerar(PapelAgente.ORQUESTRADOR, _escolhido(gerador), "instr", "conteudo", 0.0)

    inicio, fim = observador.eventos
    assert inicio.tipo is TipoEvento.INICIO and inicio.papel is PapelAgente.ORQUESTRADOR
    assert (inicio.instrucoes, inicio.entrada, inicio.saida) == ("instr", "conteudo", "")
    assert inicio.etapa.modelo == "prov:modelo-x" and inicio.etapa.latencia_ms is None
    assert fim.tipo is TipoEvento.CHAMADA and fim.etapa.ordem == inicio.etapa.ordem


def test_observador_que_falha_nao_muda_a_chamada():
    chamadas = Chamadas(observador=fakes.ObservadorFalso(erro=RuntimeError("painel")))

    geracao = chamadas.gerar(PapelAgente.RESPOSTA, _escolhido(fakes.GeradorFalso("ok")), "i", "c", 0.0)

    assert geracao.texto == "ok" and chamadas.etapas[0].situacao is SituacaoEtapa.OK


# --- O rastro do `responder`, nos dois modos, e o `Perguntar` (tarefa 19) ---

ADMIN = Usuario("admin@ifc.edu.br", Papel.ADMIN)
USUARIO = Usuario("ana@ifc.edu.br", Papel.USUARIO)


def _responder(modo=ModoResposta.MULTIAGENTE, respostas=None, **perfil):
    embedder, indice, catalogo = fakes.EmbedderFalso(), fakes.IndiceFalso(), fakes.CatalogoFalso()
    escopo = [mundo_multiagente.indexar(indice, embedder)]
    caso = Responder(
        embedder, indice, GeradorDosPapeis(RESPOSTAS | (respostas or {})), catalogo, fakes.RelogioFalso(),
        fakes.PerfisFalso(replace(fakes.PARAMETROS, **perfil)), fakes.PseudonimizadorFalso(), modo=modo,
    )
    return caso, catalogo, escopo


def test_multiagente_avisa_plano_buscas_chamadas_veredito_e_fim_na_ordem():
    caso, _, escopo = _responder()
    observador = fakes.ObservadorFalso()

    caso(USUARIO, "Por que o login usa JWT?", escopo, observador=observador)

    eventos = observador.eventos
    assert eventos[0].tipo is TipoEvento.INICIO and eventos[0].papel is PapelAgente.ORQUESTRADOR
    [plano] = [e for e in eventos if e.titulo == "Plano"]
    assert '"codigo"' in plano.saida and '"porque"' in plano.saida
    buscas = {e.papel: e for e in eventos if e.tipo is TipoEvento.BUSCA and e.papel}
    assert {PapelAgente.CODIGO, PapelAgente.PORQUE} <= set(buscas)
    assert "src/login.py" in [t.chunk.caminho for t in buscas[PapelAgente.CODIGO].trechos]
    assert "login jwt token" in buscas[PapelAgente.CODIGO].detalhe
    chamadas = [e.papel for e in eventos if e.tipo is TipoEvento.CHAMADA]
    assert chamadas[0] is PapelAgente.ORQUESTRADOR and chamadas[-2:] == [PapelAgente.COMPOSITOR, PapelAgente.VERIFICADOR]
    [veredito] = [e for e in eventos if e.titulo == "Veredito"]
    assert veredito.detalhe == "aprovada"
    assert eventos[-1].tipo is TipoEvento.FIM and "multiagente" in eventos[-1].detalhe
    assert "5 chamadas" in eventos[-1].detalhe


def test_mesma_resposta_e_mesmo_registro_com_e_sem_observador():
    sem, catalogo_sem, escopo = _responder()
    com, catalogo_com, escopo_com = _responder()

    resposta_sem = sem(USUARIO, "Por que o login usa JWT?", escopo)
    resposta_com = com(USUARIO, "Por que o login usa JWT?", escopo_com, observador=fakes.ObservadorFalso())

    assert resposta_sem == resposta_com
    assert catalogo_sem.consultas == catalogo_com.consultas


def test_observador_que_falha_nao_derruba_a_resposta():
    caso, _, escopo = _responder()

    resposta = caso(USUARIO, "Por que o login usa JWT?", escopo, observador=fakes.ObservadorFalso(RuntimeError("x")))

    assert not resposta.abstencao and resposta.fontes


def test_modo_simples_avisa_busca_chamada_e_fim():
    caso, _, escopo = _responder(ModoResposta.SIMPLES)
    observador = fakes.ObservadorFalso()

    caso(USUARIO, "Por que o login usa JWT?", escopo, observador=observador)

    tipos = [e.tipo for e in observador.eventos]
    assert tipos[0] is TipoEvento.BUSCA and observador.eventos[0].trechos
    assert TipoEvento.CHAMADA in tipos and tipos[-1] is TipoEvento.FIM
    [chamada] = [e for e in observador.eventos if e.tipo is TipoEvento.CHAMADA]
    assert chamada.papel is PapelAgente.RESPOSTA and chamada.saida == RESPOSTAS["simples"]
    assert "simples" in observador.eventos[-1].detalhe


def test_plano_invalido_avisa_o_fallback_para_o_modo_simples():
    caso, _, escopo = _responder(respostas={"orquestrador": "não é json"})
    observador = fakes.ObservadorFalso()

    caso(USUARIO, "Por que o login usa JWT?", escopo, observador=observador)

    titulos = [e.titulo for e in observador.eventos]
    assert "Modo simples por falha" in titulos
    assert "simples-por-falha" in observador.eventos[-1].detalhe


def test_sem_evidencia_avisa_a_decisao():
    caso, _, escopo = _responder(limiar=0.0)
    observador = fakes.ObservadorFalso()

    caso(USUARIO, "O que é um serializer?", escopo, observador=observador)

    assert "Sem evidência" in [e.titulo for e in observador.eventos]
    assert "abstenção" in observador.eventos[-1].detalhe


def test_falha_da_resposta_tambem_fecha_o_rastro():
    caso, _, escopo = _responder(ModoResposta.SIMPLES, {"simples": RuntimeError("cota")})
    observador = fakes.ObservadorFalso()

    with pytest.raises(RuntimeError):
        caso(USUARIO, "Por que o login usa JWT?", escopo, observador=observador)

    assert observador.eventos[-1].tipo is TipoEvento.FIM and "RuntimeError" in observador.eventos[-1].detalhe


def test_perguntar_com_observador_so_para_admin(mundo):  # noqa: F811
    conversa = mundo["iniciar"](ANA, mundo["portal"].id, [mundo["portal"].repositorios[0]], "login")

    with pytest.raises(AcessoNegado):
        mundo["perguntar"](ANA, conversa.id, "Como funciona o login?", observador=fakes.ObservadorFalso())
    assert mundo["catalogo"].consultas == []  # recusado antes de responder (RF11)


def test_perguntar_do_admin_passa_o_observador(mundo):  # noqa: F811
    conversa = mundo["iniciar"](ADMIN, mundo["portal"].id, [mundo["portal"].repositorios[0]], "login")
    observador = fakes.ObservadorFalso()

    mundo["perguntar"](ADMIN, conversa.id, "Como funciona o login?", observador=observador)

    assert observador.eventos and observador.eventos[-1].tipo is TipoEvento.FIM
