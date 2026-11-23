"""O `responder` no modo multiagente, do plano às fontes (SPEC-039: RF12, RF14, RNF06 e o teto)."""

import json
from dataclasses import replace

import pytest

from rag_fabrica.aplicacao.resposta.multiagente.compositor import ABERTURA_SEM_EVIDENCIA
from rag_fabrica.aplicacao.resposta.multiagente.fluxo import TETO_CHAMADAS
from rag_fabrica.aplicacao.resposta.multiagente.prompts import (
    INSTRUCOES_ESPECIALISTA,
    INSTRUCOES_ORQUESTRADOR,
    INSTRUCOES_REVALIDACAO,
    INSTRUCOES_VERIFICADOR,
)
from rag_fabrica.aplicacao.resposta.prompt import INSTRUCOES, INSTRUCOES_REESCRITA
from rag_fabrica.aplicacao.resposta.responder import Responder
from rag_fabrica.dominio import Geracao, MapaModelos, Mensagem, OrigemAbstencao, Papel, PapelMensagem, Usuario
from rag_fabrica.dominio.resposta.agentes import ModoResposta, PapelAgente
from rag_fabrica.portas import ProvedorIndisponivel
from tests import fakes
from tests.aplicacao.resposta.multiagente import mundo

USUARIO = Usuario("ana@ifc.edu.br", Papel.USUARIO)


def papel_das_instrucoes(instrucoes: str) -> str:
    if instrucoes == INSTRUCOES_ORQUESTRADOR or instrucoes.startswith("Você planeja a resposta"):
        return "orquestrador"  # a variante sem raciocínio tem outras instruções (SPEC-057)
    for papel, texto in INSTRUCOES_ESPECIALISTA.items():
        if instrucoes == texto:
            return papel.value
    if instrucoes.startswith("Você escreve a resposta final"):
        return "compositor"
    if instrucoes.startswith("Você responde a uma pergunta"):
        return "sem-evidencia"
    if instrucoes == INSTRUCOES_VERIFICADOR:
        return "verificador"
    if instrucoes == INSTRUCOES_REVALIDACAO:
        return "revalidacao"
    if instrucoes == INSTRUCOES_REESCRITA:
        return "reescrita"
    if instrucoes.startswith(INSTRUCOES):  # com a política, as instruções crescem no fim (SPEC-017)
        return "simples"
    raise AssertionError(f"instrução desconhecida: {instrucoes[:60]}")


class GeradorDosPapeis(fakes.GeradorFalso):
    """Responde pelo papel; a resposta pode ser texto, função do conteúdo ou exceção."""

    def __init__(self, respostas: dict):
        super().__init__("")
        self.respostas = respostas
        self.papeis: list[str] = []

    def gerar(self, instrucoes, conteudo, modelo, temperatura, formato_json=False):
        papel = papel_das_instrucoes(instrucoes)
        self.chamadas.append((instrucoes, conteudo, modelo, temperatura))
        self.formatos_json.append(formato_json)
        self.papeis.append(papel)
        resposta = self.respostas[papel]
        if isinstance(resposta, Exception):
            raise resposta
        return Geracao(resposta(conteudo) if callable(resposta) else resposta, 10, 5)

    def conteudo(self, papel: str) -> str:
        return next(c for p, (_, c, _, _) in zip(self.papeis, self.chamadas, strict=True) if p == papel)


def plano(*agentes, mapa=False, historico=False):
    return json.dumps({
        "agentes": [{"agente": a, "subpergunta": "login jwt token"} for a in agentes],
        "mapa": mapa,
        "historico": historico,
        "risco": "nenhum",
    })


def numero(conteudo: str, caminho: str) -> int:
    """O número global que o trecho do caminho recebeu no conteúdo de um especialista."""
    for bloco in conteudo.split("<trecho ")[1:]:
        if caminho in bloco.split(">")[0]:
            return int(bloco.split('n="')[1].split('"')[0])
    raise AssertionError(f"{caminho} não está no conteúdo")


def numero_da_fonte(conteudo: str, rotulo: str) -> int:
    """O número que a lista de fontes do compositor dá ao rótulo."""
    linha = next(l for l in conteudo.split("<fontes>")[1].splitlines() if rotulo in l)
    return int(linha.split("]")[0].lstrip("["))


def compositor(conteudo: str) -> str:
    login, issue = numero_da_fonte(conteudo, "src/login.py"), numero_da_fonte(conteudo, "issue #7")
    return (
        f"O login fica em src/login.py [{login}] e usa JWT pela issue #7 [{issue}]. Fonte inventada [99]. "
        "Um JWT é um token assinado [geral]."
    )


def veredito_aprovado(conteudo: str) -> str:
    resposta = conteudo.split("<resposta>\n")[1].split("\n</resposta>")[0]
    return json.dumps({"situacao": "aprovada", "resposta": resposta, "problemas": []})


RESPOSTAS = {
    "orquestrador": plano("codigo", "porque"),
    "codigo": lambda c: f"O login está em src/login.py [{numero(c, 'src/login.py')}].",
    "porque": lambda c: f"JWT veio da issue #7 [{numero(c, 'issue #7')}].",
    "autoria": lambda c: f"@ana trabalhou em src/ [{numero(c, 'autoria de src/')}].",
    "documentacao": lambda c: f"O README explica [{numero(c, 'README.md')}].",
    "compositor": compositor,
    "verificador": veredito_aprovado,
    "sem-evidencia": "Um serializer converte objetos em dados simples [geral].",
    "simples": "Resposta do modo simples [1].",
    "reescrita": "Por que o login usa JWT?",
}


@pytest.fixture
def mundo_indexado():
    embedder, indice, catalogo = fakes.EmbedderFalso(), fakes.IndiceFalso(), fakes.CatalogoFalso()
    repositorio = mundo.indexar(indice, embedder)
    return embedder, indice, catalogo, [repositorio]


def _responder(mundo_indexado, respostas=None, teto=TETO_CHAMADAS, modelos=None, fallback=True, **perfil):
    """`modelos` é o mapa do perfil: papel → pares (gerador, `provedor:modelo`), na ordem de tentativa."""
    embedder, indice, catalogo, escopo = mundo_indexado
    gerador = GeradorDosPapeis(RESPOSTAS | (respostas or {}))
    modelos = modelos or {}
    mapa = MapaModelos.de({papel: [i for _, i in cadeia] for papel, cadeia in modelos.items()}) if modelos else None
    geradores = {i: g for cadeia in modelos.values() for g, i in cadeia}
    caso = Responder(
        embedder, indice, gerador, catalogo, fakes.RelogioFalso(),
        fakes.PerfisFalso(replace(fakes.PARAMETROS, modelos=mapa, **perfil)), fakes.PseudonimizadorFalso(),
        modo=ModoResposta.MULTIAGENTE, provedores=fakes.ProvedoresFalsos(geradores), teto_chamadas=teto,
        fallback=fallback,
    )
    return caso, gerador, catalogo, escopo


def test_fluxo_completo_cita_fontes_clicaveis_e_mantem_o_geral(mundo_indexado):
    caso, gerador, catalogo, escopo = _responder(mundo_indexado)

    resposta = caso(USUARIO, "Por que o login usa JWT?", escopo)

    assert gerador.papeis[0] == "orquestrador"
    assert sorted(gerador.papeis[1:3]) == ["codigo", "porque"]
    assert gerador.papeis[3:] == ["compositor", "verificador"]
    assert not resposta.abstencao and resposta.fontes_citadas
    assert [f.caminho for f in resposta.fontes] == ["src/login.py", "issues/7"]
    assert "[99]" in resposta.texto  # fora do conjunto recuperado não vira link (RF12)
    assert "[geral]" in resposta.texto
    registrados = catalogo.consultas[-1].trechos
    assert {t.agente for t in registrados} == {"codigo", "porque"}
    assert all(t.distancia == t.distancia for t in registrados)  # o contexto das ferramentas (NaN) não entra


def test_numeracao_global_e_compartilhada(mundo_indexado):
    caso, gerador, _, escopo = _responder(mundo_indexado)

    caso(USUARIO, "Por que o login usa JWT?", escopo)

    codigo, porque = gerador.conteudo("codigo"), gerador.conteudo("porque")
    numeros_codigo = {numero(codigo, "src/login.py")}
    numeros_porque = {numero(porque, "issue #7")}
    assert not numeros_codigo & numeros_porque
    rotulos = gerador.conteudo("compositor").split("<fontes>")[1]
    assert f"[{numero(codigo, 'src/login.py')}] fabrica-ifc/portal · src/login.py" in rotulos


def test_mapa_vai_ao_especialista_de_codigo_e_ao_compositor_so_quando_pedido(mundo_indexado):
    caso, gerador, _, escopo = _responder(mundo_indexado)
    caso(USUARIO, "Por que o login usa JWT?", escopo)
    assert "mapa do repositório" in gerador.conteudo("codigo")
    assert "<mapa>" not in gerador.conteudo("compositor")

    caso, gerador, _, escopo = _responder(mundo_indexado, {"orquestrador": plano("codigo", mapa=True)})
    caso(USUARIO, "Desenhe um diagrama do projeto", escopo)
    assert "<mapa>" in gerador.conteudo("compositor")


def test_historico_traz_a_linha_do_tempo_inteira_para_o_porque(mundo_indexado):
    caso, gerador, catalogo, escopo = _responder(mundo_indexado, {"orquestrador": plano("codigo", historico=True)})

    caso(USUARIO, "Qual o histórico do projeto?", escopo)

    assert "porque" in gerador.papeis  # entrou mesmo sem estar no plano
    porque = gerador.conteudo("porque")
    assert "linha do tempo, 2024-03 a 2024-08" in porque and "linha do tempo, 2024-09 a 2025-01" in porque
    assert "linha do tempo" not in gerador.conteudo("codigo")


def test_sem_evidencia_abstem_ensinando_o_geral_sem_chamar_especialista(mundo_indexado):
    caso, gerador, catalogo, escopo = _responder(mundo_indexado, limiar=0.0)

    resposta = caso(USUARIO, "O que é um serializer?", escopo)

    assert gerador.papeis == ["orquestrador", "sem-evidencia"]
    assert resposta.abstencao and resposta.origem_abstencao is OrigemAbstencao.LIMIAR
    assert resposta.fontes == [] and not resposta.fontes_citadas
    assert resposta.texto.startswith(ABERTURA_SEM_EVIDENCIA)
    assert "[geral]" in resposta.texto
    assert "Quem trabalhou na área: @ana" in resposta.texto  # quem trabalhou perto (RF13)
    assert catalogo.consultas[-1].trechos == []


def test_especialistas_sem_evidencia_viram_abstencao_do_modelo(mundo_indexado):
    caso, gerador, _, escopo = _responder(
        mundo_indexado, {"codigo": "SEM_EVIDENCIA\nNada.", "porque": "SEM_EVIDENCIA\nNada."}
    )

    resposta = caso(USUARIO, "Como o deploy é feito?", escopo)

    assert resposta.abstencao and resposta.origem_abstencao is OrigemAbstencao.MODELO
    assert resposta.fontes == [] and gerador.papeis[-1] == "sem-evidencia"


@pytest.mark.parametrize("orquestrador", ["não é json", RuntimeError("cota"), json.dumps({"agentes": []})])
def test_sem_plano_responde_pelo_modo_simples(mundo_indexado, orquestrador):
    caso, gerador, _, escopo = _responder(mundo_indexado, {"orquestrador": orquestrador})

    resposta = caso(USUARIO, "Por que o login usa JWT?", escopo)

    assert gerador.papeis == ["orquestrador", "simples"]
    assert resposta.texto == "Resposta do modo simples [1]." and resposta.fontes


def test_falha_de_todos_os_especialistas_responde_pelo_modo_simples(mundo_indexado):
    caso, gerador, _, escopo = _responder(
        mundo_indexado, {"codigo": RuntimeError("caiu"), "porque": RuntimeError("caiu")}
    )

    resposta = caso(USUARIO, "Por que o login usa JWT?", escopo)

    assert gerador.papeis[-1] == "simples" and resposta.fontes


def test_falha_de_um_especialista_tira_so_a_parte_dele(mundo_indexado):
    caso, gerador, _, escopo = _responder(mundo_indexado, {"codigo": RuntimeError("caiu")})

    resposta = caso(USUARIO, "Por que o login usa JWT?", escopo)

    assert 'agente="porque"' in gerador.conteudo("compositor")
    assert 'agente="codigo"' not in gerador.conteudo("compositor")
    assert not resposta.abstencao


def test_teto_baixo_entrega_as_partes_prontas(mundo_indexado):
    caso, gerador, _, escopo = _responder(mundo_indexado, teto=3)

    resposta = caso(USUARIO, "Por que o login usa JWT?", escopo)

    assert len(gerador.chamadas) == 3 and "compositor" not in gerador.papeis
    assert "**Código**" in resposta.texto and "**Decisões e histórico**" in resposta.texto
    assert resposta.fontes and not resposta.abstencao


def test_teto_minimo_se_abstem(mundo_indexado):
    caso, gerador, _, escopo = _responder(mundo_indexado, teto=1)

    resposta = caso(USUARIO, "Por que o login usa JWT?", escopo)

    assert gerador.papeis == ["orquestrador"]
    assert resposta.abstencao and resposta.fontes == []
    assert resposta.texto.startswith(ABERTURA_SEM_EVIDENCIA)


def test_nunca_passa_do_teto_mesmo_com_tudo_acionado(mundo_indexado):
    respostas = {
        "orquestrador": plano("codigo", "porque", "autoria", "documentacao", historico=True),
        "verificador": json.dumps({
            "situacao": "corrigida", "resposta": "c [1]", "problemas": ["x"],
            "revalidar": {"agente": "codigo", "subpergunta": "login jwt"},
        }),
        "revalidacao": "ajustada [1]",
    }
    caso, gerador, _, escopo = _responder(mundo_indexado, respostas)
    agora = fakes.RelogioFalso().agora()
    historico = [
        Mensagem(PapelMensagem.USUARIO, "Fale do login", agora),
        Mensagem(PapelMensagem.ASSISTENTE, "O login...", agora),
    ]

    resposta = caso(USUARIO, "E por que JWT?", escopo, historico=historico)

    assert len(gerador.chamadas) == TETO_CHAMADAS == 9
    assert gerador.papeis[0] == "reescrita" and gerador.papeis[-1] == "revalidacao"
    assert resposta.texto == "ajustada [1]"


def _cadeia(*pares):
    return [(g, f"prov:{m}") for g, m in pares]


def test_cada_papel_usa_a_cadeia_do_seu_papel(mundo_indexado):
    """SPEC-042: a escolha é por papel; o papel sem cadeia usa o modelo do perfil."""
    leve, medio, forte = (GeradorDosPapeis(RESPOSTAS) for _ in range(3))
    modelos = {
        PapelAgente.ORQUESTRADOR: _cadeia((leve, "l")),
        PapelAgente.CODIGO: _cadeia((medio, "m")),
        PapelAgente.PORQUE: _cadeia((medio, "m")),
        PapelAgente.COMPOSITOR: _cadeia((forte, "f")),
    }
    caso, padrao, _, escopo = _responder(mundo_indexado, modelos=modelos)

    caso(USUARIO, "Por que o login usa JWT?", escopo)

    assert padrao.papeis == ["verificador"]
    assert leve.papeis == ["orquestrador"]
    assert sorted(medio.papeis) == ["codigo", "porque"]
    assert forte.papeis == ["compositor"]


SOBRECARGA = ProvedorIndisponivel("prov respondeu 503 ao gerar com f")


def test_sobrecarga_passa_ao_proximo_da_cadeia_e_registra_quem_respondeu(mundo_indexado):
    caido = GeradorDosPapeis(RESPOSTAS | {"compositor": SOBRECARGA})
    reserva = GeradorDosPapeis(RESPOSTAS)
    modelos = {PapelAgente.COMPOSITOR: _cadeia((caido, "f"), (reserva, "r"))}
    caso, _, catalogo, escopo = _responder(mundo_indexado, modelos=modelos)

    resposta = caso(USUARIO, "Por que o login usa JWT?", escopo)

    assert reserva.papeis == ["compositor"] and resposta.fontes
    etapas = [(e.papel, e.modelo, e.situacao.value) for e in catalogo.consultas[-1].etapas]
    assert (PapelAgente.COMPOSITOR, "prov:f", "sobrecarga") in etapas
    assert (PapelAgente.COMPOSITOR, "prov:r", "ok") in etapas


@pytest.mark.parametrize("papel", ["orquestrador", "compositor", "verificador"])
def test_sem_fallback_a_sobrecarga_propaga_sem_trocar_de_modelo(mundo_indexado, papel):
    """Modo avaliação (RF19): nem o próximo da cadeia nem o modo simples por falha respondem."""
    caido = GeradorDosPapeis(RESPOSTAS | {papel: SOBRECARGA})
    reserva = GeradorDosPapeis(RESPOSTAS)
    modelos = {PapelAgente(papel): _cadeia((caido, "f"), (reserva, "r"))}
    caso, padrao, _, escopo = _responder(mundo_indexado, {papel: SOBRECARGA}, modelos=modelos, fallback=False)

    with pytest.raises(ProvedorIndisponivel):
        caso(USUARIO, "Por que o login usa JWT?", escopo)

    assert reserva.papeis == [] and "simples" not in padrao.papeis


def test_sem_fallback_especialistas_sobrecarregados_nao_caem_no_modo_simples(mundo_indexado):
    caso, gerador, _, escopo = _responder(
        mundo_indexado, {"codigo": SOBRECARGA, "porque": SOBRECARGA}, fallback=False
    )

    with pytest.raises(ProvedorIndisponivel):
        caso(USUARIO, "Por que o login usa JWT?", escopo)

    assert "simples" not in gerador.papeis


def test_instrucoes_de_todos_os_papeis_pedem_portugues(mundo_indexado):
    caso, gerador, _, escopo = _responder(mundo_indexado)

    caso(USUARIO, "Why does login use JWT?", escopo)

    for papel, (instrucoes, *_) in zip(gerador.papeis, gerador.chamadas, strict=True):
        if papel not in ("orquestrador", "verificador"):
            assert "português do Brasil" in instrucoes
    assert "português do Brasil" in INSTRUCOES_VERIFICADOR
    assert "em português" in INSTRUCOES_ORQUESTRADOR


def test_o_plano_nao_escolhe_repositorio(mundo_indexado):
    embedder, indice, catalogo, escopo = mundo_indexado
    outro = mundo.indexar(indice, embedder, [replace(c, repositorio=fakes.Repositorio("x", "y")) for c in mundo.TODOS], mundo.OUTRA)
    bruto = json.loads(plano("codigo"))
    bruto["repositorio"] = "x/y"
    caso, gerador, catalogo, _ = _responder(mundo_indexado, {"orquestrador": json.dumps(bruto)})

    caso(USUARIO, "Por que o login usa JWT?", escopo)

    assert all(t.chunk.repositorio == fakes.REPO for t in catalogo.consultas[-1].trechos)
    assert outro.colecao not in gerador.conteudo("codigo")


def test_registro_traz_modo_plano_veredito_chamadas_hash_marcas_e_etapas(mundo_indexado):
    caso, _, catalogo, escopo = _responder(mundo_indexado)

    caso(USUARIO, "Por que o login usa JWT?", escopo)

    consulta = catalogo.consultas[-1]
    assert consulta.modo == "multiagente"
    assert [a["agente"] for a in consulta.plano["agentes"]] == ["codigo", "porque"]
    assert consulta.veredito == "aprovada" and consulta.chamadas == 5
    assert consulta.instrucoes_hash and consulta.marcas_gerais == 1
    assert [e.papel for e in consulta.etapas][0] is PapelAgente.ORQUESTRADOR
    assert [e.papel for e in consulta.etapas][-2:] == [PapelAgente.COMPOSITOR, PapelAgente.VERIFICADOR]
    assert all(e.latencia_ms is not None and e.modelo == "gerador-falso" for e in consulta.etapas)


def test_registro_do_fallback_e_da_abstencao(mundo_indexado):
    caso, _, catalogo, escopo = _responder(mundo_indexado, {"orquestrador": "x"})
    caso(USUARIO, "Por que o login usa JWT?", escopo)
    assert catalogo.consultas[-1].modo == "simples-por-falha"
    assert catalogo.consultas[-1].plano is None

    caso, _, catalogo, escopo = _responder(mundo_indexado, limiar=0.0)
    caso(USUARIO, "O que é um serializer?", escopo)
    consulta = catalogo.consultas[-1]
    assert consulta.resposta.abstencao and consulta.veredito == "sem-verificacao"
    assert consulta.marcas_gerais == 1 and consulta.chamadas == 2


def test_erro_da_etapa_sai_mascarado_no_registro(mundo_indexado):
    caso, _, catalogo, escopo = _responder(
        mundo_indexado, {"codigo": RuntimeError("token ghp_abcdefghijklmnopqrstuvwxyz0123456789 recusado")}
    )

    caso(USUARIO, "Por que o login usa JWT?", escopo)

    [falha] = [e for e in catalogo.consultas[-1].etapas if e.erro]
    assert "ghp_abcdefghijklmnopqrstuvwxyz0123456789" not in falha.erro
