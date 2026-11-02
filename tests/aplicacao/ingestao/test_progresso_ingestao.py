"""O `Ingerir` avisa o progresso por etapa e por lote de embedding (SPEC-029)."""

from dataclasses import asdict

from rag_fabrica.aplicacao.ingestao.ingerir import Ingerir
from rag_fabrica.dominio import EtapaIngestao
from tests import fakes

# Cada arquivo vira um texto distinto: sete textos, em lotes de dois.
ARQUIVOS = {f"docs/nota_{i}.md": f"# Nota {i}\nConteúdo da nota {i}." for i in range(7)}


def _caso(lote_progresso=2):
    return Ingerir(
        coletor=fakes.ColetorFalso(ARQUIVOS, sha="abc123", ramos=fakes.RAMOS),
        embedder=fakes.EmbedderFalso(),
        indice=fakes.IndiceFalso(),
        catalogo=fakes.CatalogoFalso(),
        relogio=fakes.RelogioFalso(),
        historico=fakes.HistoricoFalso({}),
        rastreador=fakes.RastreadorFalso([]),
        lote_progresso=lote_progresso,
    )


def _ingerir_com_progresso(**kwargs):
    avisos = []
    caso = _caso(**kwargs)
    resultado = caso(fakes.REPO, progresso=avisos.append)
    return resultado, avisos, caso


def test_avisa_as_etapas_em_ordem():
    _, avisos, _ = _ingerir_com_progresso()
    etapas = list(dict.fromkeys(a.etapa for a in avisos))
    assert etapas == list(EtapaIngestao)


def test_avisa_depois_de_cada_lote_de_embedding():
    resultado, avisos, caso = _ingerir_com_progresso()
    embedding = [a for a in avisos if a.etapa is EtapaIngestao.EMBEDDING]
    total = resultado.textos_embeddados
    assert total == 7
    assert [a.textos_embeddados for a in embedding] == [0, 2, 4, 6, 7]
    assert {a.textos_total for a in embedding} == {total}
    assert caso._embedder.lotes == [2, 2, 2, 1]


def test_ramos_aparecem_depois_da_leitura_e_seguem_ate_o_fim():
    _, avisos, _ = _ingerir_com_progresso()
    antes = [a for a in avisos if a.etapa in (EtapaIngestao.DISCUSSOES, EtapaIngestao.RAMOS)]
    assert {a.ramos for a in antes} == {None}
    depois = [a for a in avisos if a.etapa not in (EtapaIngestao.DISCUSSOES, EtapaIngestao.RAMOS)]
    assert {a.ramos for a in depois} == {len(fakes.RAMOS)}


def test_indice_vem_com_todos_os_textos_embeddados():
    _, avisos, _ = _ingerir_com_progresso()
    assert avisos[-1].etapa is EtapaIngestao.INDICE
    assert avisos[-1].fracao == 1.0


def test_resultado_e_indice_iguais_com_e_sem_callback():
    com, _, caso_com = _ingerir_com_progresso()
    caso_sem = _caso()
    sem = caso_sem(fakes.REPO)
    assert com == sem
    assert caso_com._indice.colecoes == caso_sem._indice.colecoes


def test_progresso_nao_leva_texto_ingerido():
    """Só etapa e contagens (RF18)."""
    _, avisos, _ = _ingerir_com_progresso()
    for aviso in avisos:
        valores = asdict(aviso).values()
        assert all(v is None or isinstance(v, int) or isinstance(v, EtapaIngestao) for v in valores)
