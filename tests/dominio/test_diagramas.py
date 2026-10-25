"""Diagramas mermaid nas respostas: separação do texto e conferência (RF07)."""

import pytest

from rag_fabrica.dominio import Segmento, diagrama_valido, separar_diagramas

FLUXO = 'flowchart LR\n    A["Login"] --> B["Token"]\n    B --> C{"Válido?"}\n'

RESPOSTA = f"O login segue três etapas [1].\n\n```mermaid\n{FLUXO}```\n\nDepois, o token expira [2].\n"


def test_texto_sem_diagrama_e_um_segmento_so():
    assert separar_diagramas("Sem diagrama [1].") == [
        Segmento("Sem diagrama [1].", "Sem diagrama [1].")
    ]


def test_separa_texto_e_diagrama_na_ordem():
    segmentos = separar_diagramas(RESPOSTA)
    assert [s.diagrama for s in segmentos] == [False, True, False]
    assert segmentos[0].texto == "O login segue três etapas [1].\n\n"
    assert segmentos[1].texto == FLUXO
    assert segmentos[1].valido
    assert segmentos[2].texto == "\nDepois, o token expira [2].\n"


def test_os_segmentos_juntos_refazem_a_resposta():
    # O texto guardado é o que veio; a separação é só para desenhar e citar.
    assert "".join(s.bruto for s in separar_diagramas(RESPOSTA)) == RESPOSTA


def test_dois_diagramas():
    texto = f"```mermaid\n{FLUXO}```\nentre\n```mermaid\nsequenceDiagram\n  A->>B: oi\n```"
    segmentos = separar_diagramas(texto)
    assert [s.diagrama for s in segmentos] == [True, False, True]
    assert all(s.valido for s in segmentos if s.diagrama)


def test_bloco_de_outra_linguagem_nao_e_diagrama():
    texto = "```python\nprint('[1]')\n```"
    assert [s.diagrama for s in separar_diagramas(texto)] == [False]


def test_bloco_sem_fechamento_e_diagrama_invalido_ate_o_fim():
    texto = f"Veja:\n```mermaid\n{FLUXO}"
    segmentos = separar_diagramas(texto)
    assert [s.diagrama for s in segmentos] == [False, True]
    assert segmentos[1].texto == FLUXO
    assert not segmentos[1].valido
    assert "".join(s.bruto for s in segmentos) == texto


@pytest.mark.parametrize(
    "codigo",
    [
        FLUXO,
        "graph TD\n  A --> B\n",
        "sequenceDiagram\n  participant A\n  A->>B: pede (com dados)\n  B-->>A: responde\n",
        "classDiagram\n  class Projeto {\n    +nome()\n  }\n",
        "stateDiagram-v2\n  [*] --> Aberto\n  Aberto --> [*]\n",
        "erDiagram\n  PROJETO ||--o{ REPOSITORIO : tem\n  REPOSITORIO }|..|{ RAMO : contem\n",
        'flowchart TB\n  A[("Banco")] --> B(["Fila"])\n  B --> C[["Worker"]]\n',
        "%% comentário\nflowchart LR\n  A --> B\n",
        # Saída real do Gemini na pergunta "Desenhe um diagrama do projeto".
        'flowchart TD\n  subgraph Frontend["Frontend (Vue.js / Vite)"]\n'
        '    UI["Interface (Vuetify)"]\n  end\n  subgraph Servidor["Servidor"]\n'
        '    S["server/charts/"]\n  end\n  UI --> S\n',
    ],
)
def test_diagrama_valido(codigo):
    assert diagrama_valido(codigo)


@pytest.mark.parametrize(
    "codigo",
    [
        "",
        "pie\n  title X\n",
        "flowchart\n  A --> B\n",
        "A --> B\n",
        'flowchart LR\n  A["Login --> B\n',
        "flowchart LR\n  A[Login --> B\n",
        "flowchart LR\n  A(Login] --> B\n",
        "flowchart LR\n  A[Login (OAuth)] --> B\n",
        'flowchart LR\n  A --> B\n  click A "https://exemplo.com"\n',
        "%%{init: {'theme': 'dark'}}%%\nflowchart LR\n  A --> B\n",
        "flowchart LR\n" + "  A --> B\n" * 60,
    ],
    ids=[
        "vazio",
        "tipo-desconhecido",
        "sem-direcao",
        "sem-cabecalho",
        "aspas-abertas",
        "colchete-aberto",
        "fechamento-trocado",
        "parentese-solto-no-rotulo",
        "click",
        "init",
        "longo-demais",
    ],
)
def test_diagrama_invalido(codigo):
    assert not diagrama_valido(codigo)


def test_diagrama_invalido_na_resposta_vem_marcado():
    segmentos = separar_diagramas("```mermaid\nflowchart LR\n  A[Login --> B\n```")
    assert segmentos[0].diagrama and not segmentos[0].valido
