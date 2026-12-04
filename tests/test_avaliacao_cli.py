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


def test_rodar_resume_e_sai_com_dois_na_pendencia(monkeypatch, capsys):
    from rag_fabrica.aplicacao.avaliacao.rodada import ResumoRodada
    from rag_fabrica.dominio.avaliacao import Configuracao, SituacaoRodada

    pedidos = []

    def rodar(rodada, configuracoes, versao, progresso):
        pedidos.append((rodada, configuracoes, versao))
        return ResumoRodada(rodada, 3, 0, "p-1 · base", 5, SituacaoRodada.EM_ANDAMENTO)

    monkeypatch.setattr(avaliacao, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(avaliacao, "montar_rodada", lambda _: rodar)
    assert avaliacao.main(["rodar", "--rodada", "r1", "--configuracoes", "base,cruzado"]) == 2
    assert pedidos == [("r1", (Configuracao.BASE, Configuracao.CRUZADO), None)]
    captura = capsys.readouterr()
    assert "3 respondidas" in captura.out and "--rodada r1" in captura.err


def test_rodar_concluida_sai_com_zero_e_nome_novo(monkeypatch, capsys):
    from rag_fabrica.aplicacao.avaliacao.rodada import ResumoRodada
    from rag_fabrica.dominio.avaliacao import SituacaoRodada

    nomes = []

    def rodar(rodada, configuracoes, versao, progresso):
        nomes.append(rodada)
        return ResumoRodada(rodada, 8, 0, None, 0, SituacaoRodada.CONCLUIDA)

    monkeypatch.setattr(avaliacao, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(avaliacao, "montar_rodada", lambda _: rodar)
    assert avaliacao.main(["rodar", "--versao-perfil", "3"]) == 0
    assert len(nomes[0]) == len("20261201-101500")


def test_rodar_recusada_sai_com_um(monkeypatch, capsys):
    from rag_fabrica.aplicacao.avaliacao.congelamento import RodadaRecusada

    def rodar(*_):
        raise RodadaRecusada("Há 1 job pendente")

    monkeypatch.setattr(avaliacao, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(avaliacao, "montar_rodada", lambda _: rodar)
    assert avaliacao.main(["rodar"]) == 1
    assert "1 job" in capsys.readouterr().err


def test_monta_a_rodada_sem_fallback_no_multiagente(tmp_path, monkeypatch):
    from rag_fabrica.composicao import factories
    from rag_fabrica.composicao.servicos_avaliacao import montar_rodada
    from rag_fabrica.dominio.resposta.agentes import ModoResposta
    from tests import fakes

    monkeypatch.setattr(factories, "embedder", lambda config: fakes.EmbedderFalso())
    env = tmp_path / ".env"
    env.write_text(
        f"GEMINI_API_KEY=x\nRAG_DIR_DADOS={tmp_path / 'dados'}\nRAG_SAL_PSEUDONIMO=sal\nMODO_MULTIAGENTE=off\n",
        encoding="utf-8",
    )
    rodada = montar_rodada(carregar_configuracao(env))
    responder = rodada._responder
    assert responder._modo is ModoResposta.MULTIAGENTE and responder._fallback is False


def test_rodada_exige_o_sal(tmp_path):
    import pytest

    from rag_fabrica.composicao import ConfiguracaoInvalida
    from rag_fabrica.composicao.servicos_avaliacao import montar_rodada

    env = tmp_path / ".env"
    env.write_text(f"GEMINI_API_KEY=x\nRAG_DIR_DADOS={tmp_path / 'dados'}\n", encoding="utf-8")
    with pytest.raises(ConfiguracaoInvalida, match="RAG_SAL_PSEUDONIMO"):
        montar_rodada(carregar_configuracao(env))


def test_rodar_estimar_nao_monta_a_rodada(monkeypatch, capsys):
    from rag_fabrica.aplicacao.avaliacao.estimativa import Estimativa
    from rag_fabrica.dominio.avaliacao import Configuracao

    def estimar(rodada, configuracoes, versao):
        return Estimativa(1, {Configuracao.BASE: 2}, {"groq:x": 2.0}, {"groq:x": 2}, 2.0, 2)

    monkeypatch.setattr(avaliacao, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(avaliacao, "montar_estimativa", lambda _: estimar)
    monkeypatch.setattr(avaliacao, "montar_rodada", lambda _: (_ for _ in ()).throw(AssertionError("carregou")))
    assert avaliacao.main(["rodar", "--estimar", "--configuracoes", "base"]) == 0
    saida = capsys.readouterr().out
    assert "base 2" in saida and "groq:x: 2 · 2" in saida


def test_relatorio_imprime_os_arquivos(monkeypatch, capsys):
    from rag_fabrica.aplicacao.avaliacao.relatorio import Relatorio

    monkeypatch.setattr(avaliacao, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(avaliacao, "montar_relatorio", lambda _: lambda rodada: Relatorio({}, "", (f"{rodada}/relatorio.md",)))
    assert avaliacao.main(["relatorio", "--rodada", "r1"]) == 0
    assert "r1/relatorio.md" in capsys.readouterr().out


def test_relatorio_de_rodada_inexistente(monkeypatch, capsys, tmp_path):
    env = tmp_path / ".env"
    env.write_text(f"GEMINI_API_KEY=x\nRAG_DIR_DADOS={tmp_path}\n", encoding="utf-8")
    monkeypatch.setattr(avaliacao, "carregar_configuracao", lambda: carregar_configuracao(env))
    assert avaliacao.main(["relatorio", "--rodada", "nada"]) == 1
    assert "não existe" in capsys.readouterr().err


def test_julgar_e_estimar(monkeypatch, capsys):
    from rag_fabrica.aplicacao.avaliacao.julgamento import EstimativaJulgamento, ResumoJulgamento

    class Julgar:
        def __call__(self, rodada, ao_julgar):
            return ResumoJulgamento("groq:j", 3, 1, 2, 0, "p · base · correcao_factual")

        def estimar(self, rodada):
            return EstimativaJulgamento("groq:j", {"fidelidade": 2, "correcao_factual": 1}, 8, 900)

    monkeypatch.setattr(avaliacao, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(avaliacao, "montar_julgamento", lambda _: Julgar())
    assert avaliacao.main(["julgar", "--rodada", "r1", "--estimar"]) == 0
    assert "8 chamadas" in capsys.readouterr().out
    assert avaliacao.main(["julgar", "--rodada", "r1"]) == 2
    assert "3 julgados" in capsys.readouterr().out


def test_julgar_recusa_o_juiz_da_rodada(monkeypatch, capsys):
    from rag_fabrica.aplicacao.avaliacao.julgamento import JuizRecusado

    def recusar(rodada, ao_julgar):
        raise JuizRecusado("O juiz groq:x é um modelo da versão 3 do perfil")

    monkeypatch.setattr(avaliacao, "carregar_configuracao", lambda: None)
    monkeypatch.setattr(avaliacao, "montar_julgamento", lambda _: recusar)
    assert avaliacao.main(["julgar", "--rodada", "r1"]) == 1
    assert "versão 3" in capsys.readouterr().err


def test_uso_le_a_copia_no_fuso_de_sao_paulo(monkeypatch, capsys, tmp_path):
    from rag_fabrica.adaptadores.sqlite import CatalogoSqlite

    banco = tmp_path / "copia.db"
    CatalogoSqlite(banco)
    assert avaliacao.main(["uso", "--banco", str(banco), "--desde", "2026-11-24", "--ate", "2026-11-30"]) == 0
    saida = capsys.readouterr().out
    assert "# Relatório de uso" in saida and "2026-11-24 00:00 a 2026-12-01 00:00" in saida
    assert avaliacao.main(["uso", "--banco", str(tmp_path / "nada.db"), "--desde", "2026-11-24",
                           "--ate", "2026-11-30"]) == 1
