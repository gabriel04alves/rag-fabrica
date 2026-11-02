"""Reindexação completa pela camada bruta, depois de trocar o embedder (SPEC-032)."""

from dataclasses import replace
from datetime import UTC, datetime

import pytest

from rag_fabrica.aplicacao.ingestao.ingerir import Ingerir
from rag_fabrica.aplicacao.ingestao.reindexacao import ReindexarTudo
from rag_fabrica.dominio import ClasseAtivo, Documento, FormatoDocumento
from tests import fakes



class EmbedderQueNaoCarrega(fakes.EmbedderFalso):
    def embeddar_consulta(self, texto):
        raise RuntimeError("Não foi possível carregar o modelo de embedding m (914f7f8): sem rede")

    def embeddar_documentos(self, textos):
        raise AssertionError("não devia embeddar depois da falha da carga")


class Ambiente:
    def __init__(self, embedder=None):
        self.embedder = embedder or fakes.EmbedderFalso()
        self.catalogo = fakes.CatalogoFalso()
        self.coletor = fakes.ColetorFalso({"README.md": "# Portal\nUse docker."}, sha="abc123")
        self.rastreador = fakes.RastreadorFalso()
        self.ingerir = Ingerir(
            coletor=self.coletor,
            embedder=self.embedder,
            indice=fakes.IndiceFalso(),
            catalogo=self.catalogo,
            relogio=fakes.RelogioFalso(),
            historico=fakes.HistoricoFalso({}),
            rastreador=self.rastreador,
        )
        self.documentos = fakes.DocumentosFalsos()
        self.indexados: list[int] = []

    def indexar(self, documento_id: int) -> dict:
        if documento_id == 99:
            raise ValueError("Documento 99 não existe")
        self.indexados.append(documento_id)
        return {"documento_id": documento_id}

    def caso(self) -> ReindexarTudo:
        return ReindexarTudo(self.ingerir, self.indexar, self.catalogo, self.documentos, self.embedder)


@pytest.fixture
def amb():
    ambiente = Ambiente()
    ambiente.ingerir(fakes.REPO)  # a primeira ingestão, com rede, já foi feita
    ambiente.coletor.atualizacoes.clear()
    ambiente.rastreador.atualizacoes.clear()
    return ambiente


def _documento(amb, id_, nome="Guia.md"):
    amb.documentos.documentos[id_] = Documento(
        id_, nome, FormatoDocumento.MARKDOWN, ClasseAtivo.DOCUMENTACAO, f"h{id_}", 10, datetime(2026, 10, 1, tzinfo=UTC)
    )


def test_reprocessa_todos_os_repositorios_sem_rede(amb):
    resultado = amb.caso()()
    assert resultado.repositorios == [fakes.REPO.nome_completo]
    assert resultado.falhas == {}
    # Sem GitHub: coletor e rastreador só leem a camada bruta.
    assert amb.coletor.atualizacoes == [False]
    assert amb.rastreador.atualizacoes == [False]
    [registro] = amb.catalogo.listar_repositorios()
    assert "__falso-64__" in registro.colecao


def test_reindexa_os_documentos(amb):
    _documento(amb, 1)
    _documento(amb, 2, "Ata.md")
    resultado = amb.caso()()
    assert sorted(resultado.documentos) == [1, 2] and sorted(amb.indexados) == [1, 2]


def test_pausado_fica_de_fora(amb):
    amb.catalogo.pausar(fakes.REPO, True)
    resultado = amb.caso()()
    assert resultado.repositorios == [] and resultado.pausados == [fakes.REPO.nome_completo]


def test_falha_de_um_item_nao_para_os_outros_e_fica_registrada(amb):
    _documento(amb, 99)
    _documento(amb, 1)
    resultado = amb.caso()()
    assert resultado.falhas == {"documento 99": "Documento 99 não existe"}
    assert resultado.repositorios == [fakes.REPO.nome_completo] and resultado.documentos == [1]


def test_falha_na_carga_do_modelo_para_tudo_com_a_mensagem(amb):
    amb.embedder = EmbedderQueNaoCarrega()
    _documento(amb, 1)
    with pytest.raises(RuntimeError, match="carregar o modelo de embedding"):
        amb.caso()()
    assert amb.indexados == [] and amb.coletor.atualizacoes == []


def test_avisa_o_progresso_da_ingestao(amb):
    avisos = []
    amb.caso()(progresso=avisos.append)
    assert avisos  # o mesmo callback da SPEC-029


def test_documentos_da_classe_a4_tambem_entram(amb):
    _documento(amb, 3, "Ata de reunião.md")
    amb.documentos.documentos[3] = replace(amb.documentos.documentos[3], classe=ClasseAtivo.REUNIOES)
    assert amb.caso()().documentos == [3]
