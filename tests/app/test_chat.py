"""Teste de fumaça da página de chat com AppTest e composição falsa."""

from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

import pytest
import streamlit as st
from streamlit.proto.ChatInput_pb2 import ChatInput
from streamlit.testing.v1 import AppTest

from rag_fabrica import composicao
from rag_fabrica.aplicacao.ingerir import Ingerir
from rag_fabrica.dominio import Discussao, Papel, Repositorio, TipoFonte, Visibilidade
from tests import fakes
from tests.app.servicos import servicos_falsos

APP = str(Path(__file__).resolve().parents[2] / "src" / "rag_fabrica" / "app" / "main.py")


FRONT = Repositorio("fabrica-ifc", "portal-front")


def _servicos(
    resposta: str,
    ingerido: bool = True,
    projeto: bool = True,
    discussoes=(),
    gerador=None,
    papel: Papel = Papel.ADMIN,
    restritos: bool = False,
) -> composicao.ServicosApp:
    embedder, indice, catalogo = fakes.EmbedderFalso(), fakes.IndiceFalso(), fakes.CatalogoFalso()
    if ingerido:
        for repo, arquivos in ((fakes.REPO, {"src/login.py": "def login(): pass"}), (FRONT, {"tela.js": "tela()"})):
            Ingerir(
                fakes.ColetorFalso(arquivos, sha="abc123"),
                embedder, indice, catalogo, fakes.RelogioFalso(),
                historico=fakes.HistoricoFalso({}),
                rastreador=fakes.RastreadorFalso(list(discussoes) if repo == fakes.REPO else []),
            )(repo)
    if projeto:
        criado = catalogo.criar_projeto("Portal", fakes.RelogioFalso().agora())
        catalogo.associar(criado.id, [fakes.REPO, FRONT])
        vazio = catalogo.criar_projeto("Vazio", fakes.RelogioFalso().agora())
    if restritos:
        sigilo = catalogo.criar_projeto("Sigilo", fakes.RelogioFalso().agora())
        catalogo.associar(sigilo.id, [FRONT])
        catalogo.definir_acesso(vazio.id, Visibilidade.RESTRITO, [composicao.ID_LOCAL])
        catalogo.definir_acesso(sigilo.id, Visibilidade.RESTRITO, ["outra@ifc.edu.br"])
    return servicos_falsos(
        resposta=resposta, embedder=embedder, indice=indice, catalogo=catalogo, gerador=gerador, papel=papel
    )


@pytest.fixture
def app(monkeypatch):
    def iniciar(servicos):
        st.cache_resource.clear()
        monkeypatch.setattr(composicao, "carregar_configuracao", lambda: None)
        monkeypatch.setattr(composicao, "montar_app", lambda _: servicos)
        return AppTest.from_file(APP, default_timeout=10).run()

    return iniciar


def test_projeto_com_dois_repositorios_no_seletor_de_escopo(app):
    at = app(_servicos("x"))
    assert not at.exception
    # O escopo da conversa nova fica no corpo do chat; a barra lateral é da navegação (SPEC-030, R3).
    assert at.main.selectbox[0].label.endswith("Projeto")
    assert at.main.selectbox[0].options == ["Portal", "Vazio"]
    assert at.main.multiselect[0].value == ["fabrica-ifc/portal", "fabrica-ifc/portal-front"]
    assert not at.sidebar.selectbox and not at.sidebar.multiselect


def _fontes(at):
    """As fontes ficam num expander recolhido, com os links clicáveis (RF12, SPEC-030)."""
    expander = next(e for e in at.expander if e.label.startswith("Fontes"))
    assert not expander.proto.expanded
    return "\n".join(m.value for m in expander.markdown)


def test_pergunta_volta_com_resposta_e_fonte_clicavel(app):
    at = app(_servicos("O login está em `login` [1]."))
    at.chat_input[0].set_value("Onde fica o login?").run()
    assert not at.exception
    assert "O login está em `login` [1]." in [m.value for m in at.markdown]
    # As fontes ficam numa legenda: à vista, clicáveis e mais leves que a resposta (SPEC-030).
    assert "https://github.com/fabrica-ifc/portal/blob/abc123/src/login.py#L1-L1" in _fontes(at)


def test_fonte_de_issue_mostra_o_rotulo_e_o_link_da_issue(app):
    issue = Discussao(TipoFonte.ISSUE, 12, "Login trava", "O login trava.", "closed",
                      datetime(2026, 3, 1, tzinfo=UTC), [])
    at = app(_servicos("Travava [1][2][3].", discussoes=[issue]))
    at.chat_input[0].set_value("Por que o login trava?").run()
    assert not at.exception
    fontes = _fontes(at)
    # O repositório sem a organização, a data do A3 e a classe de cada fonte (RF12).
    assert "[portal · issue #12, 2026-03-01](https://github.com/fabrica-ifc/portal/issues/12) · Raciocínio" in fontes
    assert "[portal · src/login.py, L1–L1](" in fontes and "· Código" in fontes


def test_projeto_sem_repositorio_ingerido_orienta_a_ingestao(app):
    at = app(_servicos("x"))
    at.selectbox[0].select("Vazio").run()
    assert not at.exception
    assert at.info[0].proto.title == "Projeto sem índice"
    assert "Configurações › Repositórios" in at.info[0].value
    assert at.page_link[0].proto.label == "Ir para Configurações › Repositórios"
    assert len(at.chat_input) == 0


def test_sem_projeto_orienta_criar(app):
    at = app(_servicos("x", projeto=False))
    assert not at.exception
    assert at.info[0].proto.title == "Sem projetos"
    assert at.page_link[0].proto.label == "Ir para Configurações › Projetos"
    assert len(at.chat_input) == 0


def test_sem_projeto_o_usuario_comum_pede_acesso_sem_link_de_admin(app):
    at = app(_servicos("x", projeto=False, papel=Papel.USUARIO))
    assert not at.exception
    assert "Peça acesso a um admin" in at.info[0].value
    assert len(at.page_link) == 0


def test_configuracao_invalida_mostra_erro(app, monkeypatch):
    def falha(_):
        raise composicao.ConfiguracaoInvalida("Defina GEMINI_MODELO_GERADOR")

    st.cache_resource.clear()
    monkeypatch.setattr(composicao, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(composicao, "montar_app", falha)
    at = AppTest.from_file(APP, default_timeout=10).run()
    assert "GEMINI_MODELO_GERADOR" in at.error[0].value


def test_seletor_do_chat_acompanha_a_gestao_dos_projetos(app):
    servicos = _servicos("x")
    portal, vazio = servicos.listar_projetos(composicao.usuario_local())
    at = app(servicos)
    at.switch_page("app_pages/projetos.py").run()
    at.selectbox(key="projeto").set_value(portal.id).run()
    at.multiselect(key=f"repos-{portal.id}").set_value(["fabrica-ifc/portal-front"]).run()
    at.selectbox(key="projeto").set_value(vazio.id).run()
    at.checkbox(key=f"confirmar-{vazio.id}").check().run()
    at.button(key=f"remover-{vazio.id}").click().run()
    at.switch_page("app_pages/chat.py").run()
    assert not at.exception
    assert at.selectbox[0].options == ["Portal"]
    assert at.multiselect[0].options == ["fabrica-ifc/portal-front"]


def test_falha_da_geracao_mostra_erro_e_fica_registrada(app):
    """SPEC-006: a falha vira linha em `consultas`, e o chat não mostra traceback."""
    gerador = fakes.GeradorFalso("")
    gerador.erro = RuntimeError("429 RESOURCE_EXHAUSTED")
    servicos = _servicos("", gerador=gerador)
    at = app(servicos)
    at.chat_input[0].set_value("Onde fica o login?").run()
    assert not at.exception
    # A tela não mostra o tipo nem o texto da exceção (RF18, SPEC-030).
    assert at.error[0].value.startswith("Não consegui responder agora.")
    assert "RuntimeError" not in at.error[0].value and "429" not in at.error[0].value
    [consulta] = servicos.responder._catalogo.consultas
    assert consulta.erro.startswith("RuntimeError") and consulta.resposta is None


def test_indice_de_outro_embedder_mostra_a_orientacao(app):
    servicos = _servicos("x")
    catalogo = servicos.responder._catalogo
    for nome, indexado in list(catalogo.repositorios.items()):
        catalogo.repositorios[nome] = replace(indexado, colecao="repo__outro-768__janela")
    at = app(servicos)
    at.chat_input[0].set_value("Onde fica o login?").run()
    assert not at.exception
    assert "rag-worker reindexar" in at.error[0].value


def test_conversa_fica_na_barra_lateral_e_reabre_com_o_historico(app):
    at = app(_servicos("O login está em `login` [1]."))
    at.chat_input[0].set_value("Onde fica o login?").run()
    assert not at.exception
    [botao] = [b for b in at.sidebar.button if b.key and b.key.startswith("conversa-")]
    assert _conversas(at) == ["Onde fica o login?"]
    at.sidebar.button[0].click().run()  # Nova conversa
    assert at.main.selectbox[0].label.endswith("Projeto")
    at.button(key=botao.key).click().run()
    assert not at.exception
    assert at.title[0].value == "Onde fica o login?"
    assert "O login está em `login` [1]." in [m.value for m in at.markdown]
    assert any("Portal · fabrica-ifc/portal" in c.value for c in at.main.caption)


def test_acompanhamento_reescreve_com_o_historico_e_o_escopo_fica_fixo(app):
    from rag_fabrica.aplicacao.prompt import INSTRUCOES_REESCRITA

    gerador = fakes.GeradorFalso("ok [1]")
    servicos = _servicos("", gerador=gerador)
    at = app(servicos)
    at.multiselect[0].set_value(["fabrica-ifc/portal"]).run()
    at.chat_input[0].set_value("Onde fica o login?").run()
    at.chat_input[0].set_value("e no frontend?").run()
    assert not at.exception
    assert len(at.multiselect) == 0  # sem seletor na conversa aberta
    assert [c[0] for c in gerador.chamadas].count(INSTRUCOES_REESCRITA) == 1
    consultas = servicos.responder._catalogo.consultas
    assert all(c.repositorios == ["fabrica-ifc/portal"] for c in consultas)
    assert consultas[-1].pergunta_reescrita is not None


def test_abstencao_aparece_como_aviso_sem_fontes(app):
    servicos = _servicos("nunca")
    perfis = servicos.responder._perfis
    perfis.criar_versao(replace(perfis.ativo().parametros, limiar=0.0), fakes.RelogioFalso().agora())
    at = app(servicos)
    at.chat_input[0].set_value("Qual o cronograma do projeto Zeppelin?").run()
    assert not at.exception
    assert any("evidência suficiente" in i.value for i in at.info)
    assert not any("https://github.com" in m.value for m in [*at.markdown, *at.caption])


def test_fonte_mostra_os_autores(app):
    servicos = _servicos("O login está em `login` [1].")
    indice = servicos.responder._indice
    for colecao, pares in indice.colecoes.items():
        indice.colecoes[colecao] = [(replace(c, autores=("@ana", "@beto")), v) for c, v in pares]
    at = app(servicos)
    at.chat_input[0].set_value("Onde fica o login?").run()
    assert not at.exception
    assert "por @ana, @beto" in _fontes(at)


def test_abstencao_mostra_a_sugestao_de_autores(app):
    servicos = _servicos("nunca")
    indice = servicos.responder._indice
    for colecao, pares in indice.colecoes.items():
        indice.colecoes[colecao] = [(replace(c, autores=("@ana",)), v) for c, v in pares]
    perfis = servicos.responder._perfis
    perfis.criar_versao(replace(perfis.ativo().parametros, limiar=0.0), fakes.RelogioFalso().agora())
    at = app(servicos)
    at.chat_input[0].set_value("Qual o cronograma do projeto Zeppelin?").run()
    assert not at.exception
    assert any("Quem trabalhou na área: @ana." in i.value for i in at.info)


def _feedbacks(servicos):
    return servicos.avaliar_resposta._feedbacks


def _comentar(at, texto: str):
    # O formulário manda o texto junto com o envio, num run só, como o navegador.
    at.text_area[0].set_value(texto)
    [enviar] = [b for b in at.button if b.label == "Enviar"]
    enviar.click().run()


def test_resposta_tem_feedback_e_o_voto_fica_ligado_a_consulta(app):
    servicos = _servicos("O login está em `login` [1].")
    at = app(servicos)
    at.chat_input[0].set_value("Onde fica o login?").run()
    assert not at.exception
    [feedback] = at.feedback
    assert feedback.value is None
    assert not at.get("popover")  # o comentário só aparece depois do voto
    feedback.set_value(1).run()
    assert not at.exception
    votos = _feedbacks(servicos).por_consulta
    assert list(votos) == [len(servicos.responder._catalogo.consultas)]
    assert votos[1].voto == 1 and votos[1].comentario == ""


def test_votar_de_novo_troca_e_desmarcar_retira(app):
    servicos = _servicos("O login está em `login` [1].")
    at = app(servicos)
    at.chat_input[0].set_value("Onde fica o login?").run()
    at.feedback[0].set_value(1).run()
    at.feedback[0].set_value(0).run()
    assert not at.exception
    assert [f.voto for f in _feedbacks(servicos).por_consulta.values()] == [0]
    at.feedback[0].set_value(None).run()
    assert not at.exception
    assert _feedbacks(servicos).por_consulta == {}


def test_comentario_fica_gravado_com_o_voto(app):
    servicos = _servicos("O login está em `login` [1].")
    at = app(servicos)
    at.chat_input[0].set_value("Onde fica o login?").run()
    at.feedback[0].set_value(0).run()
    _comentar(at, "faltou o frontend")
    assert not at.exception
    [feedback] = _feedbacks(servicos).por_consulta.values()
    assert (feedback.voto, feedback.comentario) == (0, "faltou o frontend")
    at.feedback[0].set_value(1).run()  # votar de novo não apaga o comentário
    [feedback] = _feedbacks(servicos).por_consulta.values()
    assert (feedback.voto, feedback.comentario) == (1, "faltou o frontend")


def test_abstencao_tambem_recebe_feedback(app):
    servicos = _servicos("nunca")
    perfis = servicos.responder._perfis
    perfis.criar_versao(replace(perfis.ativo().parametros, limiar=0.0), fakes.RelogioFalso().agora())
    at = app(servicos)
    at.chat_input[0].set_value("Qual o cronograma do projeto Zeppelin?").run()
    assert not at.exception
    assert len(at.feedback) == 1


def test_conversa_reaberta_mostra_o_voto_e_o_comentario(app):
    servicos = _servicos("O login está em `login` [1].")
    at = app(servicos)
    at.chat_input[0].set_value("Onde fica o login?").run()
    at.chat_input[0].set_value("E o banco?").run()
    at.feedback[1].set_value(0).run()
    _comentar(at, "errou o arquivo")
    [botao] = [b for b in at.sidebar.button if b.key and b.key.startswith("conversa-")]
    at.sidebar.button[0].click().run()  # Nova conversa
    at.button(key=botao.key).click().run()
    assert not at.exception
    assert [f.value for f in at.feedback] == [None, 0]
    assert [t.value for t in at.text_area] == ["errou o arquivo"]


def test_mensagem_antiga_sem_consulta_fica_sem_feedback(app):
    from rag_fabrica.dominio import Mensagem, PapelMensagem, Resposta

    servicos = _servicos("ok [1].")
    at = app(servicos)
    at.chat_input[0].set_value("Onde fica o login?").run()
    conversas = servicos.abrir_conversa._conversas
    [conversa_id] = conversas.conversas
    conversas.por_conversa[conversa_id] = [
        Mensagem(PapelMensagem.USUARIO, "antiga", datetime(2026, 10, 1, tzinfo=UTC)),
        Mensagem(PapelMensagem.ASSISTENTE, "resposta antiga", datetime(2026, 10, 1, tzinfo=UTC), Resposta("resposta antiga", [])),
    ]
    at.run()
    assert not at.exception
    assert len(at.feedback) == 0


DIAGRAMA = 'flowchart LR\n  A["Login"] --> B["Token"]\n'


def test_conhecimento_geral_aparece_como_selo_e_nao_como_link(app):
    """ADR-0026: `[geral]` é conhecimento do modelo, não fonte da Fábrica (SPEC-039)."""
    at = app(_servicos("O login está em `login` [1]. Um JWT é um token assinado [geral]."))
    at.chat_input[0].set_value("O que é JWT e onde o login está?").run()
    assert not at.exception
    [texto] = [m.value for m in at.markdown if "JWT é um token" in m.value]
    assert ":gray-badge[:material/school: conhecimento geral]" in texto and "[geral]" not in texto
    assert "conhecimento geral" not in _fontes(at)


def test_abstencao_que_ensina_mostra_o_selo():
    from rag_fabrica.app.interface import SELO_GERAL, com_selos

    assert com_selos("Não encontrei isso nos repositórios do escopo.\n\nUm serializer [geral].").endswith(
        f"Um serializer {SELO_GERAL}."
    )


def test_diagrama_valido_aparece_desenhado_sem_codigo(app):
    at = app(_servicos(f"O fluxo do login [1].\n\n```mermaid\n{DIAGRAMA}```\n\nDepois, o token."))
    at.chat_input[0].set_value("Qual o fluxo do login?").run()
    assert not at.exception
    textos = [m.value for m in at.markdown]
    # O `st.mermaid_chart` vira um markdown com o bloco e o nome acessível.
    [grafico] = [t for t in textos if t.startswith("````mermaid")]
    assert "%% stAlt: " in grafico and 'A["Login"] --> B["Token"]' in grafico
    assert "O fluxo do login [1]." in [t.strip() for t in textos]
    assert "Depois, o token." in [t.strip() for t in textos]
    assert not at.code
    assert "src/login.py" in _fontes(at)


def test_diagrama_com_erro_aparece_como_codigo_sem_quebrar_a_resposta(app):
    invalido = "flowchart LR\n  A[Login --> B\n"
    at = app(_servicos(f"O fluxo do login [1].\n\n```mermaid\n{invalido}```"))
    at.chat_input[0].set_value("Qual o fluxo do login?").run()
    assert not at.exception
    assert [c.value for c in at.code] == [invalido.rstrip()]
    assert at.code[0].language == "text"
    assert any("erro" in c.value for c in at.caption)
    textos = [m.value for m in at.markdown]
    assert not any(t.startswith("````mermaid") for t in textos)
    assert "O fluxo do login [1]." in [t.strip() for t in textos]
    assert "src/login.py" in _fontes(at)



def test_seletor_lista_so_os_projetos_permitidos(app):
    """Portal aberto; Vazio restrito ao usuário local; Sigilo restrito a outra pessoa."""
    at = app(_servicos("x", papel=Papel.USUARIO, restritos=True))
    assert not at.exception
    assert at.selectbox[0].options == ["Portal", "Vazio"]


def test_admin_ve_todos_os_projetos_no_seletor(app):
    at = app(_servicos("x", restritos=True))
    assert at.selectbox[0].options == ["Portal", "Sigilo", "Vazio"]


def test_conversa_nova_tem_titulo_e_orienta_a_pergunta(app):
    at = app(_servicos("x"))
    assert not at.exception
    assert at.title[0].value == "Nova conversa"
    assert any("A resposta cita as fontes" in c.value for c in at.caption)
    assert at.multiselect[0].placeholder == "Escolha uma ou mais opções"
    at.multiselect[0].set_value([]).run()
    assert any("Escolha ao menos um repositório" in c.value for c in at.caption)
    assert at.chat_input[0].proto.disabled


def test_avatares_seguem_o_tema(app):
    """Ícones no lugar do vermelho e do laranja padrão, que destoam do tema azul (SPEC-030)."""
    at = app(_servicos("O login está em `login` [1]."))
    at.chat_input[0].set_value("Onde fica o login?").run()
    assert [m.avatar for m in at.chat_message] == [":material/person:", ":material/smart_toy:"]


def test_caixa_de_pergunta_fica_desligada_durante_a_resposta(app):
    at = app(_servicos("x"))
    assert at.chat_input[0].proto.submit_mode == ChatInput.SubmitMode.SUBMIT_MODE_DISABLE
    at.chat_input[0].set_value("Onde fica o login?").run()
    assert at.chat_input[0].proto.submit_mode == ChatInput.SubmitMode.SUBMIT_MODE_DISABLE


def _conversas(at) -> list[str]:
    """Os títulos na barra lateral, em texto menor (`:small[...]`, SPEC-030)."""
    rotulos = [b.label for b in at.sidebar.button if b.key and b.key.startswith("conversa-")]
    assert all(r.startswith(":small[") and r.endswith("]") for r in rotulos)
    return [r[len(":small["):-1] for r in rotulos]


def test_conversas_vem_da_mais_recente_e_a_busca_filtra(app):
    at = app(_servicos("O login está em `login` [1]."))
    at.chat_input[0].set_value("Onde fica o login?").run()
    at.sidebar.button[0].click().run()  # Nova conversa
    at.chat_input[0].set_value("Quem fez a tela?").run()
    assert not at.exception
    # Lista plana, da mais recente, com o cabeçalho da data, sem agrupar por projeto (R1, R2).
    assert _conversas(at) == ["Quem fez a tela?", "Onde fica o login?"]
    legendas = [c.value for c in at.sidebar.caption]
    assert {"Hoje", "Ontem", "Últimos 7 dias", "Mais antigas"} & set(legendas)
    # O título inteiro fica na dica, já que o rótulo termina em reticências (truncation-strategy).
    dica = next(b for b in at.sidebar.button if b.key and b.key.startswith("conversa-")).help
    assert dica.startswith("Quem fez a tela?") and "Portal" in dica
    busca = at.sidebar.text_input(key="busca-conversas")
    assert busca.proto.type == busca.proto.SEARCH
    busca.set_value("LOGIN").run()
    assert _conversas(at) == ["Onde fica o login?"]
    busca.set_value("portál").run()  # o projeto também, sem acento nem caixa
    assert len(_conversas(at)) == 2
    busca.set_value("zeppelin").run()
    assert _conversas(at) == []
    assert any("Nenhuma conversa" in c.value for c in at.sidebar.caption)


def test_faixa_de_data_das_conversas():
    from rag_fabrica.app.tabelas import faixa_de_data

    agora = datetime(2026, 10, 22, 10, 0, tzinfo=UTC)
    assert faixa_de_data(datetime(2026, 10, 22, 9, 0, tzinfo=UTC), agora) == "Hoje"
    assert faixa_de_data(datetime(2026, 10, 21, 23, 0, tzinfo=UTC), agora) == "Ontem"
    assert faixa_de_data(datetime(2026, 10, 17, 9, 0, tzinfo=UTC), agora) == "Últimos 7 dias"
    assert faixa_de_data(datetime(2026, 9, 1, 9, 0, tzinfo=UTC), agora) == "Mais antigas"


def test_conversa_aberta_mostra_o_escopo_fixo_abaixo_do_titulo(app):
    at = app(_servicos("O login está em `login` [1]."))
    at.chat_input[0].set_value("Onde fica o login?").run()
    assert not at.exception
    assert not at.selectbox and not at.multiselect
    assert any("fabrica-ifc/portal" in c.value for c in at.main.caption)


def test_entrada_fica_junto_da_conversa_nos_dois_modos(app):
    at = app(_servicos('O login está em `login` [1].'))
    for ligado in (False, True, False):
        at.toggle(key='modo-desenvolvedor').set_value(ligado).run()
        colunas = at.get('column')
        assert colunas and len(colunas[0].chat_input) == 1
        assert colunas[0].title[0].value == 'Nova conversa'
        assert at.chat_input[0].key == 'pergunta'
    at.chat_input[0].set_value('Onde fica o login?').run()
    assert not at.exception
    assert len(at.get('column')[0].chat_message) == 2
    assert len(at.get('column')[0].chat_input) == 1
