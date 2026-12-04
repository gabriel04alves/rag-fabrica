"""`ValidarGolden` com índice, catálogo e golden falsos (SPEC-057, RF08)."""

import json
from dataclasses import replace
from datetime import UTC, datetime

from rag_fabrica.aplicacao.avaliacao.validacao import ValidarGolden
from rag_fabrica.dominio import ClasseAtivo, RepositorioIndexado, TipoFonte
from tests import fakes

NOME = fakes.REPO.nome_completo


class ArmazemFalso:
    def __init__(self, linhas):
        self.linhas = linhas

    def linhas_do_golden(self):
        return list(self.linhas)


def _indexado(indice):
    chunks = [
        replace(fakes.chunk("src/a.py", "x"), ramos=("main",)),
        fakes.chunk("commit/0e192b6aa", "m", ClasseAtivo.RACIOCINIO, TipoFonte.COMMIT),
    ]
    indice.substituir("col", chunks, [[0.0]] * len(chunks))
    catalogo = fakes.CatalogoFalso()
    catalogo.registrar_repositorio(
        RepositorioIndexado(fakes.REPO, "sha", "col", {}, datetime(2026, 11, 1, tzinfo=UTC), fakes.RAMOS)
    )
    return catalogo


def _linha(ativos, id_="p-1"):
    return json.dumps({
        "id": id_, "projeto": "P", "repositorios": [NOME], "categoria": "A1", "pergunta": "?",
        "resposta_referencia": "r", "ativos_referencia": ativos,
    })


def test_golden_que_confere_e_valido():
    indice = fakes.IndiceFalso()
    ativos = [{"tipo": "arquivo", "repositorio": NOME, "caminho": "src/a.py"},
              {"tipo": "commit", "repositorio": NOME, "sha": "0e192b6"}]
    validacao = ValidarGolden(ArmazemFalso([_linha(ativos)]), _indexado(indice), indice)()
    assert validacao.valido and len(validacao.perguntas) == 1 and validacao.problemas == []


def test_ativo_ausente_torna_invalido_e_o_indice_nao_e_escrito():
    indice = fakes.IndiceFalso()
    catalogo = _indexado(indice)
    antes = dict(indice.colecoes)
    linhas = [_linha([{"tipo": "issue", "repositorio": NOME, "numero": 3}])]
    validacao = ValidarGolden(ArmazemFalso(linhas), catalogo, indice, fakes.DocumentosFalsos())()
    assert not validacao.valido and "issue 3" in validacao.problemas[0].motivo
    assert indice.colecoes == antes and indice.aplicacoes == []
