"""Ramos no índice: principal e integração sempre, 5 em andamento e expurgo (SPEC-043, ADR-0027)."""

from datetime import UTC, datetime

import pytest

from rag_fabrica.aplicacao.ingestao.execucao import resultado_da_ingestao
from rag_fabrica.aplicacao.ingestao.ingerir import Ingerir
from rag_fabrica.dominio import ClasseRamo, Ramo, TipoFonte
from tests import fakes


def _ramo(nome: str, dia: int, padrao: bool = False) -> Ramo:
    return Ramo(nome, datetime(2026, 3, dia, tzinfo=UTC), padrao, f"ponta-{nome}")


# `master` e `Dev` antigos e 8 ramos de feature, do mais velho (feature/0) ao mais novo.
RAMOS = [_ramo("master", 1, padrao=True), _ramo("Dev", 2)] + [_ramo(f"feature/{i}", 10 + i) for i in range(8)]
POR_RAMO = {"master": {"README.md": "# Portal"}, "Dev": {"README.md": "# Portal", "src/dev.py": "d = 1"}} | {
    f"feature/{i}": {"README.md": "# Portal", f"src/f{i}.py": f"f = {i}"} for i in range(8)
}


def _ingerir(por_ramo=POR_RAMO, ramos=RAMOS, indice=None, catalogo=None):
    return Ingerir(
        coletor=fakes.ColetorFalso(por_ramo=por_ramo, ramos=ramos),
        embedder=fakes.EmbedderFalso(),
        indice=indice or fakes.IndiceFalso(),
        catalogo=catalogo or fakes.CatalogoFalso(),
        relogio=fakes.RelogioFalso(),
        **fakes.sem_a3(),
    )


def _segunda_rodada():
    """Dois ramos novos empurram o feature/3 para fora, e o feature/7 foi apagado no remoto."""
    novos = {"feature/novo": {"README.md": "# Portal", "src/n.py": "n = 1"}, "feature/outro": {"src/o.py": "o = 1"}}
    ramos = [r for r in RAMOS if r.nome != "feature/7"] + [_ramo("feature/novo", 28), _ramo("feature/outro", 27)]
    return {n: a for n, a in POR_RAMO.items() if n != "feature/7"} | novos, ramos


def _chunks(caso, resultado):
    return [c for c, _ in caso._indice.colecoes[resultado.indexado.colecao]]


def test_catalogo_traz_todos_os_ramos_com_classe_e_no_indice():
    resultado = _ingerir()(fakes.REPO)
    ramos = {r.nome: r for r in resultado.indexado.ramos}
    assert len(ramos) == 10
    assert ramos["master"].classe is ClasseRamo.PRINCIPAL and ramos["Dev"].classe is ClasseRamo.INTEGRACAO
    assert {n for n, r in ramos.items() if not r.no_indice} == {"feature/0", "feature/1", "feature/2"}


def test_so_os_arquivos_dos_ramos_do_indice_entram():
    caso = _ingerir()
    chunks = _chunks(caso, caso(fakes.REPO))
    caminhos = {c.caminho for c in chunks}
    assert {"README.md", "src/dev.py"} | {f"src/f{i}.py" for i in range(3, 8)} <= caminhos
    assert not caminhos & {"src/f0.py", "src/f1.py", "src/f2.py"}
    # O README segue em todos os ramos do índice, e só neles.
    [readme] = [c for c in chunks if c.caminho == "README.md"]
    assert set(readme.ramos) == {"master", "Dev"} | {f"feature/{i}" for i in range(3, 8)}
    assert readme.ramo == "master"


def test_arquivo_so_em_andamento_e_marcado():
    caso = _ingerir()
    chunks = {c.caminho: c for c in _chunks(caso, caso(fakes.REPO))}
    assert chunks["src/f7.py"].em_andamento
    assert not chunks["src/dev.py"].em_andamento and not chunks["README.md"].em_andamento


def test_registro_traz_ramos_que_entraram_e_sairam():
    catalogo = fakes.CatalogoFalso()
    primeira = _ingerir(catalogo=catalogo)(fakes.REPO)
    assert set(primeira.ramos_entraram) == {"master", "Dev"} | {f"feature/{i}" for i in range(3, 8)}
    assert primeira.ramos_sairam == ()

    segunda = _ingerir(*_segunda_rodada(), catalogo=catalogo)(fakes.REPO)
    assert segunda.ramos_entraram == ("feature/novo", "feature/outro")
    assert set(segunda.ramos_sairam) == {"feature/3", "feature/7"}

    registro = resultado_da_ingestao(segunda)
    # `ramos` continua com as pontas, como antes da SPEC-043.
    assert registro["ramos"]["feature/novo"] == "ponta-feature/novo"
    assert registro["classe_dos_ramos"]["feature/novo"] == "em_andamento"
    assert registro["classe_dos_ramos"]["Dev"] == "integracao"
    assert registro["ramos_fora_do_indice"] == ["feature/0", "feature/1", "feature/2", "feature/3"]
    assert registro["ramos_entraram"] == ["feature/novo", "feature/outro"]
    assert sorted(registro["ramos_sairam"]) == ["feature/3", "feature/7"]


def test_captura_sem_ramos_fica_inteira():
    caso = Ingerir(
        coletor=fakes.ColetorFalso({"README.md": "# Portal"}),
        embedder=fakes.EmbedderFalso(),
        indice=fakes.IndiceFalso(),
        catalogo=fakes.CatalogoFalso(),
        relogio=fakes.RelogioFalso(),
        **fakes.sem_a3(),
    )
    assert [c.caminho for c in _chunks(caso, caso(fakes.REPO))] == ["README.md"]


@pytest.mark.filterwarnings("ignore::DeprecationWarning")
def test_expurgo_no_chroma_real(tmp_path):
    from rag_fabrica.adaptadores.chroma import IndiceChroma

    indice = IndiceChroma(tmp_path / "chroma")
    catalogo = fakes.CatalogoFalso()
    primeira = _ingerir(indice=indice, catalogo=catalogo)(fakes.REPO)
    colecao = primeira.indexado.colecao
    caminhos = {c.caminho for c in indice.por_tipo(colecao, TipoFonte.CODIGO)}
    assert "src/f3.py" in caminhos and "src/f7.py" in caminhos

    _ingerir(*_segunda_rodada(), indice=indice, catalogo=catalogo)(fakes.REPO)
    codigo = {c.caminho: c for c in indice.por_tipo(colecao, TipoFonte.CODIGO)}
    # Saíram o que só estava no feature/3 (empurrado) e no feature/7 (apagado).
    assert "src/f3.py" not in codigo and "src/f7.py" not in codigo
    assert codigo["src/n.py"].em_andamento
    [readme] = indice.por_tipo(colecao, TipoFonte.DOC)
    assert "feature/3" not in readme.ramos and "feature/novo" in readme.ramos
    assert not readme.em_andamento


def test_estimar_conta_os_textos_que_a_regra_poupa():
    caso = _ingerir()
    estimativa = caso.estimar(fakes.REPO, atualizar=False)
    assert (estimativa.ramos, estimativa.ramos_no_indice) == (10, 7)
    # Saem src/f0.py, src/f1.py e src/f2.py: 3 textos a menos.
    assert estimativa.textos_todos_os_ramos - estimativa.textos_a_embeddar == 3
    assert caso._embedder.lotes == [] and caso._coletor.atualizacoes == [False]
