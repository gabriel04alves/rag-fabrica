"""Exportar a conversa em JSON pelos três pontos da barra lateral (RF20)."""

import json
from datetime import UTC, datetime

from rag_fabrica.app.formatters import conversa_em_json, nome_do_arquivo
from rag_fabrica.dominio import (
    ClasseAtivo,
    Conversa,
    Fonte,
    Mensagem,
    PapelMensagem,
    Resposta,
    TipoFonte,
)
from tests import fakes
from tests.app.test_chat import _servicos, app  # noqa: F401 (fixture)

QUANDO = datetime(2026, 11, 22, 15, 0, tzinfo=UTC)
CONVERSA = Conversa(1, "pseudo-123", 7, "Portal", (fakes.REPO,), "Onde fica o login?", QUANDO)


def _fonte(**extra) -> Fonte:
    base = dict(
        repositorio=fakes.REPO, caminho="src/login.py", sha="abc1234", linha_inicial=1, linha_final=3,
        classe=ClasseAtivo.CODIGO, tipo_fonte=TipoFonte.CODIGO, autores=("ana",),
    )
    return Fonte(**base | extra)


def _mensagens() -> list[Mensagem]:
    documento = _fonte(
        repositorio=None, caminho="", classe=ClasseAtivo.DOCUMENTACAO, tipo_fonte=TipoFonte.DOCUMENTO,
        autores=(), documento_id=4, documento="Guia.pdf", parte=2,
    )
    resposta = Resposta("Fica em `login` [1].", [_fonte(), documento], consulta_id=99)
    return [
        Mensagem(PapelMensagem.USUARIO, "Onde fica o login?", QUANDO),
        Mensagem(PapelMensagem.ASSISTENTE, resposta.texto, QUANDO, resposta),
    ]


def test_json_tem_a_conversa_as_mensagens_e_as_fontes_clicaveis():
    dados = json.loads(conversa_em_json(CONVERSA, _mensagens(), "https://rag.exemplo.br/chat?x=1", QUANDO))
    assert dados["formato"] == "rag-fabrica/conversa" and dados["versao"] == 1
    assert dados["conversa"] == {
        "titulo": "Onde fica o login?",
        "projeto": "Portal",
        "repositorios": ["fabrica-ifc/portal"],
        "criada_em": "2026-11-22T15:00:00+00:00",
    }
    pergunta, resposta = dados["mensagens"]
    assert pergunta == {"papel": "usuario", "texto": "Onde fica o login?", "criada_em": "2026-11-22T15:00:00+00:00"}
    assert resposta["papel"] == "assistente" and resposta["abstencao"] is False
    codigo, documento = resposta["fontes"]
    assert codigo["link"].startswith("https://github.com/fabrica-ifc/portal/")
    assert codigo["classe"] == "Código" and codigo["autores"] == ["ana"]
    assert documento["link"] == "https://rag.exemplo.br/documento?id=4&parte=2"  # o documento abre no app


def test_json_nao_leva_o_pseudonimo_nem_a_consulta():
    texto = conversa_em_json(CONVERSA, _mensagens(), None, QUANDO)
    assert "pseudo-123" not in texto  # RNF04
    assert "consulta" not in texto and "99" not in texto


def test_nome_do_arquivo_sem_acento_nem_simbolo():
    assert nome_do_arquivo(CONVERSA) == "conversa-onde-fica-o-login.json"
    estranho = Conversa(5, "p", 7, "Portal", (fakes.REPO,), "???", QUANDO)
    assert nome_do_arquivo(estranho) == "conversa-5.json"


def test_tres_pontos_mostram_o_botao_de_exportar(app):
    at = app(_servicos("O login está em `login` [1].", compartilhamentos=fakes.CompartilhamentosFalsos()))
    at.chat_input[0].set_value("Onde fica o login?").run()
    assert not at.get("download_button")  # só com o diálogo aberto
    at.sidebar.button(key=f"menu-conversa-{at.session_state.conversa_id}").click().run()
    assert not at.exception
    [botao] = at.get("download_button")
    assert botao.proto.label == "Exportar .json"
