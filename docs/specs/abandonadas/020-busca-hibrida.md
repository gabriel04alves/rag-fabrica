# SPEC-020: Busca híbrida (BM25 com vetorial)

- **Status:** Abandonada (2026-10-30: fase de finalização; mudaria a recuperação do artefato avaliado; trabalho futuro)
- **Tipo:** feat
- **Requisitos:** Bônus dos requisitos funcionais; toca RF06 e RF09 (peso entre busca léxica e vetorial)
- **CBBs:** B2
- **ADRs relacionados:** ADR-0008, ADR-0010
- **Depende de:** SPEC-007
- **Marco:** Bônus (voltou de Melhoria das respostas no roadmap de 2026-10-25, segundo)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

A recuperação combina BM25, pelo FTS5 do mesmo SQLite, com a busca vetorial, sem refazer os embeddings, o que ajuda nas perguntas com identificadores de código. Fica atrás da flag `BUSCA_HIBRIDA`, para que a SPEC-031 meça a recuperação com e sem ela no mesmo índice congelado. Roadmap de 2026-10-22: sai do Bônus para o marco Melhoria das respostas, antes do congelamento (SPEC-010); se não fechar até 2026-10-26, volta ao Bônus.

## Fora do escopo

- Comparação de embeddings ou de chunkings (fora do escopo dos requisitos).
- Banco ou índice novo além do SQLite.
- A comparação com e sem a busca híbrida: é critério da SPEC-031, sobre a rodada congelada.

## Pronto quando

- [ ] Os chunks indexados também vão para uma tabela FTS5 no SQLite, escrita só pelo worker (teste).
- [ ] O `responder` junta os resultados léxicos e vetoriais com um peso definido no perfil (RF09, teste).
- [ ] Ativar a busca híbrida não refaz os embeddings (teste com adaptador falso que conta as chamadas).
- [ ] A flag `BUSCA_HIBRIDA` (on/off), lida na composição, troca o modo sem outra mudança de código; desligada, o `responder` se comporta como antes (teste de regressão).
- [ ] Cada consulta e cada rodada registram se a busca híbrida estava ligada e o peso usado (RNF03, teste).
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

- Roadmap de 2026-10-25 (segundo): não começou até 2026-10-26 e voltou ao Bônus, como previa a ordem de corte. Fica depois da avaliação e não entra na rodada congelada. No modo agêntico, a fusão vale para a busca por classe de cada especialista, e o critério do `responder` vale para os dois modos.
