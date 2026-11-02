# SPEC-035: API FastAPI do núcleo e cliente de linha de comando para os alunos

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** Bônus (mais uma entrada do núcleo); toca RF06, RF11, RF12, RF16, RNF01, RNF04, RNF05, RNF07
- **CBBs (KM):** A4, B5
- **ADRs relacionados:** ADR-0002, ADR-0005, ADR-0012, ADR-0016
- **Depende de:** SPEC-034, `pendência: ADR-0024`
- **Marco:** Bônus
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Os alunos perguntam ao sistema pelo terminal: uma API FastAPI expõe os casos de uso de pergunta e de conversa, e um cliente de linha de comando a consome, com as mesmas citações, abstenções e permissões do chat. O Streamlit continua chamando a composição no mesmo processo. Reescrita no roadmap de 2026-10-30 (segundo): o objetivo do humano é a CLI para os alunos, e migrar o Streamlit para HTTP era a parte mais cara.

## Fora do escopo

- O Streamlit como cliente HTTP da API (trabalho futuro).
- Casos de uso de admin pela API: a CLI só pergunta e lista conversas e projetos permitidos.
- Mudar o comportamento do RAG, o esquema ou o worker.
- A exposição via MCP (SPEC-021, abandonada), que pode reaproveitar a API depois.
- Hospedagem pública e HTTPS além do que a SPEC-014 descreve.

## Pronto quando

- [ ] O ADR-0024 (Proposto) decide como a CLI se identifica (por exemplo, um token por usuário emitido pelo admin, guardado só como hash) e se a API fica atrás do mesmo proxy do app.
- [ ] A API só chama casos de uso; o FastAPI fica num adaptador de entrada, e o núcleo não o importa (RNF01, `uv run lint-imports`).
- [ ] Cada chamada é conferida no núcleo: usuário ativo, termo aceito e permissão do projeto (RF11, ADR-0016; teste com o `TestClient`).
- [ ] Uma pergunta pela CLI traz as mesmas fontes clicáveis, abstenção e autoria pelo handle do chat (RF12, RF13, RF14; teste).
- [ ] As consultas pela API ficam em `consultas` com o id pseudônimo e a entrada identificada (RF16, RNF04; teste).
- [ ] Segredos e e-mails não saem pelas respostas da API (RNF05, RNF04; teste).
- [ ] O Compose sobe a API ao lado do app e do worker com um comando, e a CLI do aluno se instala com um comando documentado no README (RNF07, passo manual).
- [ ] `uv run lint-imports` passa (RNF01) e os testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] ADR-0024 (identidade da CLI e exposição da API)
- [ ] Rotas FastAPI sobre os casos de uso de pergunta e conversa
- [ ] Cliente de linha de comando
- [ ] Contratos do import-linter
- [ ] Serviço `api` no Compose
- [ ] `visao-geral.md`, AGENTS.md (comandos) e README

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- O ADR-0024 é escrito no `/plano` desta spec.
- A API carrega o embedder, como o app e o worker: são três processos com o modelo (pendência "RAM do embedder local"; dados da SPEC-049). O `/plano` decide se a API roda no mesmo processo do app ou se o Compose sobe um serviço a mais.
- Custo estimado no roadmap de 2026-10-30 (segundo): cerca de 4 h, fora do orçamento do núcleo. Se não der tempo, sai como `Abandonada (sem tempo)`.
