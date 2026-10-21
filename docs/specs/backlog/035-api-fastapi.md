# SPEC-035: Núcleo exposto por FastAPI, com o Streamlit como consumidor

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** Bônus (mais uma entrada do núcleo); toca RNF01, RNF05, RNF07, RF11
- **CBBs:** B2, Suporte
- **ADRs relacionados:** ADR-0001, ADR-0002, ADR-0005, ADR-0012
- **Depende de:** SPEC-032, SPEC-034, `pendência: ADR-0024`
- **Marco:** Bônus
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Os casos de uso do núcleo (responder, catálogo, conversas e admin) ficam disponíveis por uma API FastAPI, e o app Streamlit passa a consumi-la por HTTP em vez de chamar a composição no mesmo processo. É um extra que só entra se sobrar tempo, por último no roadmap (decisão do humano em 2026-10-21).

## Fora do escopo

- Outro cliente além do Streamlit (front-end web, app móvel).
- Mudar o comportamento do RAG, o esquema ou o worker: o worker continua escrevendo no Chroma e consumindo a fila `jobs`.
- A exposição via MCP (SPEC-021), que pode reaproveitar a API depois.
- Hospedagem pública e HTTPS além do que a SPEC-014 já descreve.

## Pronto quando

- [ ] A API só chama casos de uso; FastAPI fica num adaptador de entrada, e o núcleo não importa FastAPI (RNF01, `uv run lint-imports`).
- [ ] O app Streamlit chama a API por um cliente HTTP e não importa mais a composição nem os casos de uso diretamente (contrato do import-linter).
- [ ] A API confere quem chama: o app repassa a identidade do login, e o papel continua conferido no núcleo, em cada caso de uso de admin (RF11, teste com o `TestClient`).
- [ ] Segredos e e-mails não saem pelas respostas da API (RNF05, RNF04, teste).
- [ ] O chat responde com citação, abstenção e autoria iguais às de antes, pelos testes existentes da interface (teste).
- [ ] O Compose sobe API, app e worker com um comando (RNF07, passo manual).
- [ ] A CLI de avaliação continua chamando o mesmo `responder` (RF19, teste).
- [ ] `uv run lint-imports` passa (RNF01) e os testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] ADR-0024 aceito (API como entrada do núcleo, autenticação entre app e API)
- [ ] Rotas FastAPI sobre os casos de uso
- [ ] Cliente HTTP no app e troca das chamadas
- [ ] Contratos do import-linter
- [ ] Serviço `api` no Compose
- [ ] `visao-geral.md`, AGENTS.md (comandos) e README

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- O ADR-0024 é escrito no `/plano` desta spec. Ele decide como o login do Streamlit (`st.login`, ADR-0002) chega à API e se a API fica só na rede interna do Compose.
- Com a API, o modelo de embedding (SPEC-032) passa a ser carregado só na API e no worker, não no app.
- Se o tempo não der, a spec sai do roadmap como `Abandonada (sem tempo)`.
