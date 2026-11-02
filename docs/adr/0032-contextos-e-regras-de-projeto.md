# ADR-0032: Organizar o núcleo em contextos e conferir as regras de projeto por teste

- **Status:** Proposto
- **Data:** 2026-11-02
- **Requisitos:** RNF01, RNF08
- **Origem:** [SPEC-034](../specs/ativas/034-revisao-arquitetura.md), pedida pelo humano; ajuste do `/revisar` de 2026-11-02

## Contexto

O ADR-0005 (Aceito) fixa as camadas de portas e adaptadores e o import-linter. Até a SPEC-034, o domínio e a aplicação eram pastas planas, com 19 e 30 módulos. Seis módulos passavam de 400 linhas, e havia dois ciclos no domínio disfarçados por `TYPE_CHECKING`. O multiagente importava auxiliares do modo simples. A árvore não dizia que capacidade do sistema cada módulo atende, e nada impedia a estrutura de voltar a crescer assim.

A SPEC-034 reorganizou o código sem mudar comportamento. As regras novas que ela deixa valem para todo código novo e são regra de arquitetura, por isso pedem um ADR (`AGENTS.md`, "Quando escrever o quê").

## Decisão

As camadas e os nomes delas continuam os do ADR-0005. Dentro delas valem três decisões:

1. **Contextos.** O domínio e a aplicação têm os mesmos seis contextos como pastas: `ingestao`, `resposta`, `chat`, `gestao`, `contas` e `perfil`. Na raiz ficam só `dominio/taxonomia.py`, que é o constructo do TCC, e os transversais `aplicacao/acesso.py` e `aplicacao/segredos.py`. A ordem entre os contextos é fixa (R16):
   - no domínio, `gestao` → `chat | perfil | contas` → `resposta` → `ingestao` → `taxonomia`;
   - na aplicação, `chat` → os demais, independentes entre si.

   A árvore de `tests/dominio/` e `tests/aplicacao/` espelha os contextos.
2. **Regras de projeto R1 a R17 e convenção de nomes N1 a N6**, como estão na tabela de [`visao-geral.md`](../arquitetura/visao-geral.md#regras-de-projeto-spec-034) e em `AGENTS.md`. Elas cobrem a direção das dependências, a independência entre adaptadores, a ausência de ciclos, os tamanhos (módulo até 400 linhas, classe até 200, função até 60), o `__init__` que só reexporta, o README e a docstring obrigatórios, o privado que não sai do módulo e o escopo de `utils` e `helpers`.
3. **Conferência automática.** Sete contratos novos do import-linter conferem as regras: ciclos entre irmãos, a ordem dos contextos no domínio e na aplicação, os adaptadores independentes e só importados pela composição, a interface e as CLIs sem portas, e o multiagente sem o modo simples, salvo o `fluxo`. Com eles, são 16 contratos. Cada contrato novo tem um teste de quebra em `tests/test_fronteiras.py`. O que o import-linter não alcança fica em `tests/arquitetura/`, só com `ast` e `pathlib`. As exceções ficam numa catraca (`tests/arquitetura/catraca.py`) que exige motivo, não aceita violação nova e falha quando uma exceção listada já não é necessária.

Quebrar uma dessas regras exige um ADR novo, como as do ADR-0005.

## Alternativas consideradas

- **Camadas em inglês** (`domain/`, `ports/`, `adapters/` ou `infra/`, `ui/`): cerca de 627 linhas de import em 183 arquivos e 10 documentos vivos. Os ADRs e o texto do TCC deixariam de bater com o código, e os caminhos misturariam dois idiomas (`domain/ingestao/`).
- **Módulos por funcionalidade** (`modulos/<contexto>/{domain, application, infra}`): as portas e os adaptadores (SQLite, Chroma) servem a todos os contextos, e quase tudo cairia num `shared/`. Muda a arquitetura do ADR-0005 e custa mais que as 12 h disponíveis.
- **Regras só escritas, sem teste:** a organização voltaria a se degradar sem aviso, que é o que levou à SPEC-034.

## Consequências

- Quem abre `src/rag_fabrica/` lê o sistema em três níveis: camada, contexto e módulo. Cada pasta tem um README com uma linha por módulo.
- Código novo precisa caber nas regras. Um módulo que cresce além do teto ou uma importação contra a ordem dos contextos quebra o `uv run pytest` ou o `uv run lint-imports`.
- Uma importação legítima contra a ordem dos contextos pede mudar o contrato e este ADR, não abrir uma exceção silenciosa.
- **Verificação:** `uv run lint-imports` (16 contratos), `uv run pytest tests/arquitetura -v` e `uv run python scripts/medir_arquitetura.py`. A medida antes e depois está em [`revisao-2026.md`](../arquitetura/revisao-2026.md).
