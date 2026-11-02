"""Documentos do projeto no escopo do `responder` e do `Perguntar` (RF04, RF12, SPEC-016)."""

from dataclasses import replace
from datetime import UTC, datetime

import pytest

from rag_fabrica.aplicacao.chat.conversas import IniciarConversa, Perguntar
from rag_fabrica.aplicacao.gestao.documentos import EnviarDocumento
from rag_fabrica.aplicacao.ingestao.indexacao_documentos import IndexarDocumento
from rag_fabrica.aplicacao.resposta.responder import Responder, juntar_trechos
from rag_fabrica.dominio import (
    ORIGEM_DOCUMENTOS,
    ClasseAtivo,
    Papel,
    RepositorioIndexado,
    TipoFonte,
    Trecho,
    Usuario,
)
from tests import fakes

ADMIN = Usuario("admin@ifc.edu.br", Papel.ADMIN)
ANA = Usuario("ana@ifc.edu.br", Papel.USUARIO)
QUANDO = datetime(2026, 10, 21, tzinfo=UTC)


class Mundo:
    """Um repositório e dois projetos; cada projeto com um documento indexado."""

    def __init__(self, resposta: str = "Use o plano de deploy [1]."):
        self.embedder, self.indice, self.catalogo = fakes.EmbedderFalso(), fakes.IndiceFalso(), fakes.CatalogoFalso()
        self.documentos, self.armazem, self.fila = fakes.DocumentosFalsos(), fakes.ArmazemFalso(), fakes.FilaFalsa()
        self.relogio = fakes.RelogioFalso()
        colecao = "repo-portal__falso-64__x"
        chunk = fakes.chunk("a.py", "def conectar(): banco")
        self.indice.substituir(colecao, [chunk], self.embedder.embeddar_documentos([chunk.texto]))
        self.catalogo.registrar_repositorio(RepositorioIndexado(fakes.REPO, "sha", colecao, {}, QUANDO))
        self.portal = self.catalogo.criar_projeto("Portal", QUANDO)
        self.catalogo.associar(self.portal.id, [fakes.REPO])
        self.news = self.catalogo.criar_projeto("News", QUANDO)
        self.catalogo.associar(self.news.id, [fakes.REPO])
        self.plano = self._documento(self.portal.id, "Plano.pdf", "Plano de deploy no servidor da fábrica")
        self.ata = self._documento(self.news.id, "Ata.md", "Ata: deploy do news no servidor")
        self.gerador = fakes.GeradorFalso(resposta)
        self.responder = Responder(
            self.embedder, self.indice, self.gerador, self.catalogo, self.relogio,
            fakes.PerfisFalso(replace(fakes.PARAMETROS, limiar=2.0)), fakes.PseudonimizadorFalso(),
        )

    def _documento(self, projeto_id: int, nome: str, texto: str):
        conteudo = (b"%PDF-" if nome.endswith(".pdf") else b"") + texto.encode()
        envio = EnviarDocumento(self.documentos, self.armazem, self.fila, self.catalogo, self.relogio)(
            ADMIN, projeto_id, nome, conteudo, ClasseAtivo.REUNIOES
        )
        IndexarDocumento(
            self.documentos, self.armazem, fakes.ExtratorFalso(), self.embedder, self.indice, self.relogio
        )(envio.documento.id)
        return self.documentos.obter(envio.documento.id)

    def perguntar(self, projeto_id: int, pergunta: str):
        conversas, pseudo = fakes.ConversasFalsas(), fakes.PseudonimizadorFalso()
        conversa = IniciarConversa(conversas, self.catalogo, pseudo, self.relogio)(
            ANA, projeto_id, [fakes.REPO], pergunta
        )
        perguntar = Perguntar(conversas, self.catalogo, self.responder, pseudo, self.relogio, self.documentos)
        return perguntar(ANA, conversa.id, pergunta)


@pytest.fixture
def mundo() -> Mundo:
    return Mundo()


def test_cita_o_documento_do_projeto_com_nome_pagina_e_link(mundo):
    resposta = mundo.perguntar(mundo.portal.id, "Como é o deploy no servidor?")

    conteudo = mundo.gerador.chamadas[-1][1]
    assert "Plano de deploy" in conteudo
    assert f'origem="{ORIGEM_DOCUMENTOS} · Plano.pdf, p. 1"' in conteudo
    [fonte] = resposta.fontes
    assert fonte.tipo_fonte is TipoFonte.DOCUMENTO and fonte.repositorio is None
    assert fonte.rotulo() == "Plano.pdf, p. 1"
    assert fonte.permalink() == f"documento?id={mundo.plano.id}&parte=1"
    assert fonte.classe is ClasseAtivo.REUNIOES


def test_documento_de_outro_projeto_nao_entra(mundo):
    mundo.perguntar(mundo.portal.id, "deploy do news no servidor")
    consulta = mundo.catalogo.consultas[-1]
    documentos = {t.chunk.documento_id for t in consulta.trechos if t.chunk.documento_id}
    assert documentos == {mundo.plano.id}


def test_documento_desvinculado_sai_da_busca(mundo):
    mundo.documentos.desvincular(mundo.plano.id, mundo.portal.id)
    mundo.perguntar(mundo.portal.id, "Como é o deploy no servidor?")
    assert all(t.chunk.documento_id is None for t in mundo.catalogo.consultas[-1].trechos)


def test_documento_ainda_nao_indexado_fica_fora(mundo):
    novo = mundo.documentos.registrar("Novo.md", mundo.plano.formato, ClasseAtivo.DOCUMENTACAO, "h-novo", 1, QUANDO)
    mundo.documentos.vincular(novo.id, mundo.portal.id)
    mundo.perguntar(mundo.portal.id, "Como é o deploy no servidor?")  # não falha pelo documento sem collection


def test_sem_documentos_o_responder_segue_como_antes(mundo):
    resposta = mundo.responder(ANA, "def conectar banco", mundo.catalogo.listar_repositorios())
    assert all(f.repositorio == fakes.REPO for f in resposta.fontes)


def test_documento_de_outro_embedder_e_recusado(mundo):
    estranho = replace(mundo.plano, colecao="documentos__outro-768__x")
    with pytest.raises(ValueError, match="outro modelo de embedding"):
        mundo.responder(ANA, "deploy", mundo.catalogo.listar_repositorios(), documentos=[estranho])


def test_juntar_trata_os_documentos_como_uma_origem():
    # Dois documentos e um repositório: k=4 e duas origens, no máximo 2 por origem.
    trechos = [Trecho(fakes.chunk_documento(d, f"doc {d}", parte=p), 0.1 * (d + p)) for d in (1, 2) for p in (1, 2)]
    trechos += [Trecho(fakes.chunk(f"{n}.py", "codigo"), 0.5 + n) for n in range(3)]
    juntos = juntar_trechos(trechos, k=4, repositorios=2)
    assert [t.chunk.origem for t in juntos].count(ORIGEM_DOCUMENTOS) == 2
    assert len(juntos) == 4


def test_juntar_distingue_partes_e_documentos_com_as_mesmas_linhas():
    trechos = [
        Trecho(fakes.chunk_documento(1, "a", parte=1), 0.1),
        Trecho(fakes.chunk_documento(1, "a", parte=2), 0.2),
        Trecho(fakes.chunk_documento(2, "a", parte=1), 0.3),
    ]
    assert len(juntar_trechos(trechos, k=5, repositorios=1)) == 3
