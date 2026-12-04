# SPEC-004: Golden: formato, validador, ingestão final dos três projetos e importação do golden do humano

- **Status:** Abandonada (2026-11-22): absorvida pelas [SPEC-057](../backlog/057-avaliacao-implementada.md) (implementação contra saídas falsas) e [SPEC-058](../backlog/058-rodada-e-resultados.md) (rodada e resultados), por pedido do humano no roadmap de 2026-11-22 (segundo)
- **Tipo:** feat
- **Requisitos:** RF08
- **CBBs (KM):** B5, Avaliação
- **ADRs relacionados:** ADR-0004
- **Depende de:** SPEC-048, SPEC-049 (para a rodada não disputar a máquina), golden escrito pelo humano, `pendência: Golden`, `pendência: RF08`
- **Marco:** Avaliação (cerca de 2026-11-08, a confirmar com o orientador)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O golden ganha formato fixo e um validador que confere cada pergunta contra o catálogo do índice final. Os três projetos são reingeridos com as regras atuais (ramos, mapa, linha do tempo), na etapa de demonstração da DSR. O golden que o humano escreve fora do repositório entra versionado e validado. Isso destrava a rodada (SPEC-010).

Roadmap de 2026-10-30 (segundo): o humano escreve o golden no Claude Platform, já neste formato, e o traz pronto. A spec não escreve perguntas; só fixa o formato, valida e importa.

## Formato do golden

JSONL em `avaliacao/golden.jsonl`, uma pergunta por linha. O `/plano` só pode acrescentar campos opcionais; os obrigatórios não mudam de nome.

```json
{"id": "transp-a3-004", "projeto": "Transparência", "repositorios": ["fabricadesoftware-ifc/fabricaTransparencia"], "categoria": "A3", "pergunta": "Por que o projeto trocou a biblioteca de gráficos?", "resposta_referencia": "…", "ativos_referencia": [{"tipo": "pr", "repositorio": "fabricadesoftware-ifc/fabricaTransparencia", "numero": 42}, {"tipo": "arquivo", "repositorio": "fabricadesoftware-ifc/fabricaTransparencia", "caminho": "components/charts/BarChart.vue", "linhas": [10, 58]}]}
```

| Campo | Obrigatório | Valores |
| --- | --- | --- |
| `id` | sim | Único; sugestão `<projeto>-<categoria>-<nnn>` |
| `projeto` | sim | Nome do projeto no app |
| `repositorios` | sim | Escopo da pergunta, `owner/repo` (pendência "Escopo do golden e da rodada") |
| `categoria` | sim | `A1` (onde está), `A2` (como fazer), `A3` (por que foi assim, inclui histórico), `A5` (quem trabalhou), `abstencao` (projeto ou assunto inexistente) |
| `pergunta` | sim | Em português |
| `resposta_referencia` | sim | Em português; vazia só na `abstencao` |
| `ativos_referencia` | sim, vazio na `abstencao` | Lista de ativos, abaixo |
| `ramo` | não | Ramo nomeado na pergunta (pendência "Pergunta sobre ramo no golden") |
| `esperado` | não | `fora_do_indice` ou `em_andamento`, quando a pergunta mira o aviso ou o rótulo do ramo |

| `tipo` do ativo | Campos |
| --- | --- |
| `arquivo` | `repositorio`, `caminho`, `linhas` opcional `[início, fim]`. Qualquer ramo e versão do caminho conta como acerto |
| `mapa` | `repositorio` |
| `issue`, `pr` | `repositorio`, `numero` |
| `commit` | `repositorio`, `sha` (curto ou completo) |
| `linha-do-tempo` | `repositorio`, `inicio` e `fim` (`AAAA-MM`) |
| `autoria` | `repositorio`, `diretorio` opcional |
| `documento` | `nome`, `pagina` (PDF) ou `secao` (DOCX, Markdown) |

## Fora do escopo

- Escrever ou gerar perguntas: o golden vem pronto do humano.
- Rodar a avaliação e calcular métricas (SPEC-010, 031, 011 e 012).
- O conjunto de calibração do limiar, salvo se a pendência "Calibração do limiar sem vazamento" o exigir. Nesse caso, ele usa o mesmo formato num arquivo separado, e o validador recusa sobreposição.

## Pronto quando

- [ ] Os três projetos do golden são reingeridos no commit que será congelado, e os SHAs e a data de coleta ficam registrados na spec (passo manual com `rag-worker ingerir`).
- [ ] O esquema acima fica no núcleo, e a leitura do JSONL recusa linha fora dele, `id` repetido e categoria desconhecida, apontando a linha (teste).
- [ ] Um comando de validação confere cada ativo de referência contra o catálogo do índice: caminho existente em algum ramo, issue, PR, commit, período da linha do tempo, diretório de autoria e documento (teste com catálogo falso).
- [ ] O validador mostra a distribuição por projeto e por categoria e avisa se falta alguma das categorias A1, A2, A3, A5 ou `abstencao` (teste).
- [ ] O golden do humano entra em `avaliacao/golden.jsonl` e passa no validador contra o índice real (comando, com a saída na Verificação).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Esquema do golden e leitura no núcleo
- [ ] Comando de validação contra o catálogo
- [ ] Reingestão dos três projetos
- [ ] Importação e validação do golden do humano

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- **Roadmap de 2026-10-18 (ADR-0017):** passa a depender da SPEC-024, porque os ativos de referência podem estar em arquivos que só existem fora do ramo padrão.
- Roadmap de 2026-10-25 (segundo): o golden não depende do modo, e as referências ficam no nível do ativo.
- Roadmap de 2026-10-30 (segundo): o humano escreve o golden no Claude Platform e o traz pronto. Saíram o registro do teste do A3, o mínimo de 15 perguntas e o conjunto de calibração obrigatório; entraram o formato fixado nesta spec, a reingestão final e a importação. O tamanho do golden é decisão do humano. Sugestões para a distribuição, das pendências: 2 ou 3 perguntas de histórico com a linha do tempo, entre elas "Qual o histórico do projeto?"; 1 ou 2 perguntas que nomeiam o `dev` do `fabricaTransparencia`; 1 de ramo em andamento e 1 de ramo fora do índice; e as perguntas de autoria que o passo manual da SPEC-008 conferiu.
