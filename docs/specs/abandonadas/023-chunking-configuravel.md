# SPEC-023: Chunking configurável pelo admin e guia de chunking

- **Status:** Abandonada (2026-10-30: fase de finalização; comparar chunkings está fora do escopo dos requisitos; trabalho futuro)
- **Tipo:** feat
- **Requisitos:** RF09 (parâmetro de indexação no perfil), RF02 (reindexação por `jobs`), RF11 (só admin), RF19 (índice congelado na avaliação)
- **CBBs:** B3, Suporte
- **ADRs relacionados:** ADR-0003, ADR-0005, ADR-0010, ADR-0019
- **Depende de:** SPEC-005, SPEC-006, SPEC-014, SPEC-027
- **Marco:** Complementos
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O admin ajusta o chunking pela interface, num perfil de indexação versionado, sem mexer no código. Uma versão nova é aplicada por reindexação no worker. Ao final, um guia indica a melhor abordagem de chunking para esta arquitetura, com foco em repositórios grandes. Veio da revisão acadêmica da SPEC-001.

## Fora do escopo

- Experimento comparativo entre chunkings. Ele continua fora do escopo dos requisitos: responde outra pergunta de pesquisa e dobraria a indexação. O guia se baseia na literatura e nas restrições da arquitetura.
- Estratégias novas de chunking além da janela deslizante parametrizável, como a cAST. O guia pode recomendá-las como evolução.
- Trocar o provedor de embeddings (SPEC-027). Esta spec acrescenta a janela ao perfil de indexação e reaproveita a reindexação por job e a troca de collection de lá.

## Pronto quando

- [ ] O perfil de indexação fica no SQLite com versões imutáveis: linhas da janela, sobreposição e teto de caracteres. Alterar um parâmetro cria a versão seguinte (teste).
- [ ] Só o admin vê a página Admin › Indexação, e o núcleo recusa o caso de uso para outros papéis (RF11, teste).
- [ ] Parâmetros que ultrapassariam 2.048 tokens no pior caso estimado, ou que sejam inválidos (sobreposição maior que a janela), são recusados com mensagem (teste).
- [ ] Salvar uma versão grava um job de reindexação. O worker cria collections novas, com o nome da configuração, e mantém as antigas até a troca da versão ativa. O app nunca escreve no Chroma (RF02, teste).
- [ ] O app consulta as collections da versão ativa, e cada consulta e cada rodada de avaliação registram a versão do perfil de indexação (RNF03, RF19, teste).
- [ ] O guia `docs/guias/chunking.md` cobre:
  - as estratégias da literatura (janela deslizante, cAST, por função), com as fontes;
  - as restrições desta arquitetura (2.048 tokens, uma collection por repositório, RAM do HNSW, custo de embedding);
  - uma recomendação justificada para repositórios grandes.
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Perfil de indexação versionado e validação dos parâmetros
- [ ] Caso de uso de admin e página Admin › Indexação
- [ ] Job de reindexação e troca da versão ativa
- [ ] Registro da versão em `consultas` e nas rodadas
- [ ] Guia de chunking

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
