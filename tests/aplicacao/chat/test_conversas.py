"""Casos de uso das conversas: escopo fixo e dono conferido (RF06, B3)."""

from datetime import UTC, datetime

import pytest

from rag_fabrica.aplicacao.chat.conversas import (
    AbrirConversa,
    IniciarConversa,
    ListarConversas,
    Perguntar,
)
from rag_fabrica.aplicacao.resposta.prompt import INSTRUCOES_REESCRITA
from rag_fabrica.aplicacao.resposta.responder import Responder
from rag_fabrica.dominio import (
    AcessoNegado,
    PapelMensagem,
    Papel,
    ProjetoNaoPermitido,
    Repositorio,
    RepositorioIndexado,
    Usuario,
    Visibilidade,
)
from tests import fakes

ANA = Usuario("ana@ifc.edu.br", Papel.USUARIO)
BETO = Usuario("beto@ifc.edu.br", Papel.USUARIO)
BACK = Repositorio("fabrica-ifc", "back")
FRONT = Repositorio("fabrica-ifc", "front")
OUTRO = Repositorio("fabrica-ifc", "outro")
QUANDO = datetime(2026, 10, 19, tzinfo=UTC)


@pytest.fixture
def mundo():
    embedder, indice, catalogo = fakes.EmbedderFalso(), fakes.IndiceFalso(), fakes.CatalogoFalso()
    for repo, texto in [(BACK, "login autentica usuario"), (FRONT, "tela de login"), (OUTRO, "login do outro")]:
        colecao = f"repo-{repo.nome}__falso-64__x"
        from dataclasses import replace

        chunk = replace(fakes.chunk("a.py", texto), repositorio=repo, autores=(f"dono-{repo.nome}",))
        indice.substituir(colecao, [chunk], embedder.embeddar_documentos([texto]))
        catalogo.registrar_repositorio(RepositorioIndexado(repo, "sha", colecao, {}, QUANDO))
    portal = catalogo.criar_projeto("Portal", QUANDO)
    catalogo.associar(portal.id, [BACK, FRONT])
    outro = catalogo.criar_projeto("Outro", QUANDO)
    catalogo.associar(outro.id, [OUTRO])
    gerador = fakes.GeradorFalso("ok [1]")
    responder = Responder(
        embedder, indice, gerador, catalogo, fakes.RelogioFalso(), fakes.PerfisFalso(), fakes.PseudonimizadorFalso()
    )
    conversas = fakes.ConversasFalsas()
    pseudo, relogio = fakes.PseudonimizadorFalso(), fakes.RelogioFalso()
    return {
        "catalogo": catalogo,
        "gerador": gerador,
        "conversas": conversas,
        "portal": catalogo.projetos[portal.id],
        "outro": catalogo.projetos[outro.id],
        "iniciar": IniciarConversa(conversas, catalogo, pseudo, relogio),
        "listar": ListarConversas(conversas, pseudo),
        "abrir": AbrirConversa(conversas, catalogo, pseudo),
        "perguntar": Perguntar(conversas, catalogo, responder, pseudo, relogio),
        "responder": responder,
    }


def test_iniciar_fixa_o_escopo_com_o_pseudonimo(mundo):
    conversa = mundo["iniciar"](ANA, mundo["portal"].id, [BACK], "  Onde fica o login?  ")
    assert conversa.repositorios == (BACK,)
    assert conversa.usuario == fakes.PseudonimizadorFalso().pseudonimo(ANA.id)
    assert conversa.titulo == "Onde fica o login?"
    assert conversa.projeto == "Portal"


def test_iniciar_recusa_repositorio_de_outro_projeto(mundo):
    with pytest.raises(ValueError, match="outro"):
        mundo["iniciar"](ANA, mundo["portal"].id, [BACK, OUTRO], "Onde?")


def test_iniciar_recusa_escopo_vazio_e_projeto_inexistente(mundo):
    with pytest.raises(ValueError):
        mundo["iniciar"](ANA, mundo["portal"].id, [], "Onde?")
    with pytest.raises(ValueError):
        mundo["iniciar"](ANA, 999, [BACK], "Onde?")


def test_perguntar_grava_as_duas_mensagens_e_usa_o_historico(mundo):
    conversa = mundo["iniciar"](ANA, mundo["portal"].id, [BACK, FRONT], "login")
    mundo["perguntar"](ANA, conversa.id, "Como funciona o login?")
    mundo["perguntar"](ANA, conversa.id, "e no frontend?")
    _, mensagens = mundo["abrir"](ANA, conversa.id)
    assert [m.papel for m in mensagens] == [PapelMensagem.USUARIO, PapelMensagem.ASSISTENTE] * 2
    assert mensagens[1].resposta is not None
    instrucoes = [c[0] for c in mundo["gerador"].chamadas]
    assert instrucoes.count(INSTRUCOES_REESCRITA) == 1
    consulta = mundo["catalogo"].consultas[-1]
    assert (consulta.conversa_id, consulta.projeto) == (conversa.id, "Portal")


def test_conversa_nunca_mistura_projetos(mundo):
    conversa = mundo["iniciar"](ANA, mundo["portal"].id, [BACK, FRONT], "login")
    mundo["perguntar"](ANA, conversa.id, "login")
    escopo = mundo["catalogo"].consultas[-1].repositorios
    assert escopo == [BACK.nome_completo, FRONT.nome_completo]
    assert "login do outro" not in mundo["gerador"].chamadas[-1][1]


def test_repositorio_tirado_do_projeto_sai_do_escopo(mundo):
    conversa = mundo["iniciar"](ANA, mundo["portal"].id, [BACK, FRONT], "login")
    mundo["catalogo"].associar(mundo["portal"].id, [BACK])
    mundo["perguntar"](ANA, conversa.id, "login")
    assert mundo["catalogo"].consultas[-1].repositorios == [BACK.nome_completo]


def test_projeto_removido_recusa_a_pergunta(mundo):
    conversa = mundo["iniciar"](ANA, mundo["portal"].id, [BACK], "login")
    mundo["catalogo"].remover_projeto(mundo["portal"].id)
    with pytest.raises(ValueError, match="projeto"):
        mundo["perguntar"](ANA, conversa.id, "login")


def test_outro_usuario_nao_abre_nem_pergunta(mundo):
    conversa = mundo["iniciar"](ANA, mundo["portal"].id, [BACK], "login")
    with pytest.raises(AcessoNegado):
        mundo["abrir"](BETO, conversa.id)
    with pytest.raises(AcessoNegado):
        mundo["perguntar"](BETO, conversa.id, "login")
    with pytest.raises(ValueError):
        mundo["abrir"](ANA, 999)


def test_listar_so_as_do_usuario(mundo):
    minha = mundo["iniciar"](ANA, mundo["portal"].id, [BACK], "a")
    mundo["iniciar"](BETO, mundo["portal"].id, [BACK], "b")
    assert [c.id for c in mundo["listar"](ANA)] == [minha.id]


def test_falha_na_resposta_nao_grava_mensagens(mundo):
    conversa = mundo["iniciar"](ANA, mundo["portal"].id, [BACK], "login")
    mundo["gerador"].erro = RuntimeError("cota")
    with pytest.raises(RuntimeError):
        mundo["perguntar"](ANA, conversa.id, "login")
    assert mundo["abrir"](ANA, conversa.id)[1] == []


# Segredos colados no chat não ficam gravados em texto puro (RF18, SPEC-014).
TOKEN = "ghp_" + "a1B2" * 9


def test_segredo_da_pergunta_sai_mascarado_de_titulo_mensagens_e_consulta(mundo):
    conversa = mundo["iniciar"](ANA, mundo["portal"].id, [BACK], f"Meu token {TOKEN} vazou?")
    assert TOKEN not in conversa.titulo
    mundo["gerador"].resposta = f"Não repita {TOKEN} [1]"
    mundo["perguntar"](ANA, conversa.id, f"login com {TOKEN}")
    mundo["perguntar"](ANA, conversa.id, "e depois?")  # com histórico: há reescrita
    _, mensagens = mundo["abrir"](ANA, conversa.id)
    assert all(TOKEN not in m.texto for m in mensagens)
    assert all(TOKEN not in m.resposta.texto for m in mensagens if m.resposta)
    for consulta in mundo["catalogo"].consultas:
        assert TOKEN not in consulta.pergunta
        assert TOKEN not in (consulta.pergunta_reescrita or "")
        assert TOKEN not in consulta.resposta.texto
    # O modelo segue recebendo a pergunta como veio (decisão da SPEC-007).
    assert any(TOKEN in c[1] for c in mundo["gerador"].chamadas)


def test_segredo_no_erro_sai_mascarado(mundo):
    conversa = mundo["iniciar"](ANA, mundo["portal"].id, [BACK], "login")
    mundo["gerador"].erro = RuntimeError(f"chave {TOKEN} recusada")
    with pytest.raises(RuntimeError):
        mundo["perguntar"](ANA, conversa.id, "login")
    assert TOKEN not in mundo["catalogo"].consultas[-1].erro


def test_mensagem_do_assistente_guarda_o_id_da_consulta(mundo):
    conversa = mundo["iniciar"](ANA, mundo["portal"].id, [BACK], "login")
    resposta = mundo["perguntar"](ANA, conversa.id, "Como funciona o login?")
    _, mensagens = mundo["abrir"](ANA, conversa.id)
    assert resposta.consulta_id == len(mundo["catalogo"].consultas)
    assert mensagens[1].resposta.consulta_id == resposta.consulta_id


def _restringir(mundo, projeto, *membros: Usuario) -> None:
    mundo["catalogo"].definir_acesso(projeto.id, Visibilidade.RESTRITO, [u.id for u in membros])


def test_iniciar_em_projeto_restrito_so_para_membros(mundo):
    _restringir(mundo, mundo["outro"], ANA)
    with pytest.raises(ProjetoNaoPermitido):
        mundo["iniciar"](BETO, mundo["outro"].id, [OUTRO], "login")
    assert mundo["iniciar"](ANA, mundo["outro"].id, [OUTRO], "login").projeto == "Outro"
    admin = Usuario("admin@ifc.edu.br", Papel.ADMIN)
    assert mundo["iniciar"](admin, mundo["outro"].id, [OUTRO], "login").projeto == "Outro"


def test_permissao_retirada_vale_na_proxima_interacao(mundo):
    """A conversa nasceu com permissão; sem ela, não abre nem pergunta (ADR-0016)."""
    conversa = mundo["iniciar"](ANA, mundo["outro"].id, [OUTRO], "login")
    mundo["perguntar"](ANA, conversa.id, "login")
    consultas = len(mundo["catalogo"].consultas)
    _restringir(mundo, mundo["outro"], BETO)
    with pytest.raises(ProjetoNaoPermitido):
        mundo["abrir"](ANA, conversa.id)
    with pytest.raises(ProjetoNaoPermitido):
        mundo["perguntar"](ANA, conversa.id, "login")
    # A recusa vem antes do `responder`: nada foi buscado nem registrado.
    assert len(mundo["catalogo"].consultas) == consultas


def test_quem_sabe_sobre_x_so_ve_os_projetos_permitidos(mundo):
    """RF13: a autoria do repositório restrito não aparece na conversa do projeto aberto."""
    _restringir(mundo, mundo["outro"], BETO)
    mundo["gerador"].resposta = "SEM_EVIDENCIA"
    conversa = mundo["iniciar"](ANA, mundo["portal"].id, [BACK, FRONT], "quem trabalhou no login?")
    resposta = mundo["perguntar"](ANA, conversa.id, "quem trabalhou no login?")
    contexto = " ".join(c[1] for c in mundo["gerador"].chamadas)
    assert "login do outro" not in contexto
    assert "dono-outro" not in resposta.autores_sugeridos
    assert "dono-back" in resposta.autores_sugeridos
    assert mundo["catalogo"].consultas[-1].repositorios == [BACK.nome_completo, FRONT.nome_completo]


def test_responder_nao_confere_a_permissao(mundo):
    """RF19: a CLI de avaliação chama o `responder` com os projetos do golden, sem usuário membro."""
    _restringir(mundo, mundo["outro"], BETO)
    escopo = [r for r in mundo["catalogo"].listar_repositorios() if r.repositorio == OUTRO]
    resposta = mundo["responder"](ANA, "login", escopo)
    assert not resposta.abstencao
    assert mundo["catalogo"].consultas[-1].repositorios == [OUTRO.nome_completo]
