# ADR-0017: Ingerir todos os ramos e todos os commits de cada repositório

- **Status:** Aceito (2026-10-18); substituído em parte pelo [ADR-0027](0027-ramos-principais-e-em-andamento.md) (2026-10-26), na parte "todos os ramos" para os arquivos
- **Data:** 2026-10-18
- **Requisitos:** RF02, RF03, RF12, RF13, RF15, RNF03
- **Origem:** revisão acadêmica da [SPEC-002](../specs/finalizadas/002-inventario-projetos.md), com o humano

## Contexto

O levantamento real da organização (SPEC-002, 46 repositórios) mostrou que muitos projetos trabalham fora do ramo padrão:

- `FabricaAD_backend` tem 143 commits em todos os ramos e 1 no `main`;
- `fabricaHackathon_frontEnd` tem 234 commits em todos os ramos e 157 no `main`, com o código nas branches `dev` e `feat`;
- dez repositórios têm só o README no ramo padrão.

A ingestão da SPEC-001 clona e indexa só o ramo padrão (`origin/HEAD`). Nesses repositórios, o índice ficaria quase vazio, e o diagnóstico do Cap. 5 subestimaria a atividade. O humano quer uma visão de ponta a ponta: ingerir sempre todos os ramos e todos os commits. Ele considera que resolver isso é parte central do trabalho.

## Decisão

O sistema ingere todos os ramos e todos os commits de cada repositório. O desenho fica numa spec própria, a [SPEC-024](../specs/backlog/024-todos-os-ramos.md); as mensagens de commit de todos os ramos entram já na [SPEC-003](../specs/backlog/003-ingestao-completa.md). A spec precisa responder:

- **Identidade do chunk:** o mesmo arquivo costuma ser igual em vários ramos. A proposta é deduplicar pelo hash do blob do git, guardando o chunk uma vez, com a lista de ramos e SHAs em que ele aparece.
- **Citação (RF12):** o permalink aponta para um SHA. Com vários ramos, é preciso escolher qual SHA citar, por exemplo o ramo padrão quando o blob existe nele e, senão, o ramo mais recente.
- **Collection (ADR-0003):** continua uma por repositório, com o ramo como metadado do chunk. Uma collection por ramo multiplicaria o HNSW em RAM.
- **Commits como A3:** as mensagens de todos os commits de todos os ramos entram como classe A3, sem duplicar um commit que está em vários ramos.
- **Reprodutibilidade (RNF03):** cada ingestão registra os ramos e o SHA da ponta de cada um.
- **Sincronização (RF03, SPEC-015):** um ramo novo ou apagado precisa ser tratado.

## Alternativas consideradas

- **Só o ramo padrão (atual):** simples, mas deixa de fora o código de repositórios que trabalham em `dev`.
- **O ramo padrão mais o ramo mais ativo:** cobre a maioria dos casos com pouca duplicação, mas perde as branches de feature, onde estão os PRs em aberto.
- **Uma collection por ramo:** isola os ramos, mas multiplica a RAM e o número de collections no escopo da busca.

## Consequências

- O índice e o inventário passam a refletir o trabalho real dos bolsistas, o que fortalece o C1 e a demonstração da DSR.
- A ingestão fica mais cara (mais blobs e embeddings), e a deduplicação vira requisito.
- O inventário da SPEC-002 já conta commits e contribuidores de todos os ramos. Arquivos e linhas continuam medidos no ramo padrão até esta decisão ser implementada.
- Para verificar: um repositório com código só em `dev` tem chunks de código no índice, e cada chunk cita um SHA onde o arquivo existe.
