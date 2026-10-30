"""Adaptador Gemini: lógica testada com cliente falso; chamada real só em `integracao`."""

import math
from types import SimpleNamespace

import pytest
from google.genai import errors

from rag_fabrica.adaptadores.gemini import EmbedderGemini, GeradorGemini
from rag_fabrica.portas import ProvedorIndisponivel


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
        return SimpleNamespace(
            text="resposta [1]",
            usage_metadata=SimpleNamespace(prompt_token_count=120, candidates_token_count=30),
        )


def _cliente(modelos):
    return SimpleNamespace(models=modelos)


def test_nome_traz_modelo_e_dimensao():
    assert EmbedderGemini(_cliente(ModelosFalsos())).nome == "gemini-embedding-2-768"


def test_revisao_de_modelo_de_api_e_o_proprio_modelo_e_dimensao_768():
    embedder = EmbedderGemini(_cliente(ModelosFalsos()))
    assert (embedder.revisao, embedder.dimensao) == ("gemini-embedding-2", 768)


def test_documentos_em_lotes_com_prefixo_de_documento_e_dimensao():
    """O `gemini-embedding-2` ignora o `task_type`: a tarefa vai no texto (ADR-0020)."""
    modelos = ModelosFalsos()
    vetores = EmbedderGemini(_cliente(modelos), lote=100).embeddar_documentos(["t"] * 250)
    assert [len(c[1]) for c in modelos.chamadas] == [100, 100, 50]
    modelo, conteudos, config = modelos.chamadas[0]
    assert modelo == "gemini-embedding-2"
    # um `Content` por texto: uma lista de strings vira um vetor só (ADR-0020)
    assert [p.text for p in conteudos[0].parts] == ["title: none | text: t"]
    assert (config.task_type, config.output_dimensionality) == (None, 768)
    assert len(vetores) == 250


def test_vetores_saem_normalizados():
    vetor = EmbedderGemini(_cliente(ModelosFalsos())).embeddar_consulta("pergunta")
    assert vetor == pytest.approx([0.6, 0.8])
    assert math.isclose(sum(v * v for v in vetor), 1.0)


def test_consulta_usa_o_prefixo_de_busca():
    modelos = ModelosFalsos()
    EmbedderGemini(_cliente(modelos)).embeddar_consulta("pergunta")
    assert [c.parts[0].text for c in modelos.chamadas[0][1]] == ["task: search result | query: pergunta"]
    assert modelos.chamadas[0][2].task_type is None


def test_repete_depois_de_erro_temporario():
    modelos = ModelosFalsos(falhas=2)
    esperas = []
    embedder = EmbedderGemini(_cliente(modelos), espera=esperas.append)
    assert embedder.embeddar_consulta("p") == pytest.approx([0.6, 0.8])
    assert esperas == [1, 2]


class CotaPorMinuto(ModelosFalsos):
    """Recusa acima de 100 textos por minuto, como a cota gratuita do embedding."""

    def __init__(self, informa_atraso=True):
        super().__init__()
        self.agora = 0.0
        self.usados: list[tuple[float, int]] = []
        self.informa_atraso = informa_atraso

    def embed_content(self, model, contents, config):
        recentes = [(t, n) for t, n in self.usados if self.agora - t < 60]
        if sum(n for _, n in recentes) + len(contents) > 100:
            # como a API: quanto falta para o pedido mais antigo sair da janela
            atraso = f"{60 - (self.agora - recentes[0][0]):g}s"
            detalhes = [{"@type": "type.googleapis.com/google.rpc.RetryInfo", "retryDelay": atraso}]
            raise errors.ClientError(429, {"error": {
                "code": 429, "status": "RESOURCE_EXHAUSTED", "message": "quota",
                "details": detalhes if self.informa_atraso else [],
            }})
        self.usados.append((self.agora, len(contents)))
        return super().embed_content(model, contents, config)


def test_respeita_a_cota_por_minuto_com_o_atraso_da_api():
    modelos = CotaPorMinuto()
    esperas = []

    def esperar(segundos):
        esperas.append(segundos)
        modelos.agora += segundos

    vetores = EmbedderGemini(_cliente(modelos), espera=esperar).embeddar_documentos(["t"] * 250)
    assert len(vetores) == 250
    # a API pede 60 s antes do segundo e do terceiro lote; o adaptador espera isso e 1 s de folga
    assert esperas == [61, 61]


def test_429_sem_atraso_espera_um_minuto():
    modelos = CotaPorMinuto(informa_atraso=False)
    esperas = []

    def esperar(segundos):
        esperas.append(segundos)
        modelos.agora += segundos

    EmbedderGemini(_cliente(modelos), espera=esperar).embeddar_documentos(["t"] * 150)
    assert esperas == [60]


def test_gerador_passa_instrucoes_como_system_instruction():
    modelos = ModelosFalsos()
    gerador = GeradorGemini(_cliente(modelos))
    geracao = gerador.gerar("regras", "contexto e pergunta", "gemini-x-flash", 0.3)
    assert geracao.texto == "resposta [1]"
    modelo, conteudo, config = modelos.chamadas[0]
    assert (modelo, conteudo, config.system_instruction) == (
        "gemini-x-flash", "contexto e pergunta", "regras"
    )


def test_gerador_usa_modelo_e_temperatura_da_chamada_e_conta_tokens():
    """O perfil escolhe modelo e temperatura a cada pergunta (SPEC-006)."""
    modelos = ModelosFalsos()
    gerador = GeradorGemini(_cliente(modelos))
    geracao = gerador.gerar("r", "c", "modelo-b", 0.7)
    modelo, _, config = modelos.chamadas[0]
    assert (modelo, config.temperature) == ("modelo-b", 0.7)
    assert (geracao.tokens_entrada, geracao.tokens_saida) == (120, 30)


def test_gerador_pede_json_ao_provedor_so_quando_pedido():
    """O plano e o veredito do modo multiagente vêm em JSON (SPEC-039)."""
    modelos = ModelosFalsos()
    gerador = GeradorGemini(_cliente(modelos))
    gerador.gerar("r", "c", "m", 0.0, formato_json=True)
    gerador.gerar("r", "c", "m", 0.0)
    assert modelos.chamadas[0][2].response_mime_type == "application/json"
    assert modelos.chamadas[1][2].response_mime_type is None


def test_gerador_sem_contagem_de_tokens_registra_nulo():
    modelos = ModelosFalsos()
    modelos.generate_content = lambda model, contents, config: SimpleNamespace(
        text="ok", usage_metadata=None
    )
    geracao = GeradorGemini(_cliente(modelos)).gerar("r", "c", "m", 0.2)
    assert (geracao.tokens_entrada, geracao.tokens_saida) == (None, None)


@pytest.mark.integracao
def test_embedding_real_tem_768_dimensoes():
    from rag_fabrica.composicao import carregar_configuracao
    from rag_fabrica.adaptadores.gemini import cliente_gemini

    config = carregar_configuracao()
    embedder = EmbedderGemini(cliente_gemini(config.gemini_api_key))
    assert len(embedder.embeddar_consulta("teste")) == 768
    # um vetor por texto, e textos diferentes dão vetores diferentes
    a, b = embedder.embeddar_documentos(["login com token", "migração do banco"])
    assert len(a) == len(b) == 768 and a != b


def test_cota_diaria_falha_em_vez_de_esperar_horas():
    class CotaDiaria(ModelosFalsos):
        def embed_content(self, model, contents, config):
            detalhes = [{"@type": "type.googleapis.com/google.rpc.RetryInfo", "retryDelay": "3600s"}]
            raise errors.ClientError(429, {"error": {"code": 429, "message": "quota", "details": detalhes}})

    esperas = []
    with pytest.raises(errors.ClientError):
        EmbedderGemini(_cliente(CotaDiaria()), espera=esperas.append).embeddar_consulta("p")
    assert esperas == []


def test_menos_vetores_que_textos_falha_com_mensagem():
    class ModelosQueJuntam(ModelosFalsos):
        def embed_content(self, model, contents, config):
            return SimpleNamespace(embeddings=[SimpleNamespace(values=[3.0, 4.0])])

    with pytest.raises(RuntimeError, match="1 vetores para 3 textos"):
        EmbedderGemini(_cliente(ModelosQueJuntam())).embeddar_documentos(["a", "b", "c"])


class GeracaoQueFalha(ModelosFalsos):
    def __init__(self, erro):
        super().__init__()
        self.erro = erro

    def generate_content(self, model, contents, config):
        raise self.erro


def test_gerador_sobrecarregado_vira_provedor_indisponivel():
    """503 depois das repetições: o núcleo cai para o próximo modelo da cadeia (SPEC-042)."""
    modelos = GeracaoQueFalha(errors.ServerError(503, {"error": {"message": "overloaded"}}))
    esperas = []

    with pytest.raises(ProvedorIndisponivel, match="503"):
        GeradorGemini(_cliente(modelos), espera=esperas.append).gerar("i", "c", "m", 0.0)
    assert esperas == [1, 2, 4, 8]


def test_gerador_com_cota_diaria_vira_provedor_indisponivel():
    detalhes = [{"@type": "type.googleapis.com/google.rpc.RetryInfo", "retryDelay": "3600s"}]
    modelos = GeracaoQueFalha(errors.ClientError(429, {"error": {"code": 429, "message": "q", "details": detalhes}}))

    with pytest.raises(ProvedorIndisponivel, match="429"):
        GeradorGemini(_cliente(modelos), espera=lambda _: None).gerar("i", "c", "m", 0.0)


def test_gerador_com_erro_nao_temporario_propaga_o_erro_do_sdk():
    modelos = GeracaoQueFalha(errors.ClientError(400, {"error": {"message": "inválido"}}))

    with pytest.raises(errors.ClientError):
        GeradorGemini(_cliente(modelos), espera=lambda _: None).gerar("i", "c", "m", 0.0)
