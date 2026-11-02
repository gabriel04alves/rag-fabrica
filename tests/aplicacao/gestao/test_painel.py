from dataclasses import fields
from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from rag_fabrica.aplicacao.gestao.painel import PainelDeUso
from rag_fabrica.dominio import (
    AcessoNegado,
    ClasseAtivo,
    Consulta,
    ConsultaRegistrada,
    Feedback,
    OrigemAbstencao,
    Papel,
    Resposta,
    Trecho,
    Usuario,
    Voto,
)
from tests import fakes

ADMIN = Usuario("local", Papel.ADMIN)
FUSO = ZoneInfo("America/Sao_Paulo")
AGORA = fakes.RelogioFalso().agora()  # 2026-10-18 12:00 UTC, 09:00 em Araquari


def _consulta(pergunta="p", criada_em=AGORA, classes=(), abstencao=None, **campos):
    trechos = [Trecho(fakes.chunk(f"a{i}", "x", c), 0.1) for i, c in enumerate(classes)]
    resposta = None
    if abstencao is not None:
        resposta = Resposta("r", [], abstencao=abstencao, origem_abstencao=campos.pop("origem", None))
    return Consulta(
        pergunta=pergunta,
        repositorios=["fabrica-ifc/portal"],
        trechos=trechos,
        modelo="m",
        latencia_ms=campos.pop("latencia_ms", 100),
        criada_em=criada_em,
        resposta=resposta,
        **campos,
    )


def _painel(*consultas, dias=None, votos=None):
    """`votos`: {id da consulta, a partir de 1: (voto, comentário)}."""
    catalogo = fakes.CatalogoFalso()
    for consulta in consultas:
        catalogo.registrar_consulta(consulta)
    for consulta_id, (voto, comentario) in (votos or {}).items():
        catalogo.feedback[consulta_id] = Feedback(consulta_id, "p-1", voto, AGORA, comentario)
    return PainelDeUso(catalogo, fakes.RelogioFalso(), FUSO)(ADMIN, dias)


def test_usuario_comum_nao_ve_o_painel():
    caso = PainelDeUso(fakes.CatalogoFalso(), fakes.RelogioFalso(), FUSO)
    with pytest.raises(AcessoNegado):
        caso(Usuario("u", Papel.USUARIO), 30)


def test_numeros_do_periodo():
    painel = _painel(
        _consulta(abstencao=False, latencia_ms=100, tokens_entrada=10, tokens_saida=1),
        _consulta(abstencao=False, latencia_ms=300, tokens_entrada=30, tokens_saida=3),
        _consulta(abstencao=True, latencia_ms=200, tokens_entrada=20, tokens_saida=2),
        _consulta(erro="RuntimeError: cota", latencia_ms=9000),
        _consulta(latencia_ms=50),  # fatia vertical: abstenção desconhecida
    )

    assert (painel.total, painel.abstencoes, painel.erros) == (5, 1, 1)
    assert painel.taxa_abstencao == pytest.approx(1 / 3)
    assert painel.mediana_latencia_ms == 150  # sem a consulta com erro
    assert (painel.mediana_tokens_entrada, painel.mediana_tokens_saida) == (20, 2)


def test_painel_vazio():
    painel = _painel(dias=7)

    assert painel.total == 0
    assert painel.taxa_abstencao is None and painel.mediana_latencia_ms is None
    assert painel.por_dia == [(date(2026, 10, 12) + timedelta(days=i), 0) for i in range(7)]
    assert painel.por_classe == [(c, 0) for c in ClasseAtivo]


def test_periodo_conta_dias_locais_inteiros():
    """Últimos 7 dias: hoje e os 6 anteriores, da meia-noite de Araquari."""
    inicio = datetime(2026, 10, 12, 0, 0, tzinfo=FUSO)
    painel = _painel(
        _consulta("fora", inicio - timedelta(minutes=1)),
        _consulta("dentro", inicio),
        dias=7,
    )

    assert painel.total == 1


def test_por_dia_usa_o_fuso_local_e_preenche_os_dias_sem_consulta():
    painel = _painel(
        _consulta(criada_em=datetime(2026, 10, 16, 1, 0, tzinfo=UTC)),  # 22 h do dia 15 em Araquari
        _consulta(criada_em=datetime(2026, 10, 18, 11, 0, tzinfo=UTC)),
        _consulta(criada_em=datetime(2026, 10, 18, 12, 0, tzinfo=UTC)),
    )

    assert painel.por_dia == [
        (date(2026, 10, 15), 1),
        (date(2026, 10, 16), 0),
        (date(2026, 10, 17), 0),
        (date(2026, 10, 18), 2),
    ]


def test_por_projeto_agrupa_pelo_id_com_o_nome_mais_recente():
    painel = _painel(
        _consulta(criada_em=AGORA - timedelta(hours=2), projeto_id=1, projeto="Portal"),
        _consulta(criada_em=AGORA - timedelta(hours=1), projeto_id=1, projeto="Portal Novo"),
        _consulta(projeto_id=2, projeto="Needs"),
        _consulta(),
    )

    assert painel.por_projeto == [("Portal Novo", 2), ("Needs", 1), ("Sem projeto", 1)]


def test_por_classe_conta_cada_consulta_uma_vez_por_classe():
    painel = _painel(
        _consulta(classes=[ClasseAtivo.CODIGO, ClasseAtivo.CODIGO, ClasseAtivo.RACIOCINIO]),
        _consulta(classes=[ClasseAtivo.CODIGO]),
    )

    assert dict(painel.por_classe) == {
        ClasseAtivo.CODIGO: 2,
        ClasseAtivo.DOCUMENTACAO: 0,
        ClasseAtivo.RACIOCINIO: 1,
        ClasseAtivo.REUNIOES: 0,
        ClasseAtivo.AUTORIA: 0,
    }


def test_sem_resposta_lista_as_abstencoes_da_mais_recente_no_fuso_local():
    painel = _painel(
        _consulta(criada_em=AGORA - timedelta(days=1), abstencao=True, origem=OrigemAbstencao.LIMIAR, projeto="Antigo"),
        _consulta(abstencao=False, projeto="Respondida"),
        _consulta(erro="x", projeto="Com erro"),
        _consulta(criada_em=AGORA, abstencao=True, origem=OrigemAbstencao.MODELO, projeto="Portal"),
    )

    assert [c.projeto for c in painel.sem_resposta] == ["Portal", "Antigo"]
    nova = painel.sem_resposta[0]
    assert nova.origem_abstencao is OrigemAbstencao.MODELO and nova.projeto == "Portal"
    assert nova.criada_em == AGORA and nova.criada_em.tzinfo == FUSO


def test_o_painel_nao_carrega_o_texto_da_pergunta():
    """Pedido do humano: o admin não vê o conteúdo da pergunta, e com ele nenhum e-mail
    (RNF04) nem segredo digitado (RF18). O texto nem sai do banco."""
    token = "ghp_" + "a" * 36
    painel = _painel(_consulta(f"O fulano.silva@ifc.edu.br usou {token} no deploy?", abstencao=True))

    assert "pergunta" not in {f.name for f in fields(ConsultaRegistrada)}
    assert "fulano" not in repr(painel) and token not in repr(painel)


def test_avaliacoes_do_periodo():
    painel = _painel(
        _consulta(abstencao=False),
        _consulta(abstencao=False),
        _consulta(abstencao=True),
        _consulta(abstencao=False),
        _consulta(abstencao=False, criada_em=AGORA - timedelta(days=40)),
        dias=30,
        votos={
            1: (Voto.POSITIVO, "Ajudou muito"),
            2: (Voto.POSITIVO, ""),
            3: (Voto.NEGATIVO, "Faltou a issue"),
            5: (Voto.NEGATIVO, "Fora do período"),
        },
    )

    assert (painel.avaliadas, painel.comentadas) == (3, 2)
    assert painel.taxa_positiva == pytest.approx(2 / 3)


def test_sem_avaliacoes_a_taxa_fica_vazia():
    painel = _painel(_consulta(abstencao=False))

    assert (painel.avaliadas, painel.comentadas, painel.taxa_positiva) == (0, 0, None)


def test_o_painel_nao_carrega_o_comentario_nem_quem_votou():
    """O admin vê os números do feedback, não o texto do comentário nem o pseudônimo (RNF04)."""
    painel = _painel(_consulta(abstencao=False), votos={1: (Voto.NEGATIVO, "O fulano errou o deploy")})

    nomes = {f.name for f in fields(ConsultaRegistrada)}
    assert "comentario" not in nomes and "usuario" not in nomes
    assert "fulano" not in repr(painel) and "p-1" not in repr(painel)
