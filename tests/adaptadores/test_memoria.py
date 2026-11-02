from rag_fabrica.adaptadores.sistema.memoria import memoria_do_processo_mb


def test_le_o_conjunto_residente_do_proc(tmp_path):
    status = tmp_path / "status"
    status.write_text("Name:\tpython\nVmRSS:\t 2150400 kB\nThreads:\t4\n")
    assert memoria_do_processo_mb(status) == 2100


def test_sem_proc_cai_para_o_pico_do_processo(tmp_path):
    assert memoria_do_processo_mb(tmp_path / "nao-existe") > 0
