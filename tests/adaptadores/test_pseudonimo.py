"""Id pseudônimo do usuário no log (RNF04)."""

import pytest

from rag_fabrica import portas
from rag_fabrica.adaptadores.sistema.pseudonimo import PseudonimizadorHmac


def test_cumpre_a_porta():
    assert isinstance(PseudonimizadorHmac("sal"), portas.Pseudonimizador)


def test_mesmo_id_e_mesmo_sal_dao_o_mesmo_pseudonimo():
    assert PseudonimizadorHmac("sal").pseudonimo("ana@ifc.edu.br") == PseudonimizadorHmac("sal").pseudonimo(
        "ana@ifc.edu.br"
    )


def test_pseudonimo_nao_contem_o_id_e_muda_com_o_sal():
    pseudonimo = PseudonimizadorHmac("sal").pseudonimo("ana@ifc.edu.br")
    assert "ana" not in pseudonimo and "@" not in pseudonimo
    assert pseudonimo != PseudonimizadorHmac("outro").pseudonimo("ana@ifc.edu.br")
    assert pseudonimo != PseudonimizadorHmac("sal").pseudonimo("bia@ifc.edu.br")


def test_sal_vazio_e_recusado():
    with pytest.raises(ValueError):
        PseudonimizadorHmac("")


def test_repr_nao_mostra_o_sal():
    assert "segredo" not in repr(PseudonimizadorHmac("segredo"))
