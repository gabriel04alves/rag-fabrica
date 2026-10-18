from rag_fabrica.aplicacao.prompt import montar_conteudo
from rag_fabrica.dominio import ClasseAtivo, TipoFonte, Trecho
from tests import fakes


def test_origem_do_trecho_usa_o_rotulo_da_fonte():
    trechos = [
        Trecho(fakes.chunk("src/app.py", "x = 1"), 0.1),
        Trecho(fakes.chunk("pull/7", "PR #7: Troca o banco", ClasseAtivo.RACIOCINIO, TipoFonte.PR), 0.2),
    ]
    conteudo = montar_conteudo("Por quê?", trechos)
    assert '<trecho n="1" origem="fabrica-ifc/portal · src/app.py, L1–L1" classe="codigo">' in conteudo
    assert '<trecho n="2" origem="fabrica-ifc/portal · PR #7" classe="raciocinio">' in conteudo
