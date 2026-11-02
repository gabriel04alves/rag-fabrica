"""Embedders locais: lógica testada com modelo falso; pesos reais só em `integracao`."""

import math

import numpy as np
import pytest

from rag_fabrica import portas
from rag_fabrica.adaptadores.embedder_local import EmbedderEmbeddingGemma, EmbedderHarrier

REVISAO = "914f7f89142e33e77833254d9c9b90c3cef7303b"


class ModeloFalso:
    def __init__(self, dimensao: int):
        self.dimensao = dimensao
        self.chamadas = []

    def encode(self, textos, **opcoes):
        self.chamadas.append((list(textos), opcoes))
        vetores = np.ones((len(textos), self.dimensao), dtype=np.float32)
        return vetores / math.sqrt(self.dimensao)


class FabricaFalsa:
    """Faz o papel do `SentenceTransformer`, guardando como foi chamado."""

    def __init__(self, dimensao: int, erro: Exception | None = None):
        self.modelo = ModeloFalso(dimensao)
        self.cargas = []
        self.erro = erro

    def __call__(self, **argumentos):
        self.cargas.append(argumentos)
        if self.erro:
            raise self.erro
        return self.modelo


def _gemma(fabrica, **opcoes):
    return EmbedderEmbeddingGemma("google/embeddinggemma-2", REVISAO, 768, carregar=fabrica, **opcoes)


def _harrier(fabrica):
    return EmbedderHarrier("microsoft/harrier-oss-v1-0.6b", "f9b9dc8d367d", 1024, carregar=fabrica)


def test_cumprem_a_porta():
    assert isinstance(_gemma(FabricaFalsa(768)), portas.Embedder)
    assert isinstance(_harrier(FabricaFalsa(1024)), portas.Embedder)


def test_nome_traz_modelo_dimensao_e_inicio_da_revisao():
    embedder = _gemma(FabricaFalsa(768))
    assert embedder.nome == "embeddinggemma-2-768-914f7f8"
    assert (embedder.revisao, embedder.dimensao) == (REVISAO, 768)


def test_outra_revisao_e_outro_nome():
    outro = EmbedderEmbeddingGemma("google/embeddinggemma-2", "0123456789", 768, carregar=FabricaFalsa(768))
    assert outro.nome != _gemma(FabricaFalsa(768)).nome


def test_nao_carrega_o_modelo_antes_do_primeiro_uso():
    fabrica = FabricaFalsa(768)
    embedder = _gemma(fabrica)
    assert fabrica.cargas == []
    embedder.embeddar_consulta("a")
    embedder.embeddar_consulta("b")
    assert len(fabrica.cargas) == 1


def test_gemma_carrega_so_o_nucleo_de_texto_na_revisao_fixa_em_cpu_e_fp32():
    fabrica = FabricaFalsa(768)
    _gemma(fabrica).embeddar_consulta("a")
    carga = fabrica.cargas[0]
    assert carga["model_name_or_path"] == "google/embeddinggemma-2"
    assert carga["revision"] == REVISAO
    assert carga["device"] == "cpu"
    assert carga["config_kwargs"] == {"vision_config": None, "audio_config": None}
    assert carga["precisao"] == "float32"


def test_threads_vao_para_a_carga_do_modelo():
    fabrica = FabricaFalsa(768)
    _gemma(fabrica, threads=3).embeddar_consulta("a")
    assert fabrica.cargas[0]["threads"] == 3


def test_sem_threads_a_carga_deixa_o_padrao_do_pytorch():
    fabrica = FabricaFalsa(768)
    _gemma(fabrica).embeddar_consulta("a")
    assert fabrica.cargas[0]["threads"] is None


def test_gemma_usa_os_prompts_de_consulta_e_de_documento():
    fabrica = FabricaFalsa(768)
    embedder = _gemma(fabrica)
    embedder.embeddar_consulta("como gera gráficos?")
    embedder.embeddar_documentos(["doc"])
    (_, consulta), (_, documento) = fabrica.modelo.chamadas
    assert consulta["prompt_name"] == "SearchQuery"
    assert documento["prompt_name"] == "Document"
    assert consulta["normalize_embeddings"] and documento["normalize_embeddings"]


def test_harrier_instrui_so_a_consulta():
    fabrica = FabricaFalsa(1024)
    embedder = _harrier(fabrica)
    embedder.embeddar_consulta("q")
    embedder.embeddar_documentos(["d"])
    (_, consulta), (_, documento) = fabrica.modelo.chamadas
    assert consulta["prompt_name"] == "web_search_query"
    # Prompt vazio, e não nulo: com nulo, o modelo aplicaria o prompt padrão.
    assert documento["prompt"] == "" and "prompt_name" not in documento
    assert "config_kwargs" not in fabrica.cargas[0]


def test_devolve_listas_normalizadas_um_vetor_por_texto():
    embedder = _harrier(FabricaFalsa(1024))
    vetores = embedder.embeddar_documentos(["a", "b", "c"])
    assert len(vetores) == 3 and all(len(v) == 1024 for v in vetores)
    assert isinstance(vetores[0], list) and isinstance(vetores[0][0], float)
    assert math.isclose(sum(v * v for v in vetores[0]), 1.0, rel_tol=1e-5)


def test_lote_pequeno_segura_a_ram():
    fabrica = FabricaFalsa(768)
    _gemma(fabrica, lote=2).embeddar_documentos(["a", "b", "c"])
    assert fabrica.modelo.chamadas[0][1]["batch_size"] == 2


def test_sem_textos_nao_carrega_nem_chama():
    fabrica = FabricaFalsa(768)
    assert _gemma(fabrica).embeddar_documentos([]) == []
    assert fabrica.cargas == []


def test_dimensao_diferente_da_configurada_falha_com_mensagem():
    embedder = _gemma(FabricaFalsa(512))
    with pytest.raises(RuntimeError, match="512 dimensões.*768"):
        embedder.embeddar_consulta("a")


def test_falha_na_carga_diz_o_modelo_e_a_revisao_e_nao_troca_de_modelo():
    fabrica = FabricaFalsa(768, erro=OSError("sem rede"))
    embedder = _gemma(fabrica)
    with pytest.raises(RuntimeError, match=r"google/embeddinggemma-2 \(914f7f8\).*sem rede"):
        embedder.embeddar_documentos(["a"])
    # Na próxima chamada tenta de novo o mesmo modelo, sem cair para outro.
    with pytest.raises(RuntimeError):
        embedder.embeddar_consulta("a")
    assert [c["model_name_or_path"] for c in fabrica.cargas] == ["google/embeddinggemma-2"] * 2


def _real(classe):
    from rag_fabrica import composicao

    modelo, revisao, dimensao = composicao.MODELOS_LOCAIS[classe]
    return classe(modelo, revisao, dimensao)


@pytest.mark.integracao
@pytest.mark.parametrize("classe", [EmbedderEmbeddingGemma, EmbedderHarrier])
def test_pesos_reais_aproximam_consulta_e_documento_relacionados(classe):
    embedder = _real(classe)
    consulta = embedder.embeddar_consulta("como o projeto desenha os gráficos?")
    relacionado, outro = embedder.embeddar_documentos(
        ["O componente charts usa o Chart.js para desenhar gráficos.", "Receita de bolo de cenoura."]
    )
    assert len(consulta) == embedder.dimensao
    assert math.isclose(sum(v * v for v in consulta), 1.0, rel_tol=1e-3)
    similaridade = lambda a, b: sum(x * y for x, y in zip(a, b))  # noqa: E731
    assert similaridade(consulta, relacionado) > similaridade(consulta, outro)
