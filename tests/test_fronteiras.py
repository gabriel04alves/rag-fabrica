"""Fronteiras da arquitetura checadas pelo import-linter (RNF01)."""

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
LINT_IMPORTS = Path(sys.executable).with_name("lint-imports")


def _lint_imports(raiz_pacote: Path) -> subprocess.CompletedProcess:
    ambiente = {**os.environ, "PYTHONPATH": str(raiz_pacote)}
    return subprocess.run(
        [str(LINT_IMPORTS), "--config", str(RAIZ / "pyproject.toml"), "--no-cache"],
        cwd=raiz_pacote,
        env=ambiente,
        capture_output=True,
        text=True,
    )


def test_contratos_passam():
    resultado = _lint_imports(RAIZ / "src")
    assert resultado.returncode == 0, resultado.stdout


def test_dominio_importando_sdk_quebra_o_contrato(tmp_path):
    shutil.copytree(RAIZ / "src" / "rag_fabrica", tmp_path / "rag_fabrica")
    (tmp_path / "rag_fabrica" / "dominio" / "infrator.py").write_text("import chromadb\n")
    resultado = _lint_imports(tmp_path)
    assert resultado.returncode != 0
    assert "rag_fabrica.dominio.infrator -> chromadb" in resultado.stdout


def test_app_importando_adaptador_quebra_o_contrato(tmp_path):
    shutil.copytree(RAIZ / "src" / "rag_fabrica", tmp_path / "rag_fabrica")
    (tmp_path / "rag_fabrica" / "app" / "infrator.py").write_text(
        "import rag_fabrica.adaptadores\n"
    )
    resultado = _lint_imports(tmp_path)
    assert resultado.returncode != 0


def test_pagina_executando_trabalho_do_worker_quebra_o_contrato(tmp_path):
    shutil.copytree(RAIZ / "src" / "rag_fabrica", tmp_path / "rag_fabrica")
    (tmp_path / "rag_fabrica" / "app" / "app_pages" / "infratora.py").write_text(
        "from rag_fabrica.aplicacao.ingestao.ingerir import Ingerir\n"
    )
    resultado = _lint_imports(tmp_path)
    assert resultado.returncode != 0
    assert "rag_fabrica.app.app_pages.infratora -> rag_fabrica.aplicacao.ingestao.ingerir" in " ".join(resultado.stdout.split())


def test_pagina_importando_o_responder_quebra_o_contrato(tmp_path):
    """ADR-0016: a interface pergunta por `Perguntar`, que confere a permissão."""
    shutil.copytree(RAIZ / "src" / "rag_fabrica", tmp_path / "rag_fabrica")
    (tmp_path / "rag_fabrica" / "app" / "app_pages" / "infratora.py").write_text(
        "from rag_fabrica.aplicacao.resposta.responder import Responder\n"
    )
    resultado = _lint_imports(tmp_path)
    assert resultado.returncode != 0
    assert "rag_fabrica.app.app_pages.infratora -> rag_fabrica.aplicacao.resposta.responder" in " ".join(resultado.stdout.split())


@pytest.mark.parametrize("modulo", ["langgraph.graph", "crewai", "llama_index.core", "openai"])
def test_framework_de_agentes_no_nucleo_quebra_o_contrato(tmp_path, modulo):
    """ADR-0025: o modo multiagente é implementação própria, só com portas."""
    shutil.copytree(RAIZ / "src" / "rag_fabrica", tmp_path / "rag_fabrica")
    (tmp_path / "rag_fabrica" / "aplicacao" / "resposta" / "multiagente" / "infrator.py").write_text(f"import {modulo}\n")
    resultado = _lint_imports(tmp_path)
    assert resultado.returncode != 0
    assert "Modo multiagente sem framework de agentes" in resultado.stdout
    assert "BROKEN" in resultado.stdout


def test_nenhum_nome_de_modelo_ou_provedor_no_nucleo():
    """ADR-0021: provedor é adaptador, e modelo é configuração."""
    nucleo = [RAIZ / "src" / "rag_fabrica" / pasta for pasta in ("dominio", "portas", "aplicacao")]
    nomes = re.compile(r"\b(groq|ollama|llama|gemini-\d|gpt-|qwen|mistral)", re.IGNORECASE)
    achados = [p.name for pasta in nucleo for p in pasta.rglob("*.py") if nomes.search(p.read_text())]
    assert achados == []


def test_interface_nao_chama_o_responder_dos_servicos():
    """O campo `responder` dos serviços é da CLI de avaliação (RF19), não das páginas."""
    app = RAIZ / "src" / "rag_fabrica" / "app"
    chamam = [p.name for p in app.rglob("*.py") if re.search(r"\.responder\b", p.read_text())]
    assert chamam == []


def test_so_o_worker_escreve_o_progresso_do_job():
    """SPEC-029: fora da porta e do adaptador, só a execução do worker grava o progresso."""
    pacote = RAIZ / "src" / "rag_fabrica"
    definem = {pacote / "portas" / "fila.py", pacote / "adaptadores" / "sqlite" / "fila.py"}
    chamam = {
        caminho.relative_to(pacote).as_posix()
        for caminho in pacote.rglob("*.py")
        if caminho not in definem and "registrar_progresso" in caminho.read_text(encoding="utf-8")
    }
    assert chamam == {"aplicacao/ingestao/execucao.py"}


def test_so_o_worker_grava_documento_no_indice():
    """SPEC-016: fora da porta, dos adaptadores e do fake, só a indexação do worker grava documento."""
    pacote = RAIZ / "src" / "rag_fabrica"
    definem = {pacote / "portas" / "indice.py", pacote / "adaptadores" / "chroma.py"}
    chamam = {
        caminho.relative_to(pacote).as_posix()
        for caminho in pacote.rglob("*.py")
        if caminho not in definem
        and re.search(r"\.(gravar|remover)_documento\(", caminho.read_text(encoding="utf-8"))
    }
    assert chamam == {"aplicacao/ingestao/indexacao_documentos.py"}


def test_adaptador_importando_outro_quebra_independencia(tmp_path):
    """R3: até um import entre adaptadores da mesma camada é recusado."""
    shutil.copytree(RAIZ / "src" / "rag_fabrica", tmp_path / "rag_fabrica")
    (tmp_path / "rag_fabrica" / "adaptadores" / "infrator.py").write_text(
        "from rag_fabrica.adaptadores.sistema.relogio import RelogioSistema\n"
    )
    resultado = _lint_imports(tmp_path)
    assert resultado.returncode != 0
    assert "Adaptadores independentes (R3, SPEC-034) BROKEN" in resultado.stdout
    assert "rag_fabrica.adaptadores.infrator -> rag_fabrica.adaptadores.sistema.relogio" in resultado.stdout


def test_modulo_fora_da_composicao_importando_adaptador_quebra_protecao(tmp_path):
    """R2: módulo novo na raiz também não pode conhecer adaptador concreto."""
    shutil.copytree(RAIZ / "src" / "rag_fabrica", tmp_path / "rag_fabrica")
    (tmp_path / "rag_fabrica" / "infrator.py").write_text(
        "from rag_fabrica.adaptadores.sistema.relogio import RelogioSistema\n"
    )
    resultado = _lint_imports(tmp_path)
    assert resultado.returncode != 0
    assert "Adaptadores só pela composição (R2, SPEC-034) BROKEN" in resultado.stdout
    assert "rag_fabrica.infrator -> rag_fabrica.adaptadores.sistema.relogio" in resultado.stdout


def test_interface_ou_cli_importando_porta_quebra_contrato(tmp_path):
    """R4: entradas chamam casos de uso, sem depender diretamente das portas."""
    shutil.copytree(RAIZ / "src" / "rag_fabrica", tmp_path / "rag_fabrica")
    for pacote in ("app", "cli"):
        (tmp_path / "rag_fabrica" / pacote / "infrator.py").write_text(
            "from rag_fabrica.portas import Relogio\n"
        )
    resultado = _lint_imports(tmp_path)
    assert resultado.returncode != 0
    assert "Interface e CLIs sem portas (R4, SPEC-034) BROKEN" in resultado.stdout
    assert "rag_fabrica.app.infrator -> rag_fabrica.portas" in resultado.stdout
    assert "rag_fabrica.cli.infrator -> rag_fabrica.portas" in resultado.stdout


@pytest.mark.parametrize("pacote", ["dominio.gestao", "portas", "aplicacao", "adaptadores", "app"])
def test_ciclo_entre_irmaos_quebra_contrato(tmp_path, pacote):
    """R5: o contrato alcança as camadas e seus subpacotes."""
    shutil.copytree(RAIZ / "src" / "rag_fabrica", tmp_path / "rag_fabrica")
    pasta = tmp_path / "rag_fabrica" / Path(*pacote.split("."))
    (pasta / "infrator_a.py").write_text(f"from rag_fabrica.{pacote} import infrator_b\n")
    (pasta / "infrator_b.py").write_text(f"from rag_fabrica.{pacote} import infrator_a\n")
    resultado = _lint_imports(tmp_path)
    assert resultado.returncode != 0
    assert "Módulos irmãos sem ciclos (R5, SPEC-034) BROKEN" in resultado.stdout


@pytest.mark.parametrize("origem,destino", [
    ("ingestao", "resposta"), ("resposta", "chat"), ("chat", "perfil"),
    ("perfil", "contas"), ("contas", "chat"), ("contas", "gestao"),
])
def test_import_contrario_a_ordem_do_dominio_quebra_contrato(tmp_path, origem, destino):
    """R16: níveis inferiores não importam superiores, nem pares independentes."""
    shutil.copytree(RAIZ / "src" / "rag_fabrica", tmp_path / "rag_fabrica")
    (tmp_path / "rag_fabrica" / "dominio" / origem / "infrator.py").write_text(
        f"import rag_fabrica.dominio.{destino}\n"
    )
    resultado = _lint_imports(tmp_path)
    assert resultado.returncode != 0
    assert "Ordem dos contextos do domínio (R16, SPEC-034) BROKEN" in resultado.stdout


@pytest.mark.parametrize("origem,destino", [
    ("ingestao", "resposta"), ("resposta", "gestao"), ("gestao", "contas"),
    ("contas", "perfil"), ("perfil", "ingestao"), ("resposta", "chat"),
])
def test_import_contrario_a_ordem_da_aplicacao_quebra_contrato(tmp_path, origem, destino):
    """R16: o chat fica acima; os demais contextos não se importam entre si."""
    shutil.copytree(RAIZ / "src" / "rag_fabrica", tmp_path / "rag_fabrica")
    (tmp_path / "rag_fabrica" / "aplicacao" / origem / "infrator.py").write_text(
        f"import rag_fabrica.aplicacao.{destino}\n"
    )
    resultado = _lint_imports(tmp_path)
    assert resultado.returncode != 0
    assert "Ordem dos contextos da aplicação (R16, SPEC-034) BROKEN" in resultado.stdout


@pytest.mark.parametrize("pacote,modulo", [
    ("app", "rag_fabrica.aplicacao.ingestao.execucao"),
    ("cli", "rag_fabrica.aplicacao.ingestao.ingerir"),
    ("app", "rag_fabrica.aplicacao.resposta.simples"),
    ("cli", "rag_fabrica.aplicacao.resposta.responder"),
])
def test_entradas_importando_ingestao_ou_resposta_quebram_contrato(tmp_path, pacote, modulo):
    """R4: as entradas pedem trabalho longo pela fila e perguntam por `Perguntar`."""
    shutil.copytree(RAIZ / "src" / "rag_fabrica", tmp_path / "rag_fabrica")
    (tmp_path / "rag_fabrica" / pacote / "infrator.py").write_text(f"import {modulo}\n")
    resultado = _lint_imports(tmp_path)
    assert resultado.returncode != 0
    assert "BROKEN" in resultado.stdout
    assert f"rag_fabrica.{pacote}.infrator -> {modulo}" in " ".join(resultado.stdout.split())


@pytest.mark.parametrize("modulo", ["ferramentas", "orquestrador", "infrator"])
def test_multiagente_importando_o_modo_simples_quebra_contrato(tmp_path, modulo):
    """Os auxiliares comuns ficam em `recuperacao`, `saida` e `estrategia`; só o `fluxo` cai no simples."""
    shutil.copytree(RAIZ / "src" / "rag_fabrica", tmp_path / "rag_fabrica")
    alvo = tmp_path / "rag_fabrica" / "aplicacao" / "resposta" / "multiagente" / f"{modulo}.py"
    alvo.write_text(alvo.read_text() if alvo.exists() else "")
    with alvo.open("a") as arquivo:
        arquivo.write("\nfrom rag_fabrica.aplicacao.resposta.simples import EstrategiaSimples\n")
    resultado = _lint_imports(tmp_path)
    assert resultado.returncode != 0
    assert "Multiagente sem o modo simples, salvo o fluxo (SPEC-034) BROKEN" in resultado.stdout
    assert f"multiagente.{modulo} -> rag_fabrica.aplicacao.resposta.simples" in " ".join(resultado.stdout.split())


def test_avaliacao_que_monta_a_ingestao_quebra_o_contrato(tmp_path):
    """RF19: a avaliação só lê o índice; nem indiretamente chega à ingestão."""
    shutil.copytree(RAIZ / "src" / "rag_fabrica", tmp_path / "rag_fabrica")
    (tmp_path / "rag_fabrica" / "aplicacao" / "avaliacao" / "infratora.py").write_text(
        "from rag_fabrica.aplicacao.ingestao.ingerir import Ingerir\n"
    )
    resultado = _lint_imports(tmp_path)
    assert resultado.returncode != 0
    assert "A avaliação só lê o índice" in resultado.stdout


@pytest.mark.parametrize("modulo", ["ragas", "instructor", "langchain_core"])
def test_ragas_fora_do_adaptador_quebra_o_contrato(tmp_path, modulo):
    """ADR-0004 e ADR-0035: o RAGAS fica atrás da porta do juiz."""
    shutil.copytree(RAIZ / "src" / "rag_fabrica", tmp_path / "rag_fabrica")
    (tmp_path / "rag_fabrica" / "aplicacao" / "avaliacao" / "infratora.py").write_text(f"import {modulo}\n")
    resultado = _lint_imports(tmp_path)
    assert resultado.returncode != 0
    assert "RAGAS só no adaptador do juiz" in resultado.stdout
