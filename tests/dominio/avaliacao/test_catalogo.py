"""O catálogo do índice e a conferência do golden contra ele (SPEC-057, RF08)."""

import json
from dataclasses import replace
from datetime import UTC, datetime

from rag_fabrica.dominio import ClasseAtivo, Ramo, Repositorio, TipoFonte
from rag_fabrica.dominio.avaliacao import CatalogoIndice, CatalogoRepositorio, conferir_golden, ler_golden
from tests.fakes import chunk

NOME = "fabrica-ifc/portal"  # o repositório dos chunks falsos
RAMOS = [
    Ramo("main", datetime(2026, 3, 1, tzinfo=UTC), padrao=True),
    Ramo("feat-x", datetime(2026, 3, 2, tzinfo=UTC), no_indice=False),
]


def _chunks():
    arquivo = replace(chunk("src/models.py", "class User"), ramos=("main", "dev"))
    return [
        arquivo,
        chunk("issues/7", "issue", ClasseAtivo.RACIOCINIO, TipoFonte.ISSUE),
        chunk("pull/9", "pr", ClasseAtivo.RACIOCINIO, TipoFonte.PR),
        chunk("commit/0e192b6aa11", "msg", ClasseAtivo.RACIOCINIO, TipoFonte.COMMIT),
        chunk("linha-do-tempo/2024-05/2024-12", "t", ClasseAtivo.RACIOCINIO, TipoFonte.LINHA_DO_TEMPO),
        chunk("linha-do-tempo/2025-01/2025-06", "t", ClasseAtivo.RACIOCINIO, TipoFonte.LINHA_DO_TEMPO),
        chunk("autoria", "a", ClasseAtivo.AUTORIA, TipoFonte.AUTORIA),
        chunk("autoria/src/core", "a", ClasseAtivo.AUTORIA, TipoFonte.AUTORIA),
        chunk("mapa", "m", ClasseAtivo.CODIGO, TipoFonte.MAPA),
    ]


def catalogo() -> CatalogoIndice:
    repo = CatalogoRepositorio.de_chunks(NOME, _chunks(), RAMOS)
    return CatalogoIndice({NOME: repo}, documentos=frozenset({"Manual.pdf"}))


def pergunta(*ativos, **campos):
    base = {
        "id": "p-1", "projeto": "P", "repositorios": [NOME], "categoria": "A3", "pergunta": "?",
        "resposta_referencia": "r", "ativos_referencia": [{"repositorio": NOME, **a} for a in ativos],
    }
    return ler_golden([json.dumps(base | campos)])[0]


def test_monta_o_catalogo_dos_chunks():
    repo = catalogo().repositorios[NOME]
    assert repo.arquivos == {"src/models.py": frozenset({"main", "dev"})}
    assert repo.issues == {7} and repo.prs == {9} and repo.commits == {"0e192b6aa11"}
    assert repo.periodos == (("2024-05", "2024-12"), ("2025-01", "2025-06"))
    assert repo.autoria == {"", "src/core"} and repo.mapa
    assert repo.ramos == {"main": True, "feat-x": False}


def test_golden_coerente_nao_tem_problema():
    p = pergunta(
        {"tipo": "arquivo", "caminho": "src/models.py"},
        {"tipo": "issue", "numero": 7},
        {"tipo": "pr", "numero": 9},
        {"tipo": "commit", "sha": "0e192b6"},
        {"tipo": "linha-do-tempo", "inicio": "2024-08", "fim": "2025-03"},
        {"tipo": "autoria"},
        {"tipo": "autoria", "diretorio": "src/core"},
        {"tipo": "mapa"},
    )
    assert conferir_golden([p], catalogo()) == []


def test_aponta_cada_ativo_ausente():
    p = pergunta(
        {"tipo": "arquivo", "caminho": "src/outro.py"},
        {"tipo": "issue", "numero": 8},
        {"tipo": "pr", "numero": 1},
        {"tipo": "commit", "sha": "abcdef1"},
        {"tipo": "linha-do-tempo", "inicio": "2023-01", "fim": "2023-12"},
        {"tipo": "autoria", "diretorio": "src/ui"},
    )
    problemas = conferir_golden([p], catalogo())
    assert len(problemas) == 6 and all(x.grave and x.pergunta == "p-1" for x in problemas)
    motivos = " | ".join(x.motivo for x in problemas)
    for trecho in ("src/outro.py", "issue 8", "PR 1", "abcdef1", "2023-01", "src/ui"):
        assert trecho in motivos


def test_prefixo_ambiguo_e_repositorio_fora_do_indice():
    repo = CatalogoRepositorio.de_chunks(
        NOME, _chunks() + [chunk("commit/0e192b6ff", "m", ClasseAtivo.RACIOCINIO, TipoFonte.COMMIT)], RAMOS
    )
    [problema] = conferir_golden([pergunta({"tipo": "commit", "sha": "0e192b6"})], CatalogoIndice({NOME: repo}))
    assert "ambíguo" in problema.motivo or "casa com" in problema.motivo
    [problema] = conferir_golden([pergunta({"tipo": "mapa"})], CatalogoIndice({}))
    assert "fora do índice" in problema.motivo


def test_fora_do_indice_deixa_faltar_o_ativo_do_ramo():
    p = pergunta({"tipo": "arquivo", "caminho": "src/novo.py"}, ramo="feat-x", esperado="fora_do_indice")
    [aviso] = conferir_golden([p], catalogo())
    assert not aviso.grave and "src/novo.py" in aviso.motivo


def test_ramo_que_nao_existe_e_apontado():
    [problema] = conferir_golden([pergunta({"tipo": "mapa"}, ramo="nao-ha")], catalogo())
    assert problema.grave and "nao-ha" in problema.motivo


def test_documento_pelo_nome():
    base = {
        "id": "d", "projeto": "P", "repositorios": [NOME], "categoria": "A2", "pergunta": "?",
        "resposta_referencia": "r", "ativos_referencia": [{"tipo": "documento", "nome": "Ata.pdf"}],
    }
    [problema] = conferir_golden(ler_golden([json.dumps(base)]), catalogo())
    assert "Ata.pdf" in problema.motivo


def test_commits_por_repositorio():
    assert catalogo().commits() == {NOME: frozenset({"0e192b6aa11"})}
    assert Repositorio.de_nome_completo(NOME).nome_completo == NOME


def test_repositorio_ausente_aparece_uma_vez_e_sem_acusar_o_ramo():
    p = pergunta({"tipo": "mapa"}, {"tipo": "autoria"}, ramo="dev")
    [problema] = conferir_golden([p], CatalogoIndice({}))
    assert "fora do índice" in problema.motivo
