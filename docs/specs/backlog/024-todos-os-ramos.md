# SPEC-024: Ingestão de todos os ramos: blobs deduplicados, ramo como metadado e SHA citável

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF12, RF15, RNF03, RF02 (parcial), RNF02
- **CBBs:** C1, C2
- **ADRs relacionados:** ADR-0017, ADR-0003, ADR-0009, ADR-0010, ADR-0011
- **Depende de:** SPEC-003, SPEC-002
- **Marco:** Núcleo (2026-10-25)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

A ingestão passa a cobrir os arquivos de todos os ramos de cada repositório, e não só os do ramo padrão (ADR-0017). Assim, os projetos que trabalham em `dev` ou em branches de feature entram de fato no índice. Cada blob do git é indexado uma vez, com a lista de ramos em que aparece, e toda citação aponta para um SHA onde o arquivo existe.

## Fora do escopo

- Sincronizar ramo novo ou apagado (SPEC-015); aqui cada ingestão é completa.
- Mensagens de commit de todos os ramos, que ficam na SPEC-003.
- Filtrar ou escolher o ramo no chat ou no seletor de escopo.
- Tags, `refs/pull/*` e forks.
- Uma collection por ramo: o ADR-0017 descarta essa opção por causa da RAM.

## Pronto quando

- [ ] Um repositório de teste com código só em `dev` tem chunks da classe A1 no índice (teste). No passo manual descrito na Verificação, o `FabricaAD_backend` também tem.
- [ ] Um blob igual em vários ramos vira um só conjunto de chunks, e os metadados do chunk listam os ramos em que ele aparece (teste).
- [ ] Ingerir um ramo sem blob novo não chama o embedding (teste com um dublê que conta as chamadas).
- [ ] A citação aponta para um SHA onde o arquivo existe: o do ramo padrão quando o blob está nele e, senão, o da ponta mais recente entre os ramos que o contêm (RF12, teste).
- [ ] Continua uma collection por repositório (ADR-0003), com o ramo só como metadado (teste).
- [ ] Cada ingestão registra no SQLite os ramos e o SHA da ponta de cada um (RNF03, teste).
- [ ] O mascaramento de segredos e a classificação valem para os blobs de todos os ramos (RF18, RF15; teste com um segredo plantado só em `dev`).
- [ ] O job registra a quantidade de ramos, de blobs distintos e de chunks, sem falha silenciosa (RNF02, teste).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Coletor git: listar os ramos do remoto e os blobs de cada ponta (`ls-tree`) sem fazer checkout de cada ramo
- [ ] Identidade do chunk pelo hash do blob, com os metadados de ramos e SHAs
- [ ] Regra de escolha do SHA citado
- [ ] Registro dos ramos e das pontas por ingestão (migração)
- [ ] Contagens de ramos, blobs e chunks no job
- [ ] Medir o custo (blobs distintos e chamadas de embedding) no `FabricaAD_backend` e no `fabricaHackathon_frontEnd` antes de ingerir os 46 repositórios

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- **Roadmap de 2026-10-18 (ADR-0017):** se o prazo do Núcleo apertar, esta spec se reduz a "ramo padrão mais o ramo mais recente" (alternativa 2 do ADR-0017). Esse é o primeiro corte do Núcleo, antes da autoria (SPEC-008). Decidido pelo humano.

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
