"""Leitura de `consultas` para o painel de uso (SPEC-013)."""

import json
import sqlite3
from datetime import UTC, datetime, timedelta, timezone

import pytest

from rag_fabrica.adaptadores.sqlite import CatalogoSqlite, FeedbacksSqlite
from rag_fabrica.dominio import (
    ClasseAtivo,
    Consulta,
    ConsultaRegistrada,
    Feedback,
    OrigemAbstencao,
    Resposta,
    Trecho,
    Voto,
)
from rag_fabrica.dominio.resposta.agentes import Esforco, Etapa, PapelAgente, SituacaoEtapa
from tests import fakes

INSTANTE = datetime(2026, 10, 18, 12, 0, tzinfo=UTC)


@pytest.fixture
def catalogo(tmp_path):
    return CatalogoSqlite(tmp_path / "catalogo.db")


def _consulta(pergunta, criada_em=INSTANTE, **campos):
    return Consulta(
        pergunta=pergunta,
        repositorios=["fabrica-ifc/portal"],
        trechos=campos.pop("trechos", []),
        modelo="m",
        latencia_ms=campos.pop("latencia_ms", 100),
        criada_em=criada_em,
        **campos,
    )


def test_le_de_volta_o_que_registrar_consulta_gravou(catalogo):
    trechos = [
        Trecho(fakes.chunk("src/app.py", "x = 1"), 0.1),
        Trecho(fakes.chunk("src/b.py", "y = 2"), 0.2),
        Trecho(fakes.chunk("#12", "porque sim", ClasseAtivo.RACIOCINIO), 0.3),
    ]
    consultas = [
        _consulta(
            "Onde fica o login?",
            trechos=trechos,
            resposta=Resposta("Em app [1].", [trechos[0].chunk.fonte()]),
            projeto_id=1,
            projeto="Portal",
            tokens_entrada=120,
            tokens_saida=30,
        ),
        _consulta(
            "Quem fez o deploy?",
            criada_em=INSTANTE + timedelta(hours=1),
            resposta=Resposta("Não encontrei.", [], abstencao=True, origem_abstencao=OrigemAbstencao.MODELO),
        ),
        _consulta("Erro?", criada_em=INSTANTE + timedelta(hours=2), erro="RuntimeError: cota"),
    ]
    for consulta in consultas:
        catalogo.registrar_consulta(consulta)

    lidas = catalogo.listar_consultas(None)

    assert lidas == [fakes.registrada(c) for c in consultas]
    assert lidas[0].classes == frozenset({ClasseAtivo.CODIGO, ClasseAtivo.RACIOCINIO})


def test_filtra_pela_data_inicial_mesmo_em_outro_fuso(catalogo):
    catalogo.registrar_consulta(_consulta("antes", INSTANTE - timedelta(days=8), latencia_ms=1))
    catalogo.registrar_consulta(_consulta("depois", INSTANTE, latencia_ms=2))

    desde = (INSTANTE - timedelta(days=7)).astimezone(timezone(timedelta(hours=-3)))

    assert [c.latencia_ms for c in catalogo.listar_consultas(desde)] == [2]


def test_linha_da_fatia_vertical_vira_sem_projeto_e_abstencao_desconhecida(catalogo, tmp_path):
    with sqlite3.connect(tmp_path / "catalogo.db") as conexao:
        conexao.execute(
            "INSERT INTO consultas (criada_em, pergunta, escopo, ativos, modelo, latencia_ms)"
            " VALUES (?, 'antiga', '[\"fabrica-ifc/portal\"]', ?, 'm', 50)",
            (INSTANTE.isoformat(), '[{"repositorio": "fabrica-ifc/portal", "classe": "documentacao"}]'),
        )

    assert catalogo.listar_consultas(None) == [
        ConsultaRegistrada(
            criada_em=INSTANTE,
            escopo=("fabrica-ifc/portal",),
            latencia_ms=50,
            classes=frozenset({ClasseAtivo.DOCUMENTACAO}),
        )
    ]


def test_le_o_voto_e_se_ha_comentario_sem_o_texto(catalogo, tmp_path):
    feedbacks = FeedbacksSqlite(tmp_path / "catalogo.db")
    ids = [catalogo.registrar_consulta(_consulta(p, resposta=Resposta("r", []))) for p in ("a", "b", "c")]
    feedbacks.gravar(Feedback(ids[0], "p-1", Voto.POSITIVO, INSTANTE, "Ajudou"))
    feedbacks.gravar(Feedback(ids[1], "p-1", Voto.NEGATIVO, INSTANTE))

    lidas = catalogo.listar_consultas(None)

    assert [(c.voto, c.comentada) for c in lidas] == [(Voto.POSITIVO, True), (Voto.NEGATIVO, False), (None, False)]
    assert "Ajudou" not in repr(lidas)


def test_grava_o_embedder_a_revisao_e_a_dimensao(catalogo, tmp_path):
    """RNF03: a consulta diz que pesos geraram o vetor da pergunta (SPEC-032)."""
    catalogo.registrar_consulta(
        _consulta("a", embedder="embeddinggemma-2-768-914f7f8", embedder_revisao="914f7f89", embedder_dimensao=768)
    )
    catalogo.registrar_consulta(_consulta("b"))
    with sqlite3.connect(tmp_path / "catalogo.db") as conexao:
        linhas = conexao.execute(
            "SELECT embedder, embedder_revisao, embedder_dimensao FROM consultas ORDER BY id"
        ).fetchall()
    assert linhas == [("embeddinggemma-2-768-914f7f8", "914f7f89", 768), (None, None, None)]


def test_registra_o_modo_o_plano_e_as_etapas(catalogo, tmp_path):
    """Migração 018: o rastro do modo multiagente em `consultas` e `consultas_etapas` (SPEC-039)."""
    trecho = Trecho(fakes.chunk("src/app.py", "x = 1"), 0.1, "codigo")
    plano = {"agentes": [{"agente": "codigo", "subpergunta": "Onde?"}], "mapa": False, "historico": False, "risco": "nenhum"}
    etapas = [
        Etapa(1, PapelAgente.ORQUESTRADOR, Esforco.LEVE, "groq:leve", SituacaoEtapa.OK, 300, 50, 20),
        Etapa(2, PapelAgente.CODIGO, Esforco.MEDIO, "groq:medio", SituacaoEtapa.FALHA, 90, trechos=1, erro="RuntimeError: x"),
    ]
    consulta_id = catalogo.registrar_consulta(_consulta(
        "Onde?", trechos=[trecho], modo="multiagente", plano=plano, veredito="aprovada", chamadas=2,
        instrucoes_hash="abc123", marcas_gerais=1, etapas=etapas,
    ))

    with sqlite3.connect(tmp_path / "catalogo.db") as conexao:
        conexao.row_factory = sqlite3.Row
        linha = conexao.execute("SELECT * FROM consultas WHERE id = ?", (consulta_id,)).fetchone()
        gravadas = conexao.execute(
            "SELECT * FROM consultas_etapas WHERE consulta_id = ? ORDER BY ordem", (consulta_id,)
        ).fetchall()

    assert (linha["modo"], linha["veredito"], linha["chamadas"]) == ("multiagente", "aprovada", 2)
    assert (linha["instrucoes_hash"], linha["marcas_gerais"]) == ("abc123", 1)
    assert json.loads(linha["plano"]) == plano
    assert json.loads(linha["ativos"])[0]["agente"] == "codigo"
    assert [tuple(g)[1:] for g in gravadas] == [
        (1, "orquestrador", "leve", "groq:leve", "ok", 50, 20, 300, 0, None),
        (2, "codigo", "medio", "groq:medio", "falha", None, None, 90, 1, "RuntimeError: x"),
    ]


def test_consulta_do_modo_simples_fica_sem_plano_e_sem_agente(catalogo, tmp_path):
    consulta_id = catalogo.registrar_consulta(_consulta("Onde?", trechos=[Trecho(fakes.chunk("a.py", "x"), 0.1)]))

    with sqlite3.connect(tmp_path / "catalogo.db") as conexao:
        conexao.row_factory = sqlite3.Row
        linha = conexao.execute("SELECT plano, modo, ativos FROM consultas WHERE id = ?", (consulta_id,)).fetchone()

    assert linha["plano"] is None and linha["modo"] is None
    assert "agente" not in linha["ativos"]


def test_registra_o_ramo_pedido_e_a_situacao(catalogo, tmp_path):
    """Migração 019: o ramo que a pergunta nomeia e onde estava o conteúdo (SPEC-044)."""
    com_ramo = catalogo.registrar_consulta(_consulta("O que tem na dev?", ramo="dev", ramo_situacao="em_outro_ramo"))
    sem_ramo = catalogo.registrar_consulta(_consulta("Onde?"))

    with sqlite3.connect(tmp_path / "catalogo.db") as conexao:
        linhas = conexao.execute(
            "SELECT ramo, ramo_situacao FROM consultas WHERE id IN (?, ?) ORDER BY id", (com_ramo, sem_ramo)
        ).fetchall()
    assert linhas == [("dev", "em_outro_ramo"), (None, None)]


def test_origem_e_contexto_fixo_ficam_em_colunas_proprias_e_o_painel_le_so_o_chat(catalogo, tmp_path):
    import math

    from rag_fabrica.dominio import OrigemConsulta, TipoFonte

    mapa = Trecho(fakes.chunk("mapa", "Mapa", ClasseAtivo.CODIGO, TipoFonte.MAPA), math.nan)
    trecho = Trecho(fakes.chunk("src/app.py", "x = 1"), 0.1)
    catalogo.registrar_consulta(_consulta("chat", trechos=[trecho], contexto=[mapa]))
    avaliacao = catalogo.registrar_consulta(_consulta("rodada", origem=OrigemConsulta.AVALIACAO))
    with sqlite3.connect(tmp_path / "catalogo.db") as conexao:
        linhas = conexao.execute("SELECT origem, ativos, contexto FROM consultas ORDER BY id").fetchall()
    assert [l[0] for l in linhas] == ["chat", "avaliacao"]
    assert [a["caminho"] for a in json.loads(linhas[0][1])] == ["src/app.py"]
    [contexto] = json.loads(linhas[0][2])
    assert contexto["tipo_fonte"] == "mapa" and contexto["distancia"] is None and "texto" not in contexto
    assert linhas[1][2] is None and avaliacao == 2
    assert len(catalogo.listar_consultas(None)) == 1
    assert len(catalogo.listar_consultas(INSTANTE - timedelta(days=1))) == 1


def test_linha_gravada_sem_origem_fica_como_chat(catalogo, tmp_path):
    """A migração 025 dá `chat` às consultas antigas, que não tinham a coluna."""
    with sqlite3.connect(tmp_path / "catalogo.db") as conexao:
        conexao.execute(
            "INSERT INTO consultas (criada_em, pergunta, escopo, ativos, modelo, latencia_ms) "
            "VALUES (?, 'antiga', '[]', '[]', 'm', 1)",
            (INSTANTE.isoformat(),),
        )
        assert conexao.execute("SELECT origem, contexto FROM consultas").fetchone() == ("chat", None)
    assert len(catalogo.listar_consultas(None)) == 1
