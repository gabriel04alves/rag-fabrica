"""`RodarAvaliacao` com gerador e índice falsos: quatro configurações, retomada e congelamento (SPEC-057)."""

import json
from dataclasses import replace
from datetime import UTC, datetime

import pytest

from rag_fabrica.aplicacao.avaliacao.congelamento import RodadaRecusada
from rag_fabrica.aplicacao.avaliacao.rodada import RodarAvaliacao
from rag_fabrica.aplicacao.resposta.responder import Responder
from rag_fabrica.dominio import (
    MapaModelos,
    OrigemConsulta,
    Repositorio,
    RepositorioIndexado,
    TipoFonte,
    TipoJob,
)
from rag_fabrica.dominio.avaliacao import Configuracao, RegistroRodada, Saida, SituacaoRodada, SituacaoSaida
from rag_fabrica.dominio.resposta.agentes import ESPECIALIDADES, ModoResposta, PapelAgente
from rag_fabrica.portas import ProvedorIndisponivel
from tests import fakes
from tests.aplicacao.resposta.multiagente import mundo
from tests.aplicacao.resposta.multiagente.test_fluxo import RESPOSTAS, GeradorDosPapeis

PAINEL, FABROKU = "fabrica-ifc/portal", "fabrica-ifc/api"
A3 = ESPECIALIDADES[PapelAgente.PORQUE]
MODELOS = {papel: [f"groq:{papel.value}"] for papel in PapelAgente}
RESPOSTAS_COM_BASE = RESPOSTAS | {"base": "O portal usa JWT, acho."}


class GeradorDaRodada(GeradorDosPapeis):
    """Os papéis do fluxo e a Base; `falhar` derruba as próximas n chamadas com sobrecarga."""

    def __init__(self):
        super().__init__(RESPOSTAS_COM_BASE)
        self.falhar = 0

    def gerar(self, instrucoes, conteudo, modelo, temperatura, formato_json=False):
        if self.falhar:
            self.falhar -= 1
            raise ProvedorIndisponivel(f"groq 429 {modelo}")
        if instrucoes.startswith("Você responde perguntas sobre os projetos da Fábrica"):
            self.papeis.append("base")
            self.chamadas.append((instrucoes, conteudo, modelo, temperatura))
            from rag_fabrica.dominio import Geracao

            return Geracao(self.respostas["base"], 10, 5)
        return super().gerar(instrucoes, conteudo, modelo, temperatura, formato_json)


def _golden():
    def linha(id_, projeto, repo, categoria):
        return json.dumps({
            "id": id_, "projeto": projeto, "repositorios": [repo], "categoria": categoria,
            "pergunta": "Por que o login usa JWT?", "resposta_referencia": "Pela issue #7.",
            "ativos_referencia": [{"tipo": "issue", "repositorio": repo, "numero": 7}],
        })

    return [linha("painel-a3-001", "Painel", PAINEL, "A3"), linha("fabroku-a1-001", "Fabroku", FABROKU, "A1")]


@pytest.fixture
def ambiente():
    embedder, indice, catalogo = fakes.EmbedderFalso(), fakes.IndiceFalso(), fakes.CatalogoFalso()
    api = Repositorio("fabrica-ifc", "api")
    for repositorio_indexado in (
        mundo.indexar(indice, embedder),
        mundo.indexar(indice, embedder, [replace(c, repositorio=api) for c in mundo.TODOS], mundo.OUTRA),
    ):
        catalogo.registrar_repositorio(repositorio_indexado)
    for nome, repo in (("Painel", PAINEL), ("Fabroku", FABROKU)):
        projeto = catalogo.criar_projeto(nome, datetime(2026, 11, 1, tzinfo=UTC))
        catalogo.associar(projeto.id, [Repositorio.de_nome_completo(repo)])
    gerador = GeradorDaRodada()
    perfis = fakes.PerfisFalso(replace(fakes.PARAMETROS, modelos=MapaModelos.de(MODELOS)))
    geradores = {i: gerador for cadeia in MODELOS.values() for i in cadeia}
    responder = Responder(
        embedder, indice, gerador, catalogo, fakes.RelogioFalso(), perfis, fakes.PseudonimizadorFalso(),
        modo=ModoResposta.MULTIAGENTE, provedores=fakes.ProvedoresFalsos(geradores), fallback=False,
    )
    armazem, fila = fakes.ArmazemAvaliacaoFalso(_golden()), fakes.FilaFalsa()
    caso = RodarAvaliacao(
        armazem, responder, catalogo, fakes.DocumentosFalsos(), perfis, fila, indice, embedder,
        fakes.AmbienteFalso(), fakes.RelogioFalso(),
    )
    return caso, armazem, catalogo, indice, gerador, fila


def _saidas(armazem, rodada="r1"):
    return {(s.pergunta, s.configuracao): s for s in (Saida.de_dict(d) for d in armazem.saidas(rodada))}


def test_roda_as_quatro_configuracoes_pelo_mesmo_responder(ambiente):
    caso, armazem, catalogo, indice, gerador, _ = ambiente
    antes = {k: list(v) for k, v in indice.colecoes.items()}

    resumo = caso("r1")

    assert resumo.respondidas == 8 and resumo.restantes == 0 and resumo.situacao is SituacaoRodada.CONCLUIDA
    saidas = _saidas(armazem)
    base = saidas[("painel-a3-001", Configuracao.BASE)]
    assert base.modo == "base" and base.trechos == () and base.contexto == () and base.fontes == ()
    agentico = saidas[("painel-a3-001", Configuracao.AGENTICO)]
    assert any(t.tipo_fonte in A3 for t in agentico.trechos) and agentico.fontes and agentico.plano
    assert {t.agente for t in agentico.trechos} == {"codigo", "porque"} and agentico.etapas
    sem_a3 = saidas[("painel-a3-001", Configuracao.SEM_A3)]
    assert not any(t.tipo_fonte in A3 for t in sem_a3.trechos + sem_a3.contexto)
    cruzado = saidas[("painel-a3-001", Configuracao.CRUZADO)]
    assert cruzado.escopo == (FABROKU,) and cruzado.projeto == "Fabroku"
    assert all(t.repositorio == FABROKU for t in cruzado.trechos)
    assert all(c.origem is OrigemConsulta.AVALIACAO for c in catalogo.consultas)
    assert catalogo.listar_consultas(None) == []  # fora do painel de uso
    assert all(c.perfil_versao == 1 for c in catalogo.consultas)
    assert indice.colecoes == antes and indice.aplicacoes == []  # só lê o índice


def test_uma_so_vez_cada_par_e_historico_vazio(ambiente):
    caso, armazem, catalogo, _, gerador, _ = ambiente
    caso("r1")
    chamadas = len(gerador.chamadas)
    resumo = caso("r1")
    assert resumo.respondidas == 0 and len(gerador.chamadas) == chamadas
    assert "reescrita" not in gerador.papeis


def test_sobrecarga_deixa_pendente_para_a_execucao_e_a_seguinte_refaz(ambiente):
    caso, armazem, _, _, gerador, _ = ambiente
    gerador.falhar = 1
    resumo = caso("r1")
    assert resumo.pendente == "painel-a3-001 · base" and resumo.respondidas == 0 and resumo.restantes == 8
    [pendente] = [Saida.de_dict(d) for d in armazem.saidas("r1")]
    assert pendente.situacao is SituacaoSaida.PENDENTE and "429" in pendente.erro
    resumo = caso("r1")
    assert resumo.restantes == 0 and resumo.situacao is SituacaoRodada.CONCLUIDA
    refeita = _saidas(armazem)[("painel-a3-001", Configuracao.BASE)]
    assert refeita.tentativa == 2 and refeita.situacao is SituacaoSaida.OK
    assert [e.modelo for e in refeita.etapas] == ["groq:compositor"]


def test_divergencia_no_fim_marca_a_rodada_invalida(ambiente):
    caso, armazem, catalogo, _, gerador, _ = ambiente
    gerador.falhar = 1
    caso("r1")
    indexado = catalogo.repositorios[PAINEL]
    catalogo.registrar_repositorio(replace(indexado, sha="outro"))
    resumo = caso("r1")
    assert resumo.situacao is SituacaoRodada.INVALIDA and "SHA" in resumo.divergencias[0]
    registro = RegistroRodada.de_dict(armazem.ler_registro("r1"))
    assert registro.situacao is SituacaoRodada.INVALIDA and registro.congelamento_fim is not None


def test_nao_comeca_com_job_ativo_nem_perfil_sem_compositor(ambiente):
    caso, _, _, _, _, fila = ambiente
    fila.enfileirar(TipoJob.INGESTAO, {"repositorio": PAINEL}, "admin", datetime(2026, 11, 1, tzinfo=UTC))
    with pytest.raises(RodadaRecusada, match="job"):
        caso("r1")


def test_registro_fixa_a_versao_do_perfil(ambiente):
    caso, armazem, _, _, _, _ = ambiente
    caso("r1")
    registro = RegistroRodada.de_dict(armazem.ler_registro("r1"))
    assert registro.perfil_versao == 1 and registro.modelos["compositor"] == ["groq:compositor"]
    assert registro.escopos["painel-a3-001"]["cruzado"] == [FABROKU]
    with pytest.raises(RodadaRecusada, match="versão 1"):
        caso("r1", versao_perfil=2)
    assert TipoFonte.ISSUE in A3
