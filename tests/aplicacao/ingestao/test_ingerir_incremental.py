"""A sincronização incremental: só o que mudou vai ao embedding (SPEC-015, RF03)."""

from datetime import UTC, datetime

from rag_fabrica.aplicacao.ingestao.execucao import resultado_da_ingestao
from rag_fabrica.aplicacao.ingestao.ingerir import Ingerir
from rag_fabrica.dominio import Ramo
from tests import fakes

ARQUIVOS = {
    "README.md": "# Portal\nO portal da fábrica.",
    "src/app.py": "def app():\n    return 1",
    "src/util.py": "def util():\n    return 2",
}


def _caso(coletor=None):
    return Ingerir(
        coletor=coletor or fakes.ColetorFalso(dict(ARQUIVOS), sha="sha-1"),
        embedder=fakes.EmbedderFalso(),
        indice=fakes.IndiceFalso(),
        catalogo=fakes.CatalogoFalso(),
        relogio=fakes.RelogioFalso(),
        **fakes.sem_a3(),
    )


def _textos_embeddados(caso) -> int:
    return sum(caso._embedder.lotes)


def _caminhos(caso, resultado) -> set[str]:
    return {c.caminho for c, _ in caso._indice.colecoes[resultado.indexado.colecao]}


def test_primeira_ingestao_nao_e_incremental():
    caso = _caso()
    resultado = caso(fakes.REPO)
    assert not resultado.incremental
    assert resultado.sha_anterior == ""
    assert _textos_embeddados(caso) == resultado.textos_embeddados > 0
    assert caso._indice.aplicacoes == []


def test_arquivo_alterado_reindexa_so_os_chunks_dele():
    caso = _caso()
    caso(fakes.REPO)
    antes = _textos_embeddados(caso)

    caso._coletor.arquivos["src/app.py"] = "def app():\n    return 42"
    caso._coletor.sha = "sha-2"
    resultado = caso(fakes.REPO)

    assert resultado.incremental
    assert resultado.sha_anterior == "sha-1"
    assert resultado.indexado.sha == "sha-2"
    assert _textos_embeddados(caso) - antes == resultado.textos_embeddados == 1
    assert (resultado.chunks_novos, resultado.chunks_removidos) == (1, 1)
    assert resultado.chunks_inalterados == 2
    [(colecao, diferenca)] = caso._indice.aplicacoes
    assert [c.caminho for c in diferenca.acrescentar] == ["src/app.py"]
    textos = {c.texto for c, _ in caso._indice.colecoes[colecao]}
    assert "def app():\n    return 42" in textos and "def app():\n    return 1" not in textos


def test_arquivo_removido_tem_os_chunks_apagados():
    caso = _caso()
    caso(fakes.REPO)
    antes = _textos_embeddados(caso)

    del caso._coletor.arquivos["src/util.py"]
    resultado = caso(fakes.REPO)

    assert _caminhos(caso, resultado) == {"README.md", "src/app.py"}
    assert resultado.chunks_removidos == 1 and resultado.chunks_novos == 0
    assert _textos_embeddados(caso) == antes


def test_arquivo_renomeado_apaga_o_antigo_e_acrescenta_o_novo():
    caso = _caso()
    caso(fakes.REPO)

    caso._coletor.arquivos["src/helpers.py"] = caso._coletor.arquivos.pop("src/util.py")
    resultado = caso(fakes.REPO)

    assert _caminhos(caso, resultado) == {"README.md", "src/app.py", "src/helpers.py"}
    assert (resultado.chunks_novos, resultado.chunks_removidos) == (1, 1)


def test_sem_mudanca_nao_chama_o_embedding_nem_escreve_no_indice():
    caso = _caso()
    caso(fakes.REPO)
    antes = _textos_embeddados(caso)
    lotes = list(caso._embedder.lotes)
    colecoes = {k: list(v) for k, v in caso._indice.colecoes.items()}

    resultado = caso(fakes.REPO)

    assert resultado.incremental and resultado.textos_embeddados == 0
    assert (resultado.chunks_novos, resultado.chunks_atualizados, resultado.chunks_removidos) == (0, 0, 0)
    assert resultado.chunks_inalterados == 3
    assert _textos_embeddados(caso) == antes and caso._embedder.lotes == lotes
    assert caso._indice.aplicacoes == []
    assert caso._indice.colecoes == colecoes
    assert resultado_da_ingestao(resultado)["sem_mudancas"] is True


def test_commit_que_nao_toca_o_indexado_atualiza_o_sha_sem_embedding():
    caso = _caso()
    caso(fakes.REPO)
    lotes = list(caso._embedder.lotes)

    caso._coletor.sha = "sha-2"  # outro commit; nenhum arquivo mudou
    resultado = caso(fakes.REPO)

    assert caso._embedder.lotes == lotes and resultado.textos_embeddados == 0
    assert resultado_da_ingestao(resultado)["sem_mudancas"] is True
    assert (resultado.chunks_atualizados, resultado.chunks_inalterados) == (0, 3)
    chunks = [c for c, _ in caso._indice.colecoes[resultado.indexado.colecao]]
    assert {c.sha for c in chunks} == {"sha-2"}


def test_reprocessar_refaz_a_collection_do_zero():
    caso = _caso()
    caso(fakes.REPO)
    antes = _textos_embeddados(caso)

    resultado = caso(fakes.REPO, reprocessar=True)

    assert not resultado.incremental
    assert _textos_embeddados(caso) - antes == resultado.textos_embeddados == 3
    assert caso._indice.aplicacoes == []


def test_outra_configuracao_do_embedder_cai_na_collection_nova():
    caso = _caso()
    caso(fakes.REPO)
    caso._indice.colecoes.clear()  # a collection desta configuração não existe
    resultado = caso(fakes.REPO)
    assert not resultado.incremental and resultado.textos_embeddados == 3


def test_resultado_do_job_traz_o_sha_e_as_contagens():
    caso = _caso()
    caso(fakes.REPO)
    caso._coletor.arquivos["src/app.py"] = "def app():\n    return 42"
    caso._coletor.sha = "sha-2"
    registro = resultado_da_ingestao(caso(fakes.REPO))
    assert registro["incremental"] is True
    assert registro["sha_anterior"] == "sha-1" and registro["sha"] == "sha-2"
    assert registro["chunks_novos"] == 1 and registro["chunks_removidos"] == 1
    assert registro["chunks_atualizados"] == 0 and registro["chunks_inalterados"] == 2
    assert registro["sem_mudancas"] is False


# Ramos (ADR-0027): um ramo novo entra se couber, e o que sai do conjunto é expurgado.
def _ramo(nome: str, dia: int, padrao: bool = False) -> Ramo:
    return Ramo(nome, datetime(2026, 3, dia, tzinfo=UTC), padrao, f"ponta-{nome}")


RAMOS = [_ramo("master", 1, padrao=True), _ramo("Dev", 2)] + [_ramo(f"feature/{i}", 10 + i) for i in range(5)]
POR_RAMO = {"master": {"README.md": "# Portal"}, "Dev": {"README.md": "# Portal"}} | {
    f"feature/{i}": {"README.md": "# Portal", f"src/f{i}.py": f"f = {i}"} for i in range(5)
}


def test_ramo_novo_entra_e_o_que_saiu_do_conjunto_e_expurgado():
    coletor = fakes.ColetorFalso(por_ramo=dict(POR_RAMO), ramos=list(RAMOS))
    caso = _caso(coletor)
    primeira = caso(fakes.REPO)
    assert {"src/f0.py", "src/f4.py"} <= _caminhos(caso, primeira)
    antes = _textos_embeddados(caso)

    # Entra o feature/novo (o mais recente); o feature/0, o mais antigo, sai do conjunto de 5.
    coletor.por_ramo = {n: a for n, a in POR_RAMO.items() if n != "feature/0"} | {
        "feature/novo": {"README.md": "# Portal", "src/n.py": "n = 1"}
    }
    coletor.ramos = [r for r in RAMOS if r.nome != "feature/0"] + [_ramo("feature/novo", 28)]
    segunda = caso(fakes.REPO)

    caminhos = _caminhos(caso, segunda)
    assert "src/n.py" in caminhos and "src/f0.py" not in caminhos
    assert segunda.ramos_entraram == ("feature/novo",)
    assert segunda.ramos_sairam == ("feature/0",)
    assert _textos_embeddados(caso) - antes == 1  # só o texto do src/n.py
    # O README mudou só de metadado (o ramo novo o contém): atualizado, sem embedding.
    assert segunda.chunks_atualizados == 1
    [readme] = [c for c, _ in caso._indice.colecoes[segunda.indexado.colecao] if c.caminho == "README.md"]
    assert "feature/novo" in readme.ramos and "feature/0" not in readme.ramos
