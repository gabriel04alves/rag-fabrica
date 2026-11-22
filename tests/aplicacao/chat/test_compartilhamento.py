"""Conversa compartilhada por link: dono, permissão, fotografia e continuação (RF20, ADR-0034)."""

from dataclasses import replace
from datetime import UTC, datetime

import pytest

from rag_fabrica.aplicacao.chat.compartilhamento import (
    AbrirCompartilhada,
    CompartilhamentoDaConversa,
    CompartilharConversa,
    ContinuarCompartilhada,
    RevogarCompartilhamento,
)
from rag_fabrica.aplicacao.chat.conversas import AbrirConversa, IniciarConversa, Perguntar
from rag_fabrica.aplicacao.resposta.prompt import INSTRUCOES_REESCRITA
from rag_fabrica.aplicacao.resposta.responder import Responder
from rag_fabrica.dominio import (
    AcessoNegado,
    CompartilhamentoInvalido,
    CompartilhamentoRevogado,
    PapelMensagem,
    Papel,
    ProjetoNaoPermitido,
    Repositorio,
    RepositorioIndexado,
    Usuario,
    Visibilidade,
    hash_do_token,
)
from tests import fakes

ANA = Usuario("ana@ifc.edu.br", Papel.USUARIO)
BETO = Usuario("beto@ifc.edu.br", Papel.USUARIO)
BACK = Repositorio("fabrica-ifc", "back")
FRONT = Repositorio("fabrica-ifc", "front")
QUANDO = datetime(2026, 11, 22, tzinfo=UTC)


@pytest.fixture
def mundo():
    embedder, indice, catalogo = fakes.EmbedderFalso(), fakes.IndiceFalso(), fakes.CatalogoFalso()
    for repo, texto in [(BACK, "login autentica usuario"), (FRONT, "tela de login")]:
        colecao = f"repo-{repo.nome}__falso-64__x"
        chunk = replace(fakes.chunk("a.py", texto), repositorio=repo)
        indice.substituir(colecao, [chunk], embedder.embeddar_documentos([texto]))
        catalogo.registrar_repositorio(RepositorioIndexado(repo, "sha", colecao, {}, QUANDO))
    portal = catalogo.criar_projeto("Portal", QUANDO)
    catalogo.associar(portal.id, [BACK, FRONT])
    gerador = fakes.GeradorFalso("ok [1]")
    pseudo, relogio = fakes.PseudonimizadorFalso(), fakes.RelogioFalso()
    responder = Responder(embedder, indice, gerador, catalogo, relogio, fakes.PerfisFalso(), pseudo)
    conversas, links = fakes.ConversasFalsas(), fakes.CompartilhamentosFalsos()
    mundo = {
        "catalogo": catalogo,
        "gerador": gerador,
        "conversas": conversas,
        "links": links,
        "portal": catalogo.projetos[portal.id],
        "iniciar": IniciarConversa(conversas, catalogo, pseudo, relogio),
        "perguntar": Perguntar(conversas, catalogo, responder, pseudo, relogio),
        "abrir_conversa": AbrirConversa(conversas, catalogo, pseudo),
        "compartilhar": CompartilharConversa(conversas, links, catalogo, pseudo, relogio),
        "revogar": RevogarCompartilhamento(conversas, links, pseudo, relogio),
        "estado": CompartilhamentoDaConversa(conversas, links, pseudo),
        "abrir": AbrirCompartilhada(conversas, links, catalogo),
        "continuar": ContinuarCompartilhada(conversas, links, catalogo, pseudo, relogio),
    }
    conversa = mundo["iniciar"](ANA, mundo["portal"].id, [BACK, FRONT], "Como funciona o login?")
    mundo["perguntar"](ANA, conversa.id, "Como funciona o login?")
    mundo["conversa"] = conversa
    return mundo


def _restringir(mundo, *membros: Usuario) -> None:
    mundo["catalogo"].definir_acesso(mundo["portal"].id, Visibilidade.RESTRITO, [u.id for u in membros])


def test_so_o_dono_compartilha(mundo):
    with pytest.raises(AcessoNegado):
        mundo["compartilhar"](BETO, mundo["conversa"].id)
    assert mundo["links"].links == []


def test_token_e_aleatorio_e_o_banco_guarda_so_o_hash(mundo):
    token = mundo["compartilhar"](ANA, mundo["conversa"].id)
    assert len(token) >= 40
    assert str(mundo["conversa"].id) != token
    assert list(mundo["links"].hashes) == [hash_do_token(token)]
    outro = mundo["compartilhar"](ANA, mundo["conversa"].id)
    assert outro != token


def test_gerar_outro_link_revoga_o_anterior(mundo):
    antigo = mundo["compartilhar"](ANA, mundo["conversa"].id)
    novo = mundo["compartilhar"](ANA, mundo["conversa"].id)
    with pytest.raises(CompartilhamentoRevogado):
        mundo["abrir"](BETO, antigo)
    assert mundo["abrir"](BETO, novo).titulo == mundo["conversa"].titulo


def test_conversa_vazia_e_projeto_removido_nao_se_compartilham(mundo):
    dona = fakes.PseudonimizadorFalso().pseudonimo(ANA.id)
    vazia = mundo["conversas"].criar(dona, mundo["portal"].id, "Portal", (BACK,), "t", QUANDO)
    with pytest.raises(ValueError):
        mundo["compartilhar"](ANA, vazia.id)
    mundo["catalogo"].remover_projeto(mundo["portal"].id)
    with pytest.raises(ValueError, match="removido"):
        mundo["compartilhar"](ANA, mundo["conversa"].id)


def test_dono_sem_permissao_nao_compartilha(mundo):
    _restringir(mundo, BETO)
    with pytest.raises(ProjetoNaoPermitido):
        mundo["compartilhar"](ANA, mundo["conversa"].id)


def test_quem_recebe_ve_a_fotografia_sem_o_dono_nem_as_consultas(mundo):
    token = mundo["compartilhar"](ANA, mundo["conversa"].id)
    mundo["perguntar"](ANA, mundo["conversa"].id, "e no frontend?")
    vista = mundo["abrir"](BETO, token)
    assert [m.texto for m in vista.mensagens][0] == "Como funciona o login?"
    assert len(vista.mensagens) == 2  # a pergunta seguinte do dono não aparece
    assert vista.mensagens[1].resposta.fontes
    assert all(m.resposta is None or m.resposta.consulta_id is None for m in vista.mensagens)
    assert not hasattr(vista, "usuario")
    assert (vista.projeto, vista.repositorios) == ("Portal", (BACK, FRONT))


def test_token_invalido(mundo):
    with pytest.raises(CompartilhamentoInvalido):
        mundo["abrir"](BETO, "nao-existe")


def test_revogado_deixa_de_abrir(mundo):
    token = mundo["compartilhar"](ANA, mundo["conversa"].id)
    assert mundo["estado"](ANA, mundo["conversa"].id) is not None
    mundo["revogar"](ANA, mundo["conversa"].id)
    with pytest.raises(CompartilhamentoRevogado):
        mundo["abrir"](BETO, token)
    assert mundo["estado"](ANA, mundo["conversa"].id) is None


def test_so_o_dono_revoga_e_ve_o_estado(mundo):
    token = mundo["compartilhar"](ANA, mundo["conversa"].id)
    with pytest.raises(AcessoNegado):
        mundo["revogar"](BETO, mundo["conversa"].id)
    with pytest.raises(AcessoNegado):
        mundo["estado"](BETO, mundo["conversa"].id)
    assert mundo["abrir"](BETO, token)


def test_projeto_restrito_recusa_quem_nao_e_membro(mundo):
    token = mundo["compartilhar"](ANA, mundo["conversa"].id)
    _restringir(mundo, ANA)
    with pytest.raises(ProjetoNaoPermitido):
        mundo["abrir"](BETO, token)
    with pytest.raises(ProjetoNaoPermitido):
        mundo["continuar"](BETO, token)
    assert mundo["abrir"](ANA, token)


def test_projeto_removido_recusa_a_abertura(mundo):
    token = mundo["compartilhar"](ANA, mundo["conversa"].id)
    mundo["catalogo"].remover_projeto(mundo["portal"].id)
    with pytest.raises(ValueError, match="removido"):
        mundo["abrir"](BETO, token)


def test_continuar_cria_conversa_de_quem_recebe_e_usa_o_historico(mundo):
    token = mundo["compartilhar"](ANA, mundo["conversa"].id)
    consultas_antes = len(mundo["catalogo"].consultas)
    nova = mundo["continuar"](BETO, token)
    # Abrir e continuar não gravam em `consultas` (RNF04).
    assert len(mundo["catalogo"].consultas) == consultas_antes
    assert nova.id != mundo["conversa"].id
    assert nova.usuario == fakes.PseudonimizadorFalso().pseudonimo(BETO.id)
    assert (nova.projeto_id, nova.repositorios) == (mundo["portal"].id, (BACK, FRONT))
    _, mensagens = mundo["abrir_conversa"](BETO, nova.id)
    assert [m.papel for m in mensagens] == [PapelMensagem.USUARIO, PapelMensagem.ASSISTENTE]
    assert mensagens[1].resposta.consulta_id is None

    chamadas = len(mundo["gerador"].chamadas)
    mundo["perguntar"](BETO, nova.id, "e no frontend?")
    # Com histórico, a pergunta passa pela reescrita, como no aceite do RF06.
    assert [c[0] for c in mundo["gerador"].chamadas[chamadas:]].count(INSTRUCOES_REESCRITA) == 1
    consulta = mundo["catalogo"].consultas[-1]
    assert consulta.usuario == fakes.PseudonimizadorFalso().pseudonimo(BETO.id)
    assert consulta.conversa_id == nova.id
    # A conversa de quem compartilhou não muda.
    assert len(mundo["conversas"].mensagens(mundo["conversa"].id)) == 2


def test_continuar_leva_so_o_escopo_que_segue_no_projeto(mundo):
    token = mundo["compartilhar"](ANA, mundo["conversa"].id)
    mundo["catalogo"].associar(mundo["portal"].id, [BACK])
    assert mundo["continuar"](BETO, token).repositorios == (BACK,)


def test_continuar_sem_escopo_vigente_recusa(mundo):
    token = mundo["compartilhar"](ANA, mundo["conversa"].id)
    mundo["catalogo"].associar(mundo["portal"].id, [])
    with pytest.raises(ValueError, match="repositório"):
        mundo["continuar"](BETO, token)


def test_continuar_com_link_revogado_falha(mundo):
    token = mundo["compartilhar"](ANA, mundo["conversa"].id)
    mundo["revogar"](ANA, mundo["conversa"].id)
    with pytest.raises(CompartilhamentoRevogado):
        mundo["continuar"](BETO, token)
