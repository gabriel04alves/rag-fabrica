# SPEC-002: Inventário da organização e projetos na interface

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF01, RNF02, RNF05
- **CBBs:** C1, B3
- **ADRs relacionados:** ADR-0001, ADR-0002, ADR-0005, ADR-0008, ADR-0011
- **Depende de:** SPEC-001
- **Marco:** Fatia vertical (2026-10-18)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O admin vê numa página o inventário dos repositórios da organização, com as métricas do levantamento, cria projetos, associa repositórios a eles e escolhe pela interface o que entra na ingestão. O inventário é a parte de identificação do C1 e alimenta o diagnóstico do Cap. 5 (objetivo específico 1).

## Fora do escopo

- Estado detalhado dos repositórios e as ações sincronizar, reindexar, pausar e remover (SPEC-005).
- Coleta de issues, PRs e commits para o índice (SPEC-003); aqui o inventário só conta.
- Login pelo Google e tabela `usuarios` (SPEC-014); o papel vem de um admin local definido na composição.
- Permissão por projeto (fora do escopo dos requisitos).

## Pronto quando

- [ ] A página Admin › Inventário lista os repositórios da organização com arquivos e linhas de código depois do filtro de ruído, presença de README, docs e ADR, issues e PRs com 3 ou mais comentários (contando os de revisão), commits e contribuidores por semestre, período de atividade, linguagem e visibilidade.
- [ ] Atualizar o inventário grava um pedido em `jobs`, que o worker executa sem travar a interface; a execução registra status, contagens e erros em `jobs` (RNF02).
- [ ] A tabela do inventário pode ser baixada em CSV para o diagnóstico do Cap. 5, sem e-mails nem nomes de pessoas (RNF04).
- [ ] O admin cria um projeto e associa repositórios do inventário; um projeto com dois repositórios aparece no seletor de escopo do chat (RF01).
- [ ] Marcar um repositório para ingestão grava um job, e o worker o executa com o caso de uso da SPEC-001; só o worker escreve no Chroma.
- [ ] Os casos de uso de admin recusam usuário sem papel de admin, conferido no núcleo (teste).
- [ ] O token do GitHub só é lido na composição e não aparece em log, em `jobs` nem na tela (RNF05, teste).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Tabelas `projetos`, `repositorios`, `jobs` e do inventário, com migração
- [ ] Porta e adaptador da API do GitHub para o inventário
- [ ] Laço do worker que consome `jobs`
- [ ] Casos de uso de admin com conferência de papel no núcleo
- [ ] Páginas Admin › Inventário e Admin › Projetos, com `st.navigation`
- [ ] Seletor de projeto no chat

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
