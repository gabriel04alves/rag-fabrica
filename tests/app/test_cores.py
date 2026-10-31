from rag_fabrica.app import interface, tabelas


def test_cores_por_situacao():
    assert interface.cor_da_situacao("ativo") == interface.COR_NO_INDICE
    assert interface.cor_da_situacao(tabelas.DISPONIVEL) == interface.COR_DISPONIVEL
    assert interface.cor_da_situacao(tabelas.FORA_DO_INDICE) == interface.COR_FORA
    assert interface.DISPONIVEL == tabelas.DISPONIVEL and interface.FORA_DO_INDICE == tabelas.FORA_DO_INDICE
