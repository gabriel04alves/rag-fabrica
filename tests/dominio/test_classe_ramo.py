"""Classe de cada ramo e o conjunto que entra no índice (SPEC-043, ADR-0027)."""

from datetime import UTC, datetime

from rag_fabrica.dominio import LIMITE_EM_ANDAMENTO, ClasseRamo, Ramo, classificar_ramos, ramo_citavel


def _ramo(nome: str, dia: int, padrao: bool = False) -> Ramo:
    return Ramo(nome, datetime(2026, 3, dia, tzinfo=UTC), padrao, f"ponta-{nome}")


def _por_nome(ramos: list[Ramo]) -> dict[str, Ramo]:
    return {r.nome: r for r in ramos}


def test_master_e_dev_sao_principal_e_integracao_e_ficam_no_indice():
    ramos = [_ramo("master", 1, padrao=True), _ramo("Dev", 2)] + [_ramo(f"feature/{i}", 10 + i) for i in range(8)]
    classificados = _por_nome(classificar_ramos(ramos))
    assert classificados["master"].classe is ClasseRamo.PRINCIPAL
    assert classificados["Dev"].classe is ClasseRamo.INTEGRACAO
    assert classificados["master"].no_indice and classificados["Dev"].no_indice
    em_andamento = [r for r in classificados.values() if r.classe is ClasseRamo.EM_ANDAMENTO]
    assert len(em_andamento) == 8
    # Os 5 de commit mais recente: feature/3 a feature/7.
    assert {r.nome for r in em_andamento if r.no_indice} == {f"feature/{i}" for i in range(3, 8)}
    assert LIMITE_EM_ANDAMENTO == 5


def test_principal_e_integracao_antigos_nao_contam_no_limite():
    ramos = [_ramo("main", 1, padrao=True), _ramo("develop", 1)] + [_ramo(f"f{i}", 20) for i in range(5)]
    assert all(r.no_indice for r in classificar_ramos(ramos))


def test_padrao_com_nome_de_integracao_e_principal_e_main_tambem():
    # No fabricaNeeds, o padrão é `development`, e existe `main`.
    classificados = _por_nome(classificar_ramos([_ramo("development", 5, padrao=True), _ramo("main", 1)]))
    assert classificados["development"].classe is ClasseRamo.PRINCIPAL
    assert classificados["main"].classe is ClasseRamo.PRINCIPAL


def test_empate_na_data_decide_pelo_nome():
    ramos = [_ramo("main", 1, padrao=True)] + [_ramo(nome, 9) for nome in "fedcba"]
    fora = [r.nome for r in classificar_ramos(ramos) if not r.no_indice]
    assert fora == ["f"]


def test_citado_prefere_principal_depois_integracao_depois_o_mais_recente():
    ramos = classificar_ramos([_ramo("main", 1, padrao=True), _ramo("dev", 2), _ramo("feat/a", 20), _ramo("feat/b", 25)])
    assert ramo_citavel(("feat/b", "dev", "main"), ramos).nome == "main"
    assert ramo_citavel(("feat/b", "dev"), ramos).nome == "dev"
    assert ramo_citavel(("feat/a", "feat/b"), ramos).nome == "feat/b"


def test_citado_classifica_ramos_ainda_sem_classe():
    # Um `dev` antigo ganha de um ramo de feature mais recente.
    ramos = [_ramo("main", 1, padrao=True), _ramo("dev", 2), _ramo("feat/x", 20)]
    assert ramo_citavel(("feat/x", "dev"), ramos).nome == "dev"
