from rag_fabrica.adaptadores.sistema.cpu import MedidorCpu, nucleos_disponiveis


def _medidor(tempos_cpu, instantes):
    cpu, relogio = iter(tempos_cpu), iter(instantes)
    return MedidorCpu(tempo_cpu=lambda: next(cpu), relogio=lambda: next(relogio))


def test_mede_o_uso_desde_a_leitura_anterior_em_porcentagem_de_um_nucleo():
    # Construção em t=0 com 0 s de CPU; 10 s depois, 19,5 s de CPU: quase 2 núcleos cheios.
    medidor = _medidor([0.0, 19.5, 21.5], [100.0, 110.0, 112.0])
    assert medidor() == 195
    assert medidor() == 100  # 2 s de CPU em 2 s: um núcleo


def test_sem_tempo_decorrido_nao_ha_medida():
    medidor = _medidor([0.0, 1.0], [5.0, 5.0])
    assert medidor() is None


def test_le_o_tempo_real_do_processo():
    uso = MedidorCpu()()
    assert uso is None or uso >= 0


def test_nucleos_disponiveis_ao_processo():
    assert nucleos_disponiveis() >= 1
