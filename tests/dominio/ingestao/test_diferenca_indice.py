"""A diferença entre o que o índice guarda e o que a ingestão montou (SPEC-015)."""

from dataclasses import replace

from rag_fabrica.dominio import Chunk, ClasseAtivo, Repositorio, TipoFonte, diferenca_do_indice

REPO = Repositorio("org", "repo")


def _chunk(caminho: str, texto: str = "texto", blob: str = "b1", **extra) -> Chunk:
    return Chunk(
        repositorio=REPO,
        caminho=caminho,
        classe=ClasseAtivo.CODIGO,
        sha="abc",
        linha_inicial=1,
        linha_final=3,
        texto=texto,
        hash_ativo="h",
        tipo_fonte=TipoFonte.CODIGO,
        blob=blob,
        **extra,
    )


def test_id_novo_entra_para_acrescentar():
    velho, novo = _chunk("a.py"), _chunk("b.py")
    d = diferenca_do_indice([velho], [velho, novo])
    assert d.acrescentar == [novo]
    assert d.inalterados == 1
    assert not d.substituir and not d.atualizar and not d.apagar


def test_id_igual_com_texto_diferente_e_substituido():
    velho = _chunk("a.py", "antes")
    novo = replace(velho, texto="depois")
    d = diferenca_do_indice([velho], [novo])
    assert d.substituir == [novo]
    assert not d.acrescentar and not d.atualizar


def test_so_metadado_diferente_atualiza_sem_embedding():
    velho = _chunk("a.py", ramos=("main",))
    novo = replace(velho, ramos=("main", "dev"), ramo="main")
    d = diferenca_do_indice([velho], [novo])
    assert d.atualizar == [novo]
    assert d.precisa_de_embedding == []


def test_id_que_sumiu_e_apagado():
    a, b = _chunk("a.py"), _chunk("b.py")
    d = diferenca_do_indice([a, b], [a])
    assert d.apagar == [b.id]


def test_arquivo_alterado_troca_o_blob_e_so_os_chunks_dele_mudam():
    intacto = _chunk("a.py")
    velho = _chunk("b.py", "v1", blob="b1")
    novo = _chunk("b.py", "v2", blob="b2")
    d = diferenca_do_indice([intacto, velho], [intacto, novo])
    assert d.acrescentar == [novo]
    assert d.apagar == [velho.id]
    assert d.inalterados == 1


def test_sem_mudanca_a_diferenca_e_vazia():
    chunks = [_chunk("a.py"), _chunk("b.py")]
    d = diferenca_do_indice(chunks, chunks)
    assert d.vazia
    assert d.inalterados == 2


def test_id_repetido_fica_com_o_primeiro():
    primeiro, repetido = _chunk("a.py", "um"), _chunk("a.py", "dois")
    d = diferenca_do_indice([], [primeiro, repetido])
    assert d.acrescentar == [primeiro]


def test_precisa_de_embedding_junta_acrescentar_e_substituir():
    velho = _chunk("a.py", "antes")
    mudado = replace(velho, texto="depois")
    novo = _chunk("b.py")
    d = diferenca_do_indice([velho], [mudado, novo])
    assert d.precisa_de_embedding == [novo, mudado] or d.precisa_de_embedding == [mudado, novo]


def test_sha_novo_sozinho_regrava_o_metadado_sem_contar_como_mudanca():
    velho = _chunk("a.py")
    novo = replace(velho, sha="outro-commit")
    d = diferenca_do_indice([velho], [novo])
    assert d.sha_novo == [novo] and d.regravar_metadado == [novo]
    assert d.inalterados == 1 and not d.atualizar and not d.precisa_de_embedding
    assert not d.vazia  # há o que regravar
