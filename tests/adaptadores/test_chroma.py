"""Adaptador Chroma num diretório temporário, sem rede."""

from dataclasses import replace

import pytest

from rag_fabrica.adaptadores.chroma import HNSW, IndiceChroma
from rag_fabrica.dominio import ClasseAtivo, TipoFonte
from tests import fakes


@pytest.fixture
def indice(tmp_path) -> IndiceChroma:
    return IndiceChroma(tmp_path / "chroma")


def test_grava_e_busca_por_distancia_cosseno(indice):
    chunks = [
        fakes.chunk("a.py", "banco"),
        fakes.chunk("README.md", "login", ClasseAtivo.DOCUMENTACAO),
    ]
    indice.substituir("repo-x__e__j", chunks, [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]])
    trechos = indice.buscar("repo-x__e__j", [0.0, 2.0, 0.0], k=2)
    assert [t.chunk for t in trechos] == [chunks[1], chunks[0]]
    assert trechos[0].distancia == pytest.approx(0.0, abs=1e-6)
    assert trechos[1].distancia == pytest.approx(1.0, abs=1e-6)
    assert trechos[0].chunk.classe is ClasseAtivo.DOCUMENTACAO


def test_substituir_recria_a_collection(indice):
    indice.substituir("col-1", [fakes.chunk("a.py", "a")], [[1.0, 0.0]])
    indice.substituir("col-1", [fakes.chunk("b.py", "b")], [[0.0, 1.0]])
    assert [t.chunk.caminho for t in indice.buscar("col-1", [1.0, 0.0], k=5)] == ["b.py"]


def test_collection_usa_cosseno_e_hnsw_fixo(indice):
    indice.substituir("col-1", [fakes.chunk("a.py", "a")], [[1.0, 0.0]])
    hnsw = indice.configuracao("col-1")["hnsw"]
    assert hnsw["space"] == "cosine"
    assert (hnsw["max_neighbors"], hnsw["ef_construction"], hnsw["ef_search"]) == (16, 100, 100)


def test_collection_inexistente_falha_com_mensagem(indice):
    with pytest.raises(LookupError, match="nao-existe"):
        indice.buscar("nao-existe", [1.0], k=1)


def test_tipo_de_fonte_vai_nos_metadados_e_volta_no_chunk(indice):
    issue = fakes.chunk("issues/12", "Issue #12: Login trava", ClasseAtivo.RACIOCINIO, TipoFonte.ISSUE)
    indice.substituir("col-1", [issue], [[1.0, 0.0]])
    [trecho] = indice.buscar("col-1", [1.0, 0.0], k=1)
    assert trecho.chunk == issue
    assert trecho.chunk.fonte().permalink() == "https://github.com/fabrica-ifc/portal/issues/12"


def test_configuracao_registra_so_o_hnsw(indice):
    indice.substituir("col-1", [fakes.chunk("a.py", "a")], [[1.0, 0.0]])
    configuracao = indice.configuracao("col-1")
    assert list(configuracao) == ["hnsw"]
    assert {k: configuracao["hnsw"][k] for k in HNSW} == HNSW


def test_ramos_blob_e_ramo_citado_vao_e_voltam_nos_metadados(indice, tmp_path):
    from dataclasses import replace

    arquivo = replace(
        fakes.chunk("src/app.py", "x = 1"), blob="abc123def4567890", ramos=("dev", "main"), ramo="main"
    )
    issue = fakes.chunk("issues/3", "Issue #3", ClasseAtivo.RACIOCINIO, TipoFonte.ISSUE)
    indice.substituir("repo-x__e__j", [arquivo, issue], [[1.0, 0.0], [0.0, 1.0]])

    trechos = indice.buscar("repo-x__e__j", [1.0, 0.0], k=2)
    assert [t.chunk for t in trechos] == [arquivo, issue]
    import chromadb

    colecao = chromadb.PersistentClient(path=str(tmp_path / "chroma")).get_collection(
        "repo-x__e__j", embedding_function=None
    )
    # a lista permite filtrar por ramo mais tarde, sem uma collection por ramo
    assert colecao.get(where={"ramos": {"$contains": "dev"}})["ids"] == [arquivo.id]


def test_remover_apaga_a_collection(indice):
    indice.substituir("col-1", [fakes.chunk("a.py", "a")], [[1.0, 0.0]])
    indice.remover("col-1")
    with pytest.raises(LookupError):
        indice.buscar("col-1", [1.0, 0.0], k=1)


def test_remover_collection_inexistente_nao_falha(indice):
    indice.remover("nunca-existiu")


def test_autores_vao_e_voltam_nos_metadados_e_lista_vazia_e_omitida(indice):
    from dataclasses import replace

    com = replace(fakes.chunk("src/app.py", "x = 1"), autores=("@ana", "@beto"))
    sem = fakes.chunk("b.py", "y = 2")
    indice.substituir("repo-y__e__j", [com, sem], [[1.0, 0.0], [0.0, 1.0]])
    trechos = indice.buscar("repo-y__e__j", [1.0, 0.0], k=2)
    assert [t.chunk.autores for t in trechos] == [("@ana", "@beto"), ()]


def test_documento_volta_sem_repositorio_e_com_a_parte(indice):
    documento = fakes.chunk_documento(7, "Ata da reunião", parte=3, classe=ClasseAtivo.REUNIOES)
    indice.gravar_documento("documentos__e__j", 7, [documento], [[1.0, 0.0]])
    [trecho] = indice.buscar("documentos__e__j", [1.0, 0.0], k=1)
    assert trecho.chunk == documento
    assert trecho.chunk.fonte().permalink() == "documento?id=7&parte=3"


def test_gravar_documento_troca_so_os_chunks_dele(indice):
    indice.gravar_documento("docs", 1, [fakes.chunk_documento(1, "velho")], [[1.0, 0.0]])
    indice.gravar_documento("docs", 2, [fakes.chunk_documento(2, "outro")], [[0.0, 1.0]])
    indice.gravar_documento("docs", 1, [fakes.chunk_documento(1, "novo")], [[1.0, 0.0]])
    textos = sorted(t.chunk.texto for t in indice.buscar("docs", [1.0, 0.0], k=10))
    assert textos == ["novo", "outro"]
    assert indice.configuracao("docs")["hnsw"]["space"] == "cosine"


def test_busca_filtra_pelos_documentos_do_projeto(indice):
    indice.gravar_documento("docs", 1, [fakes.chunk_documento(1, "um")], [[1.0, 0.0]])
    indice.gravar_documento("docs", 2, [fakes.chunk_documento(2, "dois")], [[1.0, 0.0]])
    assert [t.chunk.documento_id for t in indice.buscar("docs", [1.0, 0.0], k=5, documentos=[2])] == [2]
    assert indice.buscar("docs", [1.0, 0.0], k=5, documentos=[]) == []


def test_busca_filtra_pelos_tipos_de_fonte(indice):
    """A busca por classe de cada especialista (SPEC-039)."""
    codigo = fakes.chunk("a.py", "login")
    issue = fakes.chunk("issues/1", "login", ClasseAtivo.RACIOCINIO, TipoFonte.ISSUE)
    pr = fakes.chunk("pull/2", "login", ClasseAtivo.RACIOCINIO, TipoFonte.PR)
    indice.substituir("col-1", [codigo, issue, pr], [[1.0, 0.0], [0.9, 0.1], [0.0, 1.0]])
    achados = indice.buscar("col-1", [1.0, 0.0], k=5, tipos=[TipoFonte.ISSUE, TipoFonte.PR])
    assert [t.chunk for t in achados] == [issue, pr]
    assert [t.chunk for t in indice.buscar("col-1", [1.0, 0.0], k=5, tipos=[TipoFonte.CODIGO])] == [codigo]
    assert indice.buscar("col-1", [1.0, 0.0], k=5, tipos=[]) == []


def test_busca_combina_documentos_e_tipos(indice):
    indice.gravar_documento("docs", 1, [fakes.chunk_documento(1, "um")], [[1.0, 0.0]])
    indice.gravar_documento("docs", 2, [fakes.chunk_documento(2, "dois")], [[1.0, 0.0]])
    achados = indice.buscar("docs", [1.0, 0.0], k=5, documentos=[2], tipos=[TipoFonte.DOCUMENTO])
    assert [t.chunk.documento_id for t in achados] == [2]
    assert indice.buscar("docs", [1.0, 0.0], k=5, documentos=[1, 2], tipos=[TipoFonte.CODIGO]) == []


def test_por_tipo_le_todos_os_chunks_do_tipo_em_ordem_de_linha(indice):
    from dataclasses import replace

    linha = fakes.chunk("linha-do-tempo/2024-03/2024-08", "mar a ago", ClasseAtivo.RACIOCINIO, TipoFonte.LINHA_DO_TEMPO)
    depois = replace(linha, caminho="linha-do-tempo/2024-09/2025-01", linha_inicial=40, linha_final=60)
    indice.substituir("col-1", [depois, linha, fakes.chunk("a.py", "x")], [[1.0, 0.0]] * 3)
    assert indice.por_tipo("col-1", TipoFonte.LINHA_DO_TEMPO) == [linha, depois]


def test_remover_documento_tira_so_os_chunks_dele(indice):
    indice.gravar_documento("docs", 1, [fakes.chunk_documento(1, "um")], [[1.0, 0.0]])
    indice.gravar_documento("docs", 2, [fakes.chunk_documento(2, "dois")], [[1.0, 0.0]])
    indice.remover_documento("docs", 1)
    assert [t.chunk.documento_id for t in indice.buscar("docs", [1.0, 0.0], k=5)] == [2]
    indice.remover_documento("nao-existe", 1)  # sem collection, nada a remover


def test_versao_do_documento_volta_no_chunk(indice):
    from dataclasses import replace

    documento = replace(fakes.chunk_documento(1, "um"), documento_versao=2)
    indice.gravar_documento("docs", 1, [documento], [[1.0, 0.0]])
    assert indice.buscar("docs", [1.0, 0.0], k=1)[0].chunk == documento


def test_mapa_volta_do_metadado_com_o_link_da_arvore(indice):
    mapa = fakes.chunk("mapa", "Mapa do repositório fabrica-ifc/portal", ClasseAtivo.CODIGO, TipoFonte.MAPA)
    indice.substituir("col-1", [mapa], [[1.0, 0.0]])
    [trecho] = indice.buscar("col-1", [1.0, 0.0], k=1)
    assert trecho.chunk == mapa and trecho.chunk.tipo_fonte is TipoFonte.MAPA
    assert trecho.chunk.fonte().permalink() == "https://github.com/fabrica-ifc/portal/tree/sha1"
    assert trecho.chunk.fonte().rotulo() == "mapa do repositório"


def test_mapa_le_so_os_chunks_do_mapa_sem_vetor(indice):
    mapa = fakes.chunk("mapa", "Mapa do repositório fabrica-ifc/portal", ClasseAtivo.CODIGO, TipoFonte.MAPA)
    codigo = fakes.chunk("src/app.py", "x = 1")
    indice.substituir("col-1", [codigo, mapa], [[1.0, 0.0], [0.0, 1.0]])
    assert indice.mapa("col-1") == [mapa]
    indice.substituir("col-2", [codigo], [[1.0, 0.0]])
    assert indice.mapa("col-2") == []


def test_data_vai_e_volta_nos_metadados_e_vazia_e_omitida(indice):
    from dataclasses import replace

    pr = replace(fakes.chunk("pull/8", "PR #8", ClasseAtivo.RACIOCINIO, TipoFonte.PR), data="2024-05-15")
    arquivo = fakes.chunk("b.py", "y = 2")
    indice.substituir("repo-d__e__j", [pr, arquivo], [[1.0, 0.0], [0.0, 1.0]])
    trechos = indice.buscar("repo-d__e__j", [1.0, 0.0], k=2)
    assert [t.chunk.data for t in trechos] == ["2024-05-15", ""]
    assert trechos[0].chunk.fonte().rotulo() == "PR #8, 2024-05-15"
    metadados = indice._cliente.get_collection("repo-d__e__j").get(include=["metadatas"])["metadatas"]
    assert sorted("data" in m for m in metadados) == [False, True]


@pytest.fixture(params=["chroma", "falso"])
def qualquer_indice(request, tmp_path):
    """O filtro de ramo vale igual no Chroma e no índice falso dos testes (SPEC-044)."""
    return IndiceChroma(tmp_path / "chroma") if request.param == "chroma" else fakes.IndiceFalso()


def _com_ramos(chunk, *ramos):
    from dataclasses import replace

    return replace(chunk, ramos=ramos, blob="b-" + "-".join(ramos), ramo=ramos[0])


def test_busca_com_ramo_restringe_so_os_arquivos(qualquer_indice):
    nos_dois = _com_ramos(fakes.chunk("a.py", "login"), "main", "dev")
    so_main = _com_ramos(fakes.chunk("b.py", "login"), "main")
    doc_dev = _com_ramos(fakes.chunk("README.md", "login", ClasseAtivo.DOCUMENTACAO), "dev")
    issue = fakes.chunk("issues/1", "login", ClasseAtivo.RACIOCINIO, TipoFonte.ISSUE)
    mapa = fakes.chunk("mapa", "pastas", ClasseAtivo.CODIGO, TipoFonte.MAPA)
    chunks = [nos_dois, so_main, doc_dev, issue, mapa]
    qualquer_indice.substituir("col-1", chunks, [[1.0, 0.0], [0.99, 0.01], [0.9, 0.1], [0.8, 0.2], [0.7, 0.3]])
    achados = qualquer_indice.buscar("col-1", [1.0, 0.0], k=10, ramo="dev")
    assert [t.chunk for t in achados] == [nos_dois, doc_dev, issue, mapa]
    so_codigo = qualquer_indice.buscar("col-1", [1.0, 0.0], k=10, tipos=[TipoFonte.CODIGO], ramo="dev")
    assert [t.chunk for t in so_codigo] == [nos_dois]
    assert [t.chunk for t in qualquer_indice.buscar("col-1", [1.0, 0.0], k=10, ramo="feat/x")] == [issue, mapa]
    assert len(qualquer_indice.buscar("col-1", [1.0, 0.0], k=10)) == 5


def test_busca_com_ramo_combina_documentos(qualquer_indice):
    """Documento enviado não tem ramo: o filtro não o tira (RF04)."""
    qualquer_indice.gravar_documento("docs", 1, [fakes.chunk_documento(1, "um")], [[1.0, 0.0]])
    achados = qualquer_indice.buscar(
        "docs", [1.0, 0.0], k=5, documentos=[1], tipos=[TipoFonte.DOCUMENTO], ramo="dev"
    )
    assert [t.chunk.documento_id for t in achados] == [1]


def test_busca_com_ramo_tambem_filtra_commit_e_pr(qualquer_indice):
    """SPEC-043: commit e PR guardam os ramos; o de outro ramo sai, e o sem ramo também."""
    from dataclasses import replace

    commit_dev = replace(fakes.chunk("commit/a1", "login", ClasseAtivo.RACIOCINIO, TipoFonte.COMMIT), ramos=("dev",))
    commit_main = replace(fakes.chunk("commit/b2", "login", ClasseAtivo.RACIOCINIO, TipoFonte.COMMIT), ramos=("main",))
    pr_dev = replace(fakes.chunk("pull/3", "login", ClasseAtivo.RACIOCINIO, TipoFonte.PR), ramos=("feature/x", "dev"))
    pr_antigo = fakes.chunk("pull/4", "login", ClasseAtivo.RACIOCINIO, TipoFonte.PR)  # bruto sem ramo
    issue = fakes.chunk("issues/1", "login", ClasseAtivo.RACIOCINIO, TipoFonte.ISSUE)
    chunks = [commit_dev, commit_main, pr_dev, pr_antigo, issue]
    qualquer_indice.substituir("col-1", chunks, [[1.0, 0.0], [0.99, 0.01], [0.9, 0.1], [0.8, 0.2], [0.7, 0.3]])
    achados = qualquer_indice.buscar("col-1", [1.0, 0.0], k=10, ramo="dev")
    assert [t.chunk for t in achados] == [commit_dev, pr_dev, issue]


def test_busca_separa_os_arquivos_em_andamento(qualquer_indice):
    """SPEC-043: falso deixa os estáveis e os tipos sem ramo; verdadeiro, só os arquivos em andamento."""
    from dataclasses import replace

    estavel = _com_ramos(fakes.chunk("a.py", "login"), "main")
    andamento = replace(_com_ramos(fakes.chunk("b.py", "login"), "feature/x"), em_andamento=True)
    commit = replace(fakes.chunk("commit/a1", "login", ClasseAtivo.RACIOCINIO, TipoFonte.COMMIT), ramos=("feature/x",))
    issue = fakes.chunk("issues/1", "login", ClasseAtivo.RACIOCINIO, TipoFonte.ISSUE)
    chunks = [estavel, andamento, commit, issue]
    qualquer_indice.substituir("col-1", chunks, [[1.0, 0.0], [0.99, 0.01], [0.9, 0.1], [0.8, 0.2]])
    estaveis = qualquer_indice.buscar("col-1", [1.0, 0.0], k=10, em_andamento=False)
    assert [t.chunk for t in estaveis] == [estavel, commit, issue]
    so_andamento = qualquer_indice.buscar("col-1", [1.0, 0.0], k=10, em_andamento=True)
    assert [t.chunk for t in so_andamento] == [andamento]
    assert len(qualquer_indice.buscar("col-1", [1.0, 0.0], k=10)) == 4


def test_collection_sem_o_metadado_em_andamento_fica_toda_estavel(indice):
    """Anterior à SPEC-043: a busca estável traz tudo, e a em andamento, nada, até reindexar."""
    indice.substituir("col-antiga", [fakes.chunk("a.py", "login")], [[1.0, 0.0]])
    colecao = indice._cliente.get_collection("col-antiga")
    [id_] = colecao.get()["ids"]
    colecao.update(ids=[id_], metadatas=[{"em_andamento": None}])  # o Chroma apaga a chave com None
    assert "em_andamento" not in colecao.get(include=["metadatas"])["metadatas"][0]
    assert len(indice.buscar("col-antiga", [1.0, 0.0], k=5, em_andamento=False)) == 1
    assert indice.buscar("col-antiga", [1.0, 0.0], k=5, em_andamento=True) == []


def _todos_os_tipos():
    base = fakes.chunk("a.py", "codigo", ClasseAtivo.CODIGO)
    return [
        replace(base, blob="b1", ramos=("main", "dev"), ramo="main", em_andamento=True, autores=("ana",)),
        fakes.chunk("README.md", "doc", ClasseAtivo.DOCUMENTACAO),
        fakes.chunk("issues/12", "issue", ClasseAtivo.RACIOCINIO, TipoFonte.ISSUE),
        replace(fakes.chunk("prs/3", "pr", ClasseAtivo.RACIOCINIO, TipoFonte.PR), ramos=("main",), data="2026-03-01"),
        fakes.chunk("commits/abc", "commit", ClasseAtivo.RACIOCINIO, TipoFonte.COMMIT),
        fakes.chunk("autoria", "quem", ClasseAtivo.AUTORIA, TipoFonte.AUTORIA),
        fakes.chunk_documento(7, "manual"),
    ]


def test_chunks_devolve_o_que_foi_gravado_por_tipo_de_fonte(indice):
    chunks = _todos_os_tipos()
    indice.substituir("col-1", chunks, [[1.0, float(i)] for i in range(len(chunks))])
    assert sorted(indice.chunks("col-1"), key=lambda c: c.id) == sorted(chunks, key=lambda c: c.id)


def test_chunks_de_collection_inexistente_falha(indice):
    with pytest.raises(LookupError, match="nao-existe"):
        indice.chunks("nao-existe")


def test_aplicar_apaga_acrescenta_substitui_e_atualiza(indice):
    a = fakes.chunk("a.py", "a")
    b = fakes.chunk("b.py", "b")
    c = replace(fakes.chunk("c.py", "c"), ramos=("main", "dev"))
    d = fakes.chunk("d.py", "d")
    indice.substituir("col-1", [a, b, c, d], [[1, 0], [0, 1], [1, 1], [2, 1]])

    b2 = replace(b, texto="b novo")
    c2 = replace(c, ramos=())  # a chave `ramos` some, o vetor fica
    e = fakes.chunk("e.py", "e")
    from rag_fabrica.dominio import diferenca_do_indice

    diferenca = diferenca_do_indice(indice.chunks("col-1"), [a, b2, c2, e])
    assert diferenca.apagar == [d.id]
    indice.aplicar("col-1", diferenca, [[5, 0], [0, 6]])  # acrescentar e, substituir b (ordem da diferença)

    gravados = {x.id: x for x in indice.chunks("col-1")}
    assert set(gravados) == {a.id, b.id, c.id, e.id}
    assert gravados[b.id].texto == "b novo"
    assert gravados[c.id].ramos == ()
    # O vetor de `c` não mudou: a busca pelo vetor antigo ainda o acha em primeiro.
    assert indice.buscar("col-1", [1.0, 1.0], k=1)[0].chunk.id == c.id
    # Sem mudança, nada a aplicar.
    assert diferenca_do_indice(indice.chunks("col-1"), [a, b2, c2, e]).vazia


def test_aplicar_regrava_o_sha_mantendo_o_vetor(indice):
    from rag_fabrica.dominio import diferenca_do_indice

    a = fakes.chunk("a.py", "a")
    indice.substituir("col-1", [a], [[1.0, 0.0]])
    novo = replace(a, sha="sha2")
    diferenca = diferenca_do_indice(indice.chunks("col-1"), [novo])
    assert diferenca.sha_novo == [novo]
    indice.aplicar("col-1", diferenca, [])
    [gravado] = indice.chunks("col-1")
    assert gravado.sha == "sha2"
    assert indice.buscar("col-1", [1.0, 0.0], k=1)[0].distancia == pytest.approx(0.0, abs=1e-6)
