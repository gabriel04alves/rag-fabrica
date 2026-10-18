# SPEC-003: Ingestão completa: issues, PRs e commits de todos os ramos, classificação e filtro de segredos

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF15, RF18, RF12, RNF02
- **CBBs:** C1, C2
- **ADRs relacionados:** ADR-0003, ADR-0009, ADR-0010, ADR-0011, ADR-0017
- **Depende de:** SPEC-001
- **Marco:** Fatia vertical (2026-10-21)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

A ingestão passa a cobrir a classe A3 (issues, PRs com comentários de revisão e mensagens de commit), guarda a camada bruta em disco, classifica todo ativo na taxonomia e mascara segredos antes do embedding. Uma pergunta de "por quê" passa a ser respondida citando uma issue ou um PR, que é o diferencial da tese.

## Fora do escopo

- Sincronização incremental e agendada (SPEC-015); aqui cada ingestão é completa.
- Autoria por arquivo, classe A5 (SPEC-008).
- Upload de documentos (SPEC-016).
- Arquivos de todos os ramos, com deduplicação de blobs e escolha do SHA citado (SPEC-024); aqui os arquivos seguem do ramo padrão.
- Medir a acurácia da classificação numa amostra (SPEC-012).

## Pronto quando

- [ ] O worker coleta issues, PRs com comentários de revisão e as mensagens de commit de todos os ramos do remoto, cada commit uma vez (ADR-0017), e grava o JSON bruto em disco; reprocessar o repositório lê do disco, sem chamar a API (ADR-0009, teste).
- [ ] Todo chunk no Chroma tem a classe vinda do `Enum` do domínio, pela regra: código é A1; README, docs e ADR são A2; issue, PR, comentário de revisão e mensagem de commit são A3 (RF15, teste).
- [ ] Um token de teste plantado num arquivo e numa issue de um repositório de teste não aparece no índice nem no SQLite (RF18, teste).
- [ ] A citação de uma issue ou de um PR leva ao link dele no GitHub, e a de um commit, ao link do commit (RF12, teste).
- [ ] Uma pergunta de "por quê" sobre o repositório ingerido é respondida citando ao menos uma issue ou PR (passo manual descrito na Verificação).
- [ ] Cada execução registra em `jobs` o status, a contagem de ativos por classe e os erros, sem falha silenciosa. Se a SPEC-002 ainda não tiver criado a tabela `jobs`, esta spec cria a versão mínima (RNF02, teste).
- [ ] Os parâmetros do HNSW ficam fixos e registrados por collection.
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Coleta de issues, PRs, comentários de revisão e commits pela API e pelo git
- [ ] Camada bruta em disco e releitura sem API
- [ ] Filtro de segredos na camada prata
- [ ] Classificação por origem e caminho
- [ ] Chunking de issues e PRs e links de citação
- [ ] Contagem por classe em `jobs`

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- **Roadmap de 2026-10-18 (ADR-0017):** as mensagens de commit passam a vir de todos os ramos, como o inventário da SPEC-002 já faz; os arquivos de todos os ramos ficam na SPEC-024.
- **Roadmap de 2026-10-18:** passou a vir antes da SPEC-002 e a depender só da SPEC-001, para que a pergunta de "por quê" (classe A3) feche o marco Fatia vertical.

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
