# SPEC-001: Fatia vertical: scaffold, um repositório e uma pergunta com citação

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF06 (parcial), RF12, RF16 (parcial), RNF01, RNF05, RNF08
- **CBBs:** B2, Suporte
- **ADRs relacionados:** ADR-0001, ADR-0003, ADR-0005, ADR-0007, ADR-0008, ADR-0010, ADR-0011
- **Depende de:** `pendência: Escolhas assumidas` (ADRs 0007 a 0012), `pendência: Nome das classes da taxonomia`, `pendência: Repositórios privados`
- **Marco:** Fatia vertical (2026-10-18)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O projeto ganha estrutura de pacotes, lock, fronteiras checadas e CI. Uma pergunta feita no app sobre um repositório ingerido pelo worker volta com resposta que cita ao menos uma fonte clicável e gera uma linha em `consultas`: núcleo, adaptadores e entradas ligados de ponta a ponta.

## Fora do escopo

- Issues, PRs, mensagens de commit e filtro de segredos (SPEC-003).
- Inventário, projetos e fila de `jobs` disparada pela interface (SPEC-002); aqui a ingestão roda por um comando do worker.
- Histórico de conversa, reescrita da pergunta e abstenção (SPEC-007).
- Perfil versionado e campos completos de `consultas` (SPEC-006).
- Autoria (SPEC-008), Docker Compose (SPEC-009) e login (SPEC-014).

## Pronto quando

- [ ] `uv sync` instala o ambiente em Python 3.13, e Streamlit 1.59 ou superior, ChromaDB, o SDK do Gemini e o import-linter importam num teste (RNF08).
- [ ] `uv run lint-imports` passa, com contratos que proíbem o núcleo de importar Streamlit, Chroma e o SDK do Gemini e a interface de importar adaptadores (RNF01).
- [ ] O CI do GitHub Actions roda `uv run pytest` e `uv run lint-imports` em todo PR para `dev` e `main` e está verde neste PR.
- [ ] Só o módulo de composição lê o `.env`, garantido por teste ou contrato do import-linter (RNF05).
- [ ] Um comando do worker ingere o código e a documentação de um repositório, clonado com git, numa collection própria do Chroma, com chunks de até 2.048 tokens e a classe vinda do `Enum` da taxonomia no domínio.
- [ ] No app, uma pergunta sobre o repositório ingerido volta com resposta em português e ao menos uma fonte com link permanente do GitHub no SHA ingerido, com intervalo de linhas (RF12; passo manual descrito na Verificação).
- [ ] A pergunta gera uma linha em `consultas`, no SQLite em modo WAL, com a pergunta, os ativos recuperados e a latência (RF16, parcial).
- [ ] O `responder` é testado com portas falsas, sem rede.
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Scaffold com uv, `pyproject.toml` e pacotes do núcleo, dos adaptadores e das entradas
- [ ] Contratos do import-linter e workflow do GitHub Actions
- [ ] `Enum` da taxonomia no domínio e portas (índice, LLM, embeddings, coleta, repositórios)
- [ ] Adaptadores de git, Chroma, Gemini e SQLite
- [ ] Caso de uso `ingerir` e comando do worker
- [ ] Caso de uso `responder`, com citação e registro em `consultas`
- [ ] Página de chat mínima no Streamlit
- [ ] Composição que lê o `.env` e liga os adaptadores

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
