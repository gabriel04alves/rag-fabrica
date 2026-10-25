"""Gerador compatível com a API da OpenAI (Groq, Ollama) contra um servidor HTTP local, sem rede."""

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from rag_fabrica import portas
from rag_fabrica.adaptadores.modelos import SeletorModelosFixo
from rag_fabrica.adaptadores.openai_compativel import ErroProvedor, GeradorOpenAICompativel
from rag_fabrica.dominio.agentes import PapelAgente

CHAVE = "gsk_chaveDeTesteQueNaoPodeVazar"


def _resposta(texto="olá [1]", entrada=50, saida=7):
    return {
        "choices": [{"message": {"role": "assistant", "content": texto}}],
        "usage": {"prompt_tokens": entrada, "completion_tokens": saida},
    }


class Servidor:
    """Responde a `/chat/completions` com a função dada e registra os pedidos."""

    def __init__(self, respostas):
        self.respostas = respostas
        self.pedidos = []
        servidor = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                corpo = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                servidor.pedidos.append((self.path, dict(self.headers), corpo))
                status, resposta, cabecalhos = servidor.respostas(len(servidor.pedidos))
                dados = json.dumps(resposta).encode()
                self.send_response(status)
                for nome, valor in cabecalhos.items():
                    self.send_header(nome, valor)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(dados)))
                self.end_headers()
                self.wfile.write(dados)

            def log_message(self, *args):
                pass

        self.http = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.http.serve_forever, daemon=True).start()
        self.url = f"http://127.0.0.1:{self.http.server_port}/v1"


@pytest.fixture
def servidor():
    criados = []

    def criar(respostas):
        s = Servidor(respostas)
        criados.append(s)
        return s

    yield criar
    for s in criados:
        s.http.shutdown()


def test_envia_instrucoes_conteudo_modelo_e_temperatura(servidor):
    s = servidor(lambda _: (200, _resposta(), {}))
    gerador = GeradorOpenAICompativel(s.url, CHAVE, "groq")

    geracao = gerador.gerar("regras", "contexto", "modelo-x", 0.3)

    caminho, cabecalhos, corpo = s.pedidos[0]
    assert caminho == "/v1/chat/completions"
    assert cabecalhos["Authorization"] == f"Bearer {CHAVE}"
    assert corpo["model"] == "modelo-x" and corpo["temperature"] == 0.3
    assert corpo["messages"] == [
        {"role": "system", "content": "regras"},
        {"role": "user", "content": "contexto"},
    ]
    assert "response_format" not in corpo
    assert (geracao.texto, geracao.tokens_entrada, geracao.tokens_saida) == ("olá [1]", 50, 7)


def test_pede_json_quando_pedido(servidor):
    s = servidor(lambda _: (200, _resposta("{}"), {}))

    GeradorOpenAICompativel(s.url, CHAVE, "groq").gerar("responda em JSON", "c", "m", 0.0, formato_json=True)

    assert s.pedidos[0][2]["response_format"] == {"type": "json_object"}


def test_sem_chave_nao_manda_autorizacao(servidor):
    """O Ollama local não tem chave."""
    s = servidor(lambda _: (200, _resposta(), {}))

    GeradorOpenAICompativel(s.url, None, "ollama").gerar("r", "c", "m", 0.0)

    assert "Authorization" not in s.pedidos[0][1]


def test_sem_contagem_de_tokens_registra_nulo(servidor):
    s = servidor(lambda _: (200, {"choices": [{"message": {"content": "ok"}}]}, {}))

    geracao = GeradorOpenAICompativel(s.url, None, "ollama").gerar("r", "c", "m", 0.0)

    assert (geracao.tokens_entrada, geracao.tokens_saida) == (None, None)


def test_repete_no_429_com_o_tempo_do_retry_after(servidor):
    s = servidor(lambda n: (429, {"error": {"message": "rate"}}, {"Retry-After": "3"}) if n == 1 else (200, _resposta(), {}))
    esperas = []

    geracao = GeradorOpenAICompativel(s.url, CHAVE, "groq", espera=esperas.append).gerar("r", "c", "m", 0.0)

    assert geracao.texto == "olá [1]"
    assert esperas == [3.0 + 1.0]


def test_repete_no_5xx_com_espera_crescente(servidor):
    s = servidor(lambda n: (503, {}, {}) if n < 3 else (200, _resposta(), {}))
    esperas = []

    GeradorOpenAICompativel(s.url, CHAVE, "groq", espera=esperas.append).gerar("r", "c", "m", 0.0)

    assert esperas == [1, 2]


def test_429_com_espera_longa_falha_sem_esperar(servidor):
    """Cota diária: esperar horas no meio de uma pergunta não serve."""
    s = servidor(lambda _: (429, {}, {"Retry-After": "3600"}))
    esperas = []

    with pytest.raises(ErroProvedor, match="429"):
        GeradorOpenAICompativel(s.url, CHAVE, "groq", espera=esperas.append).gerar("r", "c", "m", 0.0)
    assert esperas == []


def test_erro_nao_mostra_a_chave_nem_o_corpo(servidor):
    s = servidor(lambda _: (401, {"error": {"message": f"chave inválida {CHAVE}"}}, {}))

    with pytest.raises(ErroProvedor) as erro:
        GeradorOpenAICompativel(s.url, CHAVE, "groq").gerar("r", "c", "m", 0.0)

    assert CHAVE not in str(erro.value)
    assert "groq" in str(erro.value) and "401" in str(erro.value)


def test_resposta_vazia_falha(servidor):
    s = servidor(lambda _: (200, _resposta(""), {}))

    with pytest.raises(ErroProvedor, match="vazia"):
        GeradorOpenAICompativel(s.url, None, "ollama").gerar("r", "c", "m", 0.0)


def test_sem_conexao_falha_com_mensagem():
    gerador = GeradorOpenAICompativel("http://127.0.0.1:1/v1", CHAVE, "ollama", espera=lambda _: None)

    with pytest.raises(ErroProvedor, match="Sem conexão com ollama"):
        gerador.gerar("r", "c", "m", 0.0)


def test_cumpre_a_porta_e_o_seletor_tambem():
    gerador = GeradorOpenAICompativel("http://x/v1", None, "ollama")
    cadeia = portas.CadeiaModelos((portas.ModeloEscolhido(gerador, "m", "ollama:m"),))
    seletor = SeletorModelosFixo({PapelAgente.ORQUESTRADOR: cadeia})

    assert isinstance(gerador, portas.Gerador)
    assert isinstance(seletor, portas.SeletorModelos)
    assert seletor.para(PapelAgente.ORQUESTRADOR) is cadeia
    assert seletor.para(PapelAgente.COMPOSITOR) is None


@pytest.mark.integracao
def test_groq_de_verdade_em_json():
    """Usa a `GROQ_API_KEY` e o `RAG_MODELO_LEVE` do `.env`, pela composição."""
    from rag_fabrica.adaptadores.openai_compativel import URL_GROQ
    from rag_fabrica.composicao import carregar_configuracao

    config = carregar_configuracao()
    if not config.groq_api_key:
        pytest.skip("sem GROQ_API_KEY no .env")
    leve = next(iter(config.modelos.get(PapelAgente.ORQUESTRADOR, ())), None)
    modelo = leve.split(":", 1)[1] if leve and leve.startswith("groq:") else "openai/gpt-oss-20b"
    gerador = GeradorOpenAICompativel(URL_GROQ, config.groq_api_key, "groq")

    geracao = gerador.gerar('Responda só com o JSON {"ok": true}.', "Teste.", modelo, 0.0, formato_json=True)

    assert json.loads(geracao.texto) == {"ok": True}
    assert geracao.tokens_entrada


def test_5xx_depois_das_repeticoes_e_provedor_indisponivel(servidor):
    """A sobrecarga vira `ProvedorIndisponivel`, que o núcleo usa para cair na cadeia (SPEC-042)."""
    s = servidor(lambda _: (503, {}, {}))

    with pytest.raises(portas.ProvedorIndisponivel, match="503"):
        GeradorOpenAICompativel(s.url, CHAVE, "groq", espera=lambda _: None).gerar("r", "c", "m", 0.0)


def test_cota_diaria_e_provedor_indisponivel(servidor):
    s = servidor(lambda _: (429, {}, {"Retry-After": "3600"}))

    with pytest.raises(portas.ProvedorIndisponivel):
        GeradorOpenAICompativel(s.url, CHAVE, "groq", espera=lambda _: None).gerar("r", "c", "m", 0.0)


def test_erro_nao_temporario_nao_e_provedor_indisponivel(servidor):
    s = servidor(lambda _: (400, {}, {}))

    with pytest.raises(ErroProvedor) as erro:
        GeradorOpenAICompativel(s.url, CHAVE, "groq").gerar("r", "c", "m", 0.0)
    assert not isinstance(erro.value, portas.ProvedorIndisponivel)
