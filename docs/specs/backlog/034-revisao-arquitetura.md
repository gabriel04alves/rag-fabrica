# SPEC-034: Revisão da arquitetura: módulos por responsabilidade, acoplamento e dependências

- **Status:** Rascunho
- **Tipo:** refactor
- **Requisitos:** RNF01, RNF08
- **CBBs (KM):** A4
- **ADRs relacionados:** ADR-0005, ADR-0021
- **Depende de:** SPEC-011 (depois da rodada e das métricas)
- **Marco:** Complementos (indispensável para o humano; depois do marco Avaliação)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O código fica mais fácil de ler, de manter e de descrever no texto: os módulos extensos são divididos por responsabilidade dentro das camadas de portas e adaptadores, o acoplamento entre módulos diminui e as dependências são revisadas, sem mudar o comportamento. Pedido do humano no roadmap de 2026-10-21 e confirmado como indispensável no de 2026-10-30 (segundo).

## Fora do escopo

- Mudar comportamento, interface, esquema do SQLite, collections ou prompts. Um defeito achado vira sugestão nesta spec ou um `/hotfix`.
- Trocar a arquitetura de portas e adaptadores, a stack ou o banco (exigiriam ADR).
- Expor o núcleo por API (SPEC-035).
- Otimização de desempenho (os dados da SPEC-049 viram sugestão).
- Trocar o import-linter ou acrescentar ferramenta de análise como dependência sem dizer por quê.

## Pronto quando

- [ ] Um relatório em `docs/arquitetura/revisao-2026.md` lista, antes e depois, as linhas por módulo, as importações entre pacotes e as dependências do `pyproject.toml`, com a decisão de cada ponto.
- [ ] O adaptador SQLite (`adaptadores/sqlite/__init__.py`, 1.174 linhas em 2026-10-30) fica dividido por agregado (projetos, repositórios, jobs, consultas, conversas, usuários, documentos, perfis, migrações).
- [ ] `composicao.py` (614), `portas/__init__.py` (603), `dominio/modelos.py` (439) e `aplicacao/ativos.py` (412) ficam divididos por responsabilidade, com as importações públicas mantidas onde os testes dependem delas.
- [ ] Nenhum módulo de `src/` passa de cerca de 400 linhas, salvo exceção justificada no relatório.
- [ ] Os contratos do import-linter ficam mais finos: adaptadores não se importam entre si, e a interface só importa aplicação, domínio e composição (RNF01, `uv run lint-imports`).
- [ ] Dependências sem uso saem do `pyproject.toml`, e o `uv.lock` é atualizado. As bibliotecas críticas continuam importando (RNF08).
- [ ] Os testes passam com mudanças só de import e de caminho, sem mudar asserção (`uv run pytest`; o diff dos testes é conferido no `/verificar`).
- [ ] `visao-geral.md`, o AGENTS.md e os apontamentos de código do documento da SPEC-047 descrevem os módulos novos.
- [ ] Passo manual: o app e o `rag-worker` sobem pelo Compose e respondem uma pergunta com fonte clicável.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Relatório inicial: tamanho, importações e dependências
- [ ] Divisão do adaptador SQLite
- [ ] Divisão das portas e da composição
- [ ] Divisão do domínio e dos ativos
- [ ] Contratos do import-linter
- [ ] Revisão das dependências
- [ ] Relatório final, `visao-geral.md`, AGENTS.md e SPEC-047

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- A entrega mexe em quase todos os arquivos. Rodar sem outra branch aberta.
- Roadmap de 2026-10-30 (segundo): vem depois da rodada e das métricas, para o commit avaliado não mudar no meio e para não conflitar com as SPEC-031, 012 e 011. Como não muda comportamento (testes sem mudança de asserção), a rodada continua valendo para o código revisado. A ordem é dinâmica: se o golden atrasar, ela pode subir para antes da SPEC-004. O limite passou de 300 para cerca de 400 linhas, e a lista de módulos foi atualizada com os tamanhos de 2026-10-30.
- Na ordem de corte, reduz-se ao adaptador SQLite e à composição.
- Se passar de dez critérios no `/plano`, dividir em duas: adaptadores e composição, depois domínio e aplicação.
