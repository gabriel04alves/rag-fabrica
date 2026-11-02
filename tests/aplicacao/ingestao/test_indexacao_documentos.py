"""O worker extrai, mascara, embedda e indexa o documento enviado (RF04, RF18)."""

import pytest

from rag_fabrica.aplicacao.gestao.documentos import EnviarDocumento
from rag_fabrica.aplicacao.ingestao.execucao import ExecutarProximoJob
from rag_fabrica.aplicacao.ingestao.indexacao_documentos import (
    IndexarDocumento,
    RemoverDocumento,
    nome_colecao_documentos,
)
from rag_fabrica.aplicacao.segredos import MASCARA
from rag_fabrica.dominio import (
    ClasseAtivo,
    DocumentoSemTexto,
    FormatoDocumento,
    Papel,
    StatusJob,
    TipoFonte,
    Usuario,
)
from tests import fakes

ADMIN = Usuario("admin@ifc.edu.br", Papel.ADMIN)
TOKEN = "ghp_" + "a1B2" * 9


class Ambiente:
    def __init__(self):
        self.documentos = fakes.DocumentosFalsos()
        self.armazem = fakes.ArmazemFalso()
        self.fila = fakes.FilaFalsa()
        self.catalogo = fakes.CatalogoFalso()
        self.relogio = fakes.RelogioFalso()
        self.embedder = fakes.EmbedderFalso()
        self.indice = fakes.IndiceFalso()
        self.portal = self.catalogo.criar_projeto("Portal", self.relogio.agora())
        self.indexar = IndexarDocumento(
            self.documentos, self.armazem, fakes.ExtratorFalso(), self.embedder, self.indice, self.relogio
        )

    def enviar(self, nome: str, texto: str, classe=ClasseAtivo.DOCUMENTACAO):
        conteudo = (b"%PDF-" if nome.endswith(".pdf") else b"") + texto.encode()
        return EnviarDocumento(self.documentos, self.armazem, self.fila, self.catalogo, self.relogio)(
            ADMIN, self.portal.id, nome, conteudo, classe
        )

    def chunks(self):
        return [c for c, _ in self.indice.colecoes[nome_colecao_documentos(self.embedder.nome)]]


@pytest.fixture
def amb() -> Ambiente:
    return Ambiente()


def test_indexa_por_pagina_com_nome_e_rotulo(amb):
    envio = amb.enviar("Manual.pdf", "Arquitetura do portal\fDeploy no servidor", ClasseAtivo.REUNIOES)

    resultado = amb.indexar(envio.documento.id)

    chunks = amb.chunks()
    assert [(c.parte, c.rotulo_parte) for c in chunks] == [(1, "p. 1"), (2, "p. 2")]
    assert all(c.repositorio is None and c.tipo_fonte is TipoFonte.DOCUMENTO for c in chunks)
    assert all(c.classe is ClasseAtivo.REUNIOES and c.documento_id == envio.documento.id for c in chunks)
    # O nome e a página vão em todo chunk, para a busca e para o modelo.
    assert chunks[1].texto.startswith("Manual.pdf · p. 2\n")
    indexado = amb.documentos.obter(envio.documento.id)
    assert (indexado.colecao, indexado.partes, indexado.chunks) == (
        nome_colecao_documentos(amb.embedder.nome),
        2,
        2,
    )
    assert resultado["chunks"] == 2 and resultado["partes"] == 2
    assert resultado["indice"] == {"hnsw": {"space": "cosine"}}
    assert resultado["embedder"] == {"nome": "falso-64", "revisao": "falso", "dimensao": 64}


def test_mascara_antes_do_embedding_e_das_partes_gravadas(amb):
    envio = amb.enviar("Ata.md", f"Token do deploy: {TOKEN}")

    resultado = amb.indexar(envio.documento.id)

    assert resultado["segredos_mascarados"] == 1
    assert all(TOKEN not in c.texto and MASCARA in c.texto for c in amb.chunks())
    [parte] = amb.armazem.ler_partes(envio.documento.hash)
    assert TOKEN not in parte.texto and MASCARA in parte.texto


def test_reindexar_troca_so_os_chunks_do_documento(amb):
    um = amb.enviar("a.md", "primeiro")
    dois = amb.enviar("b.md", "segundo")
    amb.indexar(um.documento.id)
    amb.indexar(dois.documento.id)
    amb.indexar(um.documento.id)
    assert sorted(c.documento_id for c in amb.chunks()) == [um.documento.id, dois.documento.id]


def test_pdf_sem_texto_e_recusado(amb):
    envio = amb.enviar("Escaneado.pdf", "  \f ")
    with pytest.raises(DocumentoSemTexto, match="PDF sem camada de texto"):
        amb.indexar(envio.documento.id)
    assert not amb.documentos.obter(envio.documento.id).indexado


def test_partes_vazias_ficam_fora_dos_chunks_e_entram_na_contagem(amb):
    envio = amb.enviar("Manual.pdf", "texto\f\fmais")
    resultado = amb.indexar(envio.documento.id)
    assert resultado["partes_sem_texto"] == 1
    assert [c.parte for c in amb.chunks()] == [1, 3]


def test_documento_inexistente(amb):
    with pytest.raises(ValueError, match="não existe"):
        amb.indexar(99)


def test_worker_executa_o_job_do_documento(amb):
    envio = amb.enviar("Manual.md", "conteúdo")
    executar = ExecutarProximoJob(
        amb.fila, amb.relogio, lambda org: {}, lambda *a: None, amb.catalogo, lambda r: {},
        indexar_documento=amb.indexar,
    )
    job = executar()
    assert job.status is StatusJob.CONCLUIDO
    assert job.resultado["documento_id"] == envio.documento.id
    assert amb.documentos.obter(envio.documento.id).indexado


def test_falha_da_indexacao_fica_no_job(amb):
    amb.enviar("Escaneado.pdf", " ")
    executar = ExecutarProximoJob(
        amb.fila, amb.relogio, lambda org: {}, lambda *a: None, amb.catalogo, lambda r: {},
        indexar_documento=amb.indexar,
    )
    job = executar()
    assert job.status is StatusJob.ERRO
    assert "PDF sem camada de texto" in job.erro


def test_extrator_falso_le_formato():
    [parte] = fakes.ExtratorFalso().extrair(FormatoDocumento.MARKDOWN, b"x")
    assert parte.texto == "x"


def test_descricao_vai_no_cabecalho_e_a_versao_no_metadado(amb):
    envio = amb.enviar("Plano.md", "linha um")
    amb.documentos.atualizar_descricao(envio.documento.id, "Plano de deploy de 2026")
    resultado = amb.indexar(envio.documento.id)
    [chunk] = amb.chunks()
    assert chunk.texto == "Plano.md\nDescrição: Plano de deploy de 2026\nlinha um"
    assert chunk.documento_versao == 1 and resultado["versao"] == 1


def test_versao_nova_troca_os_chunks(amb):
    from rag_fabrica.aplicacao.gestao.documentos import EnviarVersao

    envio = amb.enviar("Plano.md", "texto velho")
    amb.indexar(envio.documento.id)
    EnviarVersao(amb.documentos, amb.armazem, amb.fila, amb.relogio)(
        ADMIN, envio.documento.id, "Plano.md", b"texto novo"
    )
    amb.indexar(envio.documento.id)
    [chunk] = amb.chunks()
    assert "texto novo" in chunk.texto and chunk.documento_versao == 2


def test_remover_tira_do_indice_do_catalogo_e_do_disco(amb):
    from rag_fabrica.aplicacao.gestao.documentos import EnviarVersao

    envio = amb.enviar("Plano.md", "um")
    fica = amb.enviar("Outro.md", "dois")
    amb.indexar(envio.documento.id)
    amb.indexar(fica.documento.id)
    EnviarVersao(amb.documentos, amb.armazem, amb.fila, amb.relogio)(ADMIN, envio.documento.id, "Plano.md", b"tres")

    resultado = RemoverDocumento(amb.documentos, amb.armazem, amb.indice)(envio.documento.id)

    assert resultado == {"documento_id": envio.documento.id, "removido": True, "versoes_apagadas": 2}
    assert [c.documento_id for c in amb.chunks()] == [fica.documento.id]
    assert amb.documentos.obter(envio.documento.id) is None
    assert [h for h, _ in amb.armazem.originais] == [fica.documento.hash]
    assert RemoverDocumento(amb.documentos, amb.armazem, amb.indice)(envio.documento.id)["removido"] is False


def test_worker_executa_a_remocao(amb):
    from rag_fabrica.aplicacao.gestao.documentos import SolicitarRemocaoDocumento

    envio = amb.enviar("Plano.md", "um")
    executar = ExecutarProximoJob(
        amb.fila, amb.relogio, lambda org: {}, lambda *a: None, amb.catalogo, lambda r: {},
        indexar_documento=amb.indexar,
        remover_documento=RemoverDocumento(amb.documentos, amb.armazem, amb.indice),
    )
    executar()
    SolicitarRemocaoDocumento(amb.documentos, amb.fila, amb.relogio)(ADMIN, envio.documento.id)
    job = executar()
    assert job.status is StatusJob.CONCLUIDO and job.resultado["removido"]
    assert amb.documentos.obter(envio.documento.id) is None
