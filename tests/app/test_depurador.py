"""O modo desenvolvedor no chat: sem interruptor, todo admin vê o rastro abaixo da resposta (SPEC-039)."""

from rag_fabrica.app.depurador import _estado, _metadados, _rotulo
from rag_fabrica.dominio import Papel
from rag_fabrica.dominio.resposta.agentes import Etapa, PapelAgente, SituacaoEtapa
from rag_fabrica.dominio.resposta.depuracao import EventoDepuracao, TipoEvento
from tests.app.test_chat import _servicos, app  # noqa: F401 (fixture)



def _depurador(at) -> list:
    return [s for s in at.status if "Depurador" in s.label]


def test_nao_ha_interruptor(app):  # noqa: F811
    assert not app(_servicos("x")).toggle


def test_usuario_nao_ve_depurador(app):  # noqa: F811
    at = app(_servicos("O login está em `login` [1].", papel=Papel.USUARIO))
    at.chat_input[0].set_value("Onde fica o login?").run()
    assert not at.exception
    assert not _depurador(at)


def test_ligado_o_depurador_fica_recolhido_abaixo_da_resposta(app):  # noqa: F811
    at = app(_servicos("O login está em `login` [1]."))
    at.chat_input[0].set_value("Onde fica o login?").run()

    assert not at.exception
    depurador = _depurador(at)
    assert len(depurador) == 1 and not depurador[0].proto.expanded
    assert "O login está em `login` [1]." in [m.value for m in at.markdown]  # a resposta não muda
    passos = [s.label for s in at.status]
    assert any("Busca" in p for p in passos)
    # A chamada única do modo simples, num passo só: o início e o fim viram o mesmo passo.
    assert len([p for p in passos if "resposta" in p]) == 1
    assert not any("em andamento" in p for p in passos)
    assert any("Fim" in p for p in passos)
    codigo = " ".join(c.value for c in at.code)
    assert "O login está em `login` [1]." in codigo  # a saída bruta do modelo


def _evento_com(situacao: SituacaoEtapa, erro: str | None = None) -> EventoDepuracao:
    etapa = Etapa(
        ordem=2, papel=PapelAgente.COMPOSITOR, esforco=None, modelo="gemini:flash",
        situacao=situacao, latencia_ms=1200, erro=erro,
    )
    return EventoDepuracao(tipo=TipoEvento.CHAMADA, titulo="Gerador", etapa=etapa)


def test_sobrecarga_nao_parece_falha_da_pergunta():
    evento = _evento_com(SituacaoEtapa.SOBRECARGA, "503 sobrecarregado")
    assert _estado(evento) == "complete"
    assert _estado(_evento_com(SituacaoEtapa.FALHA, "erro")) == "error"


def test_sobrecarga_diz_que_tentou_o_proximo_modelo_e_mostra_o_que_falhou():
    texto = _metadados(_evento_com(SituacaoEtapa.SOBRECARGA).etapa)
    assert "sobrecarga · tentou o próximo modelo da cadeia" in texto
    assert "`gemini:flash`" in texto


def test_o_rotulo_da_sobrecarga_aparece_no_passo():
    assert "sobrecarga" in _rotulo(_evento_com(SituacaoEtapa.SOBRECARGA))
    assert "sobrecarga" not in _rotulo(_evento_com(SituacaoEtapa.OK))
