# SPEC-020: Busca híbrida (BM25 com vetorial)

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** Bônus dos requisitos funcionais; toca RF06 e RF09 (peso entre busca léxica e vetorial)
- **CBBs:** B2
- **ADRs relacionados:** ADR-0008, ADR-0010
- **Depende de:** SPEC-007, SPEC-010, SPEC-031
- **Marco:** Bônus
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

A recuperação combina BM25, pelo FTS5 do mesmo SQLite, com a busca vetorial, sem refazer os embeddings, o que ajuda nas perguntas com identificadores de código. Só entra se o núcleo fechar até 2026-10-25 e antes das rodadas finais da avaliação.

## Fora do escopo

- Comparação de embeddings ou de chunkings (fora do escopo dos requisitos).
- Banco ou índice novo além do SQLite.

## Pronto quando

- [ ] Os chunks indexados também vão para uma tabela FTS5 no SQLite, escrita só pelo worker (teste).
- [ ] O `responder` junta os resultados léxicos e vetoriais com um peso definido no perfil (RF09, teste).
- [ ] Ativar a busca híbrida não refaz os embeddings (teste com adaptador falso que conta as chamadas).
- [ ] O relatório da SPEC-031 compara recall@k e MRR com e sem a busca híbrida.
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Tabela FTS5 alimentada pelo worker
- [ ] Fusão dos resultados no `responder`
- [ ] Peso no perfil e comparação no relatório

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
