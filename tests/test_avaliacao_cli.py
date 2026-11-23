"""A CLI `rag-avaliacao` (SPEC-057)."""

from rag_fabrica.aplicacao.avaliacao.validacao import Validacao
from rag_fabrica.cli import avaliacao
from rag_fabrica.composicao import carregar_configuracao
from rag_fabrica.composicao.servicos_avaliacao import montar_validacao
from rag_fabrica.dominio.avaliacao import GoldenInvalido, Problema, ler_golden


def _golden():
    return ler_golden(['{"id": "p", "projeto": "P", "repositorios": ["o/r"], "categoria": "A5", "pergunta": "?", '
                       '"resposta_referencia": "r", "ativos_referencia": [{"tipo": "autoria", "repositorio": "o/r"}]}'])


def _cli(monkeypatch, resultado):
    def validar():
        if isinstance(resultado, Exception):
            raise resultado
        return resultado

    monkeypatch.setattr(avaliacao, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(avaliacao, "montar_validacao", lambda _: validar)


def test_validar_sem_problema_sai_com_zero(monkeypatch, capsys):
    _cli(monkeypatch, Validacao(_golden(), []))
    assert avaliacao.main(["validar"]) == 0
    saida = capsys.readouterr().out
    assert "1 perguntas" in saida and "A5 1" in saida and "confere" in saida


def test_validar_com_erro_sai_com_um_e_aviso_nao(monkeypatch, capsys):
    _cli(monkeypatch, Validacao(_golden(), [Problema("p", "issue 3 não está", grave=True)]))
    assert avaliacao.main(["validar"]) == 1
    assert "ERRO p: issue 3" in capsys.readouterr().out
    _cli(monkeypatch, Validacao(_golden(), [Problema("p", "arquivo x", grave=False)]))
    assert avaliacao.main(["validar"]) == 0
    assert "aviso p: arquivo x" in capsys.readouterr().out


def test_golden_fora_do_esquema_aponta_a_linha(monkeypatch, capsys):
    _cli(monkeypatch, GoldenInvalido(7, "categoria desconhecida"))
    assert avaliacao.main(["validar"]) == 1
    assert "linha 7" in capsys.readouterr().err


def test_monta_a_validacao_com_o_golden_do_env(tmp_path):
    golden = tmp_path / "g.jsonl"
    golden.write_text("", encoding="utf-8")
    env = tmp_path / ".env"
    env.write_text(f"GEMINI_API_KEY=x\nRAG_DIR_DADOS={tmp_path / 'dados'}\nRAG_GOLDEN={golden}\n", encoding="utf-8")
    config = carregar_configuracao(env)
    assert config.golden == golden
    validacao = montar_validacao(config)()
    assert validacao.perguntas == [] and validacao.valido
