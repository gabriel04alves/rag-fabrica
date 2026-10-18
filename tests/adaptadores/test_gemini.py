"""Adaptador Gemini: lógica testada com cliente falso; chamada real só em `integracao`."""

import math
from types import SimpleNamespace

import pytest
from google.genai import errors

from rag_fabrica.adaptadores.gemini import EmbedderGemini, GeradorGemini


class ModelosFalsos:
    def __init__(self, falhas: int = 0):
        self.chamadas = []
        self.falhas = falhas

    def embed_content(self, model, contents, config):
        self.chamadas.append((model, list(contents), config))
        if self.falhas:
            self.falhas -= 1
            raise errors.ServerError(503, {"error": {"message": "indisponível"}})
        return SimpleNamespace(
            embeddings=[SimpleNamespace(values=[3.0, 4.0]) for _ in contents]
        )

    def generate_content(self, model, contents, config):
        self.chamadas.append((model, contents, config))
        return SimpleNamespace(text="resposta [1]")


def _cliente(modelos):
    return SimpleNamespace(models=modelos)


def test_nome_traz_modelo_e_dimensao():
    assert EmbedderGemini(_cliente(ModelosFalsos())).nome == "gemini-embedding-001-768"


def test_documentos_em_lotes_com_tipo_de_tarefa_e_dimensao():
    modelos = ModelosFalsos()
    vetores = EmbedderGemini(_cliente(modelos), lote=100).embeddar_documentos(["t"] * 250)
    assert [len(c[1]) for c in modelos.chamadas] == [100, 100, 50]
    config = modelos.chamadas[0][2]
    assert (config.task_type, config.output_dimensionality) == ("RETRIEVAL_DOCUMENT", 768)
    assert len(vetores) == 250


def test_vetores_saem_normalizados():
    vetor = EmbedderGemini(_cliente(ModelosFalsos())).embeddar_consulta("pergunta")
    assert vetor == pytest.approx([0.6, 0.8])
    assert math.isclose(sum(v * v for v in vetor), 1.0)


def test_consulta_usa_tipo_de_tarefa_de_consulta():
    modelos = ModelosFalsos()
    EmbedderGemini(_cliente(modelos)).embeddar_consulta("pergunta")
    assert modelos.chamadas[0][2].task_type == "RETRIEVAL_QUERY"


def test_repete_depois_de_erro_temporario():
    modelos = ModelosFalsos(falhas=2)
    esperas = []
    embedder = EmbedderGemini(_cliente(modelos), espera=esperas.append)
    assert embedder.embeddar_consulta("p") == pytest.approx([0.6, 0.8])
    assert esperas == [1, 2]


def test_gerador_passa_instrucoes_como_system_instruction():
    modelos = ModelosFalsos()
    gerador = GeradorGemini(_cliente(modelos), modelo="gemini-x-flash")
    assert gerador.modelo == "gemini-x-flash"
    assert gerador.gerar("regras", "contexto e pergunta") == "resposta [1]"
    modelo, conteudo, config = modelos.chamadas[0]
    assert (modelo, conteudo, config.system_instruction) == (
        "gemini-x-flash", "contexto e pergunta", "regras"
    )


@pytest.mark.integracao
def test_embedding_real_tem_768_dimensoes():
    from rag_fabrica.composicao import carregar_configuracao
    from rag_fabrica.adaptadores.gemini import cliente_gemini

    config = carregar_configuracao()
    vetor = EmbedderGemini(cliente_gemini(config.gemini_api_key)).embeddar_consulta("teste")
    assert len(vetor) == 768
