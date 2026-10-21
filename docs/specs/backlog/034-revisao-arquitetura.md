# SPEC-034: Revisão da arquitetura: módulos por responsabilidade, acoplamento e dependências

- **Status:** Rascunho
- **Tipo:** refactor
- **Requisitos:** RNF01, RNF08
- **CBBs:** Suporte
- **ADRs relacionados:** ADR-0005, ADR-0021
- **Depende de:** SPEC-032
- **Marco:** Complementos
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O código fica mais fácil de ler e de manter: módulos e arquivos extensos são divididos por responsabilidade dentro das camadas de portas e adaptadores, o acoplamento entre módulos diminui e as dependências são revisadas, sem mudar o comportamento. Pedido do humano no roadmap de 2026-10-21.

## Fora do escopo

- Mudar comportamento, interface, esquema do SQLite, collections ou prompts. Um defeito achado vira sugestão nesta spec ou um `/hotfix`.
- Trocar a arquitetura de portas e adaptadores, a stack ou o banco (exigiriam ADR).
- Expor o núcleo por API (SPEC-035).
- Otimização de desempenho.
- Trocar o import-linter ou acrescentar ferramenta de análise como dependência sem dizer por quê.

## Pronto quando

- [ ] Um relatório em `docs/arquitetura/revisao-2026.md` lista, antes e depois: linhas por módulo, importações entre pacotes e dependências do `pyproject.toml`, com a decisão de cada ponto.
- [ ] O adaptador SQLite (`adaptadores/sqlite/__init__.py`, 992 linhas hoje) fica dividido por agregado (projetos, repositórios, jobs, consultas, conversas, usuários, documentos, migrações).
- [ ] `portas/__init__.py`, `composicao.py`, `dominio/modelos.py`, `aplicacao/responder.py` e `aplicacao/documentos.py` ficam divididos por responsabilidade.
- [ ] Nenhum módulo de `src/` passa de cerca de 300 linhas, salvo exceção justificada no relatório.
- [ ] Os contratos do import-linter ficam mais finos: adaptadores não se importam entre si, e a interface só importa aplicação, domínio e composição (RNF01, `uv run lint-imports`).
- [ ] Dependências sem uso saem do `pyproject.toml`, e o `uv.lock` é atualizado. As bibliotecas críticas continuam importando (RNF08).
- [ ] Os testes passam com mudanças só de import e de caminho, sem mudar asserção (`uv run pytest`; o diff dos testes é conferido no `/verificar`).
- [ ] `visao-geral.md` e o AGENTS.md descrevem os módulos novos.
- [ ] Passo manual: o app e o `rag-worker` sobem pelo Compose e respondem uma pergunta com fonte clicável.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Relatório inicial: tamanho, importações e dependências
- [ ] Divisão do adaptador SQLite
- [ ] Divisão das portas e da composição
- [ ] Divisão do domínio e dos casos de uso grandes
- [ ] Contratos do import-linter
- [ ] Revisão das dependências
- [ ] Relatório final, `visao-geral.md` e AGENTS.md

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- A entrega mexe em quase todos os arquivos. Rodar sem outra branch aberta.
- Recomendação do roadmap: fazer depois do marco Avaliação, para o commit da rodada avaliada não mudar no meio. Se a avaliação não puder começar até 2026-10-27, pode vir logo depois da SPEC-032.
- Se passar de dez critérios no `/plano`, dividir em duas: adaptadores e composição, depois domínio e aplicação.
