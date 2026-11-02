from rag_fabrica.app import components, formatters


def test_cores_por_situacao():
    assert components.cor_da_situacao("ativo") == components.COR_NO_INDICE
    assert components.cor_da_situacao(formatters.DISPONIVEL) == components.COR_DISPONIVEL
    assert components.cor_da_situacao(formatters.FORA_DO_INDICE) == components.COR_FORA
    assert components.DISPONIVEL == formatters.DISPONIVEL and components.FORA_DO_INDICE == formatters.FORA_DO_INDICE
