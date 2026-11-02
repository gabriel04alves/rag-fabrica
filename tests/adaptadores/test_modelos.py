"""Os provedores de geração configurados, com um gerador por provedor (SPEC-026, ADR-0018)."""

import threading

import pytest

from rag_fabrica import portas
from rag_fabrica.adaptadores.provedores import ProvedoresConfigurados
from rag_fabrica.dominio import ProvedorGeracao
from tests.fakes import GeradorFalso


def _provedores(criados: list[str]):
    def fabrica(nome):
        def criar():
            criados.append(nome)
            return GeradorFalso("ok")

        return criar

    return ProvedoresConfigurados(
        [
            (ProvedorGeracao("p1", "P1_API_KEY", True), fabrica("p1")),
            (ProvedorGeracao("p2", "P2_API_KEY", False), fabrica("p2")),
            (ProvedorGeracao("local", None, True), fabrica("local")),
        ]
    )


def test_cumpre_a_porta():
    assert isinstance(_provedores([]), portas.ProvedoresGeracao)


def test_lista_os_provedores_com_a_variavel_e_se_ela_existe():
    assert _provedores([]).disponiveis() == [
        ProvedorGeracao("p1", "P1_API_KEY", True),
        ProvedorGeracao("p2", "P2_API_KEY", False),
        ProvedorGeracao("local", None, True),
    ]


def test_um_gerador_por_provedor_criado_na_primeira_vez():
    criados: list[str] = []
    provedores = _provedores(criados)
    assert criados == []
    a = provedores.modelo("p1:rapido")
    b = provedores.modelo("p1:forte")
    assert (a.modelo, a.identificador) == ("rapido", "p1:rapido")
    assert a.gerador is b.gerador
    assert provedores.modelo("local:m").gerador is not a.gerador
    assert criados == ["p1", "local"]


def test_criacao_concorrente_faz_um_gerador_so():
    criados: list[str] = []
    provedores = _provedores(criados)
    threads = [threading.Thread(target=provedores.modelo, args=("p1:m",)) for _ in range(8)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert criados == ["p1"]


def test_provedor_sem_chave_ou_desconhecido_e_recusado_sem_mostrar_valor():
    provedores = _provedores([])
    with pytest.raises(ValueError, match="P2_API_KEY"):
        provedores.modelo("p2:m")
    with pytest.raises(ValueError, match="desconhecido"):
        provedores.modelo("outro:m")
