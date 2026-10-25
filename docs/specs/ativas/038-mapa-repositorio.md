# SPEC-038: Mapa do repositório na ingestão: estrutura do projeto como ativo A1 citável

- **Status:** Em andamento (retomada em 2026-10-24 com o replanejamento)
- **Tipo:** feat
- **Requisitos:** RF07, RF06, RF12, RF15, RF18, RNF03
- **CBBs:** B2, C2
- **ADRs relacionados:** ADR-0015, ADR-0017
- **Depende de:** SPEC-024, SPEC-019
- **Marco:** Melhoria das respostas (2026-10-26)
- **Branch:** `feat/038-mapa-repositorio`
- **PR:** [#34](https://github.com/gabriel04alves/rag-fabrica/pull/34)

## Objetivo

Perguntas sobre o projeto inteiro, como "desenhe um diagrama do projeto", passam a achar a estrutura do repositório. Hoje nenhum chunk descreve o todo, e a recuperação por trechos só traz PRs, issues e o `package.json` (consulta 12, revisão da SPEC-019). A ingestão gera, por repositório, um ativo "mapa" determinístico, de classe A1 e citável, antes do congelamento do índice avaliado (SPEC-010).

O mapa sai da captura do ramo padrão, no SHA ingerido, sem LLM:

- a árvore de pastas até uma profundidade fixa, com a contagem de arquivos de cada uma;
- os arquivos-chave: README, manifestos (`package.json`, `pyproject.toml` e afins), Docker e configurações de build;
- as extensões predominantes.

Os limites ficam no código, como nos resumos de autoria (A5).

## Fora do escopo

- Mapa por projeto, juntando vários repositórios: a composição do projeto muda no SQLite e o mapa no Chroma ficaria velho.
- Mapa dos ramos que não são o padrão.
- Resumo gerado por LLM na ingestão.
- Grafo de imports ou de dependências por análise estática.
- Dar peso ao mapa na recuperação (a busca não muda; o mapa entra no contexto à parte, tarefa 9).
- Pergunta de estrutura no golden: pendência própria ("diagrama no golden").
- Documentos por upload.
- Reindexar o índice congelado da avaliação: é tarefa da SPEC-010.

## Pronto quando

- [x] A ingestão gera um ativo mapa por repositório, com a árvore, os arquivos-chave e as extensões dentro dos limites fixos (teste com captura sintética).
- [x] A árvore do mapa é a do ramo padrão inteiro, binários incluídos, sem links simbólicos nem submódulos; arquivos que só existem em outro ramo não entram (teste do adaptador git e teste da prata).
- [x] O texto do mapa é mascarado (RF18) e determinístico: a mesma captura dá o mesmo texto (teste).
- [x] Num repositório grande, o mapa respeita o teto, com "e mais N", e nenhum chunk dele passa do limite de tokens do embedder (teste).
- [x] A fonte do mapa é clicável e aponta para a árvore do repositório no SHA ingerido (RF12) (teste do link).
- [x] O ativo tem classe A1 e um `tipo_fonte` próprio no metadado, e o catálogo o conta (RF15) (teste).
- [x] `uv run rag-worker ingerir <owner/repo> --reprocessar` gera o mapa de novo só a partir do disco, sem rede (comando).
- [x] O mapa de cada repositório do escopo entra no contexto da resposta quando há evidência, mesmo fora do top-k, e não conta como evidência: sem trecho abaixo do limiar, o sistema se abstém como antes (RF14). O registro da consulta guarda só os trechos recuperados (teste).
- [x] O diagrama é decisão do modelo pelas regras fixas das `INSTRUCOES`, sem gatilho por termos (`pede_diagrama` removido) (teste).
- [x] Passo manual: no `fabricaTransparencia` reprocessado, "Desenhe um diagrama do projeto para mim" traz um diagrama com citação ao mapa, sem abstenção. Registrado em `docs/testes-manuais/`.
- [x] Passo manual: três perguntas de "por quê", registradas antes de reprocessar, continuam citando as mesmas fontes A3 depois.
- [x] O resumo A5 diz "do repositório", não "de o repositório", o que fecha a pendência "Português do ativo A5" (teste).
- [x] `uv run lint-imports` passa (RNF01).
- [x] Testes passam.

## Plano

### Decisões do `/plano`

| Decisão | Escolha | Por quê |
| --- | --- | --- |
| `tipo_fonte` do mapa | Valor novo, `TipoFonte.MAPA = "mapa"`, classe A1 por `CLASSE_POR_FONTE` | O link é outro (a árvore, não um blob com linhas); `e_arquivo` fica falso, e o mapa não entra em `blobs_distintos` nem em `arquivos_por_classe` (métrica C1 conta arquivos); o relatório e o roteamento (SPEC-036) separam o mapa do código. Fecha o "se" da pendência "Mapa das rotas": o mapa vai para a rota de código. |
| De onde vem a árvore | Campo novo `Captura.arvore: tuple[str, ...] = ()`, os caminhos de todos os blobs do ramo padrão, preenchido pelo `ColetorGit` a partir do `ls-tree` que ele já roda | `Captura.arquivos` descarta binários e mistura todos os ramos; contar só os textos esconderia pastas de imagens e assets. O `ls-tree` lê o clone em disco, então o `--reprocessar` continua sem rede. Sem árvore (capturas antigas dos testes), não há mapa, como sem `logins` não há A5. |
| Pastas fora do mapa | As de `DIRETORIOS_IGNORADOS` (dependências e gerados), menos `migrations` | `migrations/` diz a estrutura de um projeto Django; `node_modules/` versionado só faria ruído. |
| Profundidade e tetos | Árvore até 3 níveis; 35 pastas; 12 arquivos-chave; 8 extensões | Medido nos clones da organização: até 3 níveis, o maior repositório tem 60 pastas (`fabricaPainel_frontEnd`) e a maioria tem menos de 30; com 2 níveis, `src/components/` some dos frontends. Com esses tetos o texto fica em até cerca de 57 linhas, abaixo da janela de 60, e o mapa tende a ser um chunk só. Se passar de 4.000 caracteres, a janela parte com o cabeçalho repetido. |
| Escolha das pastas acima do teto | Por número de arquivos, decrescente, com empate pela profundidade e depois pelo caminho; exibidas em ordem de caminho, indentadas | A pasta-mãe tem pelo menos tantos arquivos quanto a filha e vence o empate, então nunca aparece filha sem mãe. É o critério dos resumos A5. |
| Custo de embedding | Um texto por repositório, cerca de 1.000 tokens: umas 46 chamadas para a organização inteira | Medido com `--estimar` no `fabricaTransparencia` na tarefa de reprocessar. |

### Forma do texto

```
Mapa do repositório fabricadesoftware-ifc/fabricaTransparencia no ramo main (commit abc1234)
31 arquivos em 12 pastas.

Pastas, até 3 níveis, com o número de arquivos:
- na raiz: 6 arquivos
- src/ (20)
  - src/components/ (8)
- e mais N pastas

Arquivos-chave:
- README.md
- package.json
- Dockerfile

Extensões mais comuns: .vue (12), .js (8), .json (3), e outras 4
```

O cabeçalho é a primeira linha. Sem data de ingestão no texto, para a mesma captura dar o mesmo texto.

### Módulos tocados

| Onde | O quê | Serve a |
| --- | --- | --- |
| `dominio/modelos.py` | `TipoFonte.MAPA`; `Captura.arvore`; em `Fonte`, `permalink()` dá `<repo>/tree/<sha>` e `rotulo()` dá "mapa do repositório" | RF12, RF15 |
| `aplicacao/selecao.py` | `CLASSE_POR_FONTE[MAPA] = CODIGO` (a regra da classe fica onde já está) | RF15, C2 |
| `aplicacao/ativos.py` | `_de_mapa(captura, mascara)`, com as constantes `PROFUNDIDADE_MAPA`, `MAXIMO_PASTAS_MAPA`, `MAXIMO_ARQUIVOS_CHAVE`, `MAXIMO_EXTENSOES`, os nomes e padrões de arquivo-chave e `PASTAS_FORA_DO_MAPA`; chamado por `montar_ativos` quando há árvore. Correção do português em `_de_autoria` | RF07 (estrutura para o diagrama), RF15, RF18, RF13 |
| `adaptadores/git.py` | `_versoes` também devolve os caminhos do ramo padrão; `capturar` os põe em `Captura.arvore` | RNF03 (o mapa sai do SHA ingerido) |
| `aplicacao/ingerir.py` | Nada a mudar: `ativos_por_tipo`, `chunks_por_classe` e o metadado do Chroma já são genéricos no `tipo_fonte` | RF15 |
| `docs/` | `requisitos/funcionais.md` (RF07 e RF15), `arquitetura/visao-geral.md` (prata e `TipoFonte`), memória e pendências | — |

Sem porta nova, sem adaptador novo, sem tabela nem migração, sem dependência nova. Os contratos do import-linter não mudam: o mapa fica na aplicação, sem tecnologia.

### Arquivos-chave

Por nome, em qualquer pasta fora de `PASTAS_FORA_DO_MAPA`, ordenados por profundidade e caminho:

- documentação de entrada: `README*`, `CONTRIBUTING*`;
- manifestos: `package.json`, `pyproject.toml`, `requirements*.txt`, `setup.py`, `setup.cfg`, `Pipfile`, `manage.py`, `composer.json`, `pom.xml`, `build.gradle*`, `go.mod`, `Cargo.toml`, `Gemfile`;
- contêiner: `Dockerfile*`, `docker-compose*.y*ml`, `compose.y*ml`;
- build e configuração: `Makefile`, `Procfile`, `tsconfig.json`, `vite.config.*`, `vue.config.*`, `nuxt.config.*`, `next.config.*`, `webpack.config.*`, `angular.json`, `quasar.config.*`, e os arquivos de `.github/workflows/`.

### Como cada critério será verificado

| Critério | Verificação |
| --- | --- |
| Mapa com árvore, chave e extensões | `tests/aplicacao/test_mapa.py`, captura sintética com pastas, binário e arquivos-chave |
| Ramo padrão, binários, sem links | `tests/adaptadores/test_git.py` com repositório git local (arquivo binário, link simbólico, arquivo só noutro ramo); teste da prata com `arvore` |
| Mascarado e determinístico | Caminho com padrão de credencial sai mascarado; duas chamadas dão o mesmo texto; ordem dos arquivos embaralhada dá o mesmo texto |
| Teto e "e mais N" | Captura com 500 pastas e 50 arquivos-chave; cada chunk em `janelas_com_cabecalho` fica dentro de `JANELA_PADRAO.max_caracteres` |
| Link da fonte | `tests/dominio/test_modelos.py`: `permalink()` e `rotulo()` do `TipoFonte.MAPA` |
| Classe A1, `tipo_fonte`, catálogo | `tests/aplicacao/test_ingerir.py`: `ativos_por_tipo[MAPA] == 1`, chunk com classe `CODIGO` e `tipo_fonte` `mapa` no índice falso; `tests/adaptadores/test_chroma.py`: o metadado volta como `MAPA` |
| `--reprocessar` sem rede | `uv run rag-worker ingerir fabricadesoftware-ifc/fabricaTransparencia --reprocessar`, com a saída mostrando `mapa: 1` |
| Passos manuais | `docs/testes-manuais/038-mapa-repositorio.md`, com as três perguntas de "por quê" e as fontes antes, e depois do reprocessamento |
| Português do A5 | `tests/aplicacao/test_autoria_ingestao.py` (ou o teste existente do A5) confere "Autoria do repositório" e "no repositório" |
| Fronteiras e testes | `uv run lint-imports` e `uv run pytest` |

### Métrica da avaliação e CBB

- **C2 (classificação):** o mapa é classificado A1 pela origem, como os demais.
- **B2 (recuperação):** o mapa entra no top-k das perguntas de estrutura (consulta 12). Não é medido isoladamente (iteração de construção da DSR, roadmap de 2026-10-22), mas muda o índice congelado da SPEC-010.

### Riscos

| Risco | Mitigação |
| --- | --- |
| O mapa (A1) disputa vaga no top-k com A2 e A3 em perguntas que não são de estrutura, e muda o Recall@k | Passo manual das três perguntas de "por quê"; a pendência "Classes presentes em cada configuração" já pede declarar as classes por configuração, e o mapa entra na lista. A ablação "RAG sem A3" mantém o mapa. |
| O mapa não é recuperado pela pergunta de diagrama (a busca é por semelhança, e o texto do mapa é lista de caminhos) | O cabeçalho diz "Mapa do repositório … pastas, arquivos-chave", palavras próximas de "estrutura do projeto". Se o passo manual falhar, forçar o mapa vira sugestão para outra spec (fora do escopo). |
| A correção do A5 e o mapa mudam o texto embeddado: só valem depois de reingerir | Reprocessar o `fabricaTransparencia` aqui; os demais na reindexação da SPEC-010. |
| `Captura` com campo novo quebra fakes | Padrão `()`; sem árvore, sem mapa. |

### Replanejamento de 2026-10-24 (pedido do humano)

O passo manual mostrou o mapa em 20º lugar na pergunta de diagrama. O humano decidiu: (1) o modelo decide quando desenhar, sem o gatilho da SPEC-019; (2) o mapa do repositório vai sempre para o contexto, de antemão.

| Decisão | Escolha | Por quê |
| --- | --- | --- |
| Regra do diagrama | Sai das notas por pergunta e vai para as `INSTRUCOES` fixas, com o mesmo conteúdo (didática, um só bloco mermaid, até 15 nós, só elementos dos trechos, sem citação no diagrama, estrutura parcial sem abstenção) e "só quando ajudar a explicar" | Regra fixa no código, não no perfil. O hash das `INSTRUCOES` muda, e o prompt fica um só para toda pergunta. |
| Como o mapa chega | Método novo de leitura `IndiceVetorial.mapa(colecao)`: os chunks com `tipo_fonte` `mapa`, por `get` com filtro de metadado, sem vetor | O app e a CLI só leem o Chroma; a busca por semelhança não muda. Índice sem mapa devolve vazio. |
| Onde o mapa entra | Depois dos trechos recuperados, numerado em seguida, só os mapas que a busca não trouxe | Citável como qualquer trecho (RF12); a ordem dos recuperados não muda. |
| Abstenção | O mapa não é evidência: sem trecho abaixo do limiar, abstém sem chamar o LLM (RF14) | Senão toda pergunta teria "evidência". |
| Registro e avaliação | `consultas.trechos` guarda só os recuperados | Recall@k e MRR medem a busca (RF19); o mapa é contexto fixo, declarado como parte da configuração. |

## Tarefas

1. [x] Domínio: `TipoFonte.MAPA`, `Captura.arvore`, `permalink()` para a árvore no SHA e `rotulo()` "mapa do repositório"; `CLASSE_POR_FONTE[MAPA] = CODIGO`. Testes em `test_modelos.py` e `test_selecao.py`.
2. [x] Adaptador git: `capturar` preenche `Captura.arvore` com os caminhos do ramo padrão, binários incluídos, sem links simbólicos nem submódulos. Teste em `test_git.py`.
3. [x] Prata: `_de_mapa` em `aplicacao/ativos.py`, com árvore, arquivos-chave, extensões, tetos, máscara e determinismo, chamado por `montar_ativos` quando há árvore. Testes em `tests/aplicacao/test_mapa.py`, inclusive o teto por chunk.
4. [x] Português do A5 em `_de_autoria`: "Autoria do repositório" e "no repositório". Teste.
5. [x] Ingestão e Chroma: teste de que o mapa chega ao índice com classe A1 e `tipo_fonte` `mapa`, conta em `ativos_por_tipo` e volta do metadado do Chroma.
6. [x] Antes de reprocessar: fazer as três perguntas de "por quê" no `fabricaTransparencia` e registrar as fontes em `docs/testes-manuais/038-mapa-repositorio.md`.
7. [x] Reprocessar o `fabricaTransparencia` (`--estimar` e depois `--reprocessar`), conferir `mapa: 1` e executar os dois passos manuais.
9. [x] Mapa no contexto: `IndiceVetorial.mapa`, no Chroma e no índice falso; o `responder` junta os mapas do escopo depois dos trechos, só quando há evidência, sem mudar o registro. Testes.
10. [x] Diagrama sem gatilho: regra nas `INSTRUCOES`, `pede_diagrama` e a nota removidos; testes do prompt ajustados.
11. [x] Repetir os passos manuais (diagrama e as duas perguntas de "por quê" que deram 503).
8. [x] Docs: `requisitos/funcionais.md` (RF07 e RF15), `arquitetura/visao-geral.md` (prata e `TipoFonte`), pendências ("Português do ativo A5" fechada; "Mapa das rotas" e "Classes presentes em cada configuração" com o mapa) e memória.

## Verificação

- **Data:** 2026-10-24
- **Commit verificado:** `c599613`

| Critério | Como | Resultado |
| --- | --- | --- |
| Ativo mapa com árvore, arquivos-chave e extensões nos limites | `tests/aplicacao/test_mapa.py` | Passou |
| Ramo padrão inteiro, binários incluídos, sem links nem submódulos | `tests/adaptadores/test_git.py`, teste da prata | Passou |
| Mascarado e determinístico | `tests/aplicacao/test_mapa.py` | Passou |
| Teto com "e mais N" e chunk dentro do limite | `tests/aplicacao/test_mapa.py` | Passou |
| Fonte clicável para a árvore no SHA | `tests/dominio/test_modelos.py`, `tests/adaptadores/test_chroma.py` | Passou |
| Classe A1, `tipo_fonte` próprio, contado no catálogo | `tests/aplicacao/test_ingerir.py`, `test_selecao.py`, `test_chroma.py` | Passou |
| `--reprocessar` sem rede | `uv run rag-worker ingerir fabricadesoftware-ifc/fabricaTransparencia --reprocessar` | Passou: `fonte mapa: 1 ativos`, 361 chunks, 348 textos embeddados |
| Mapa no contexto, sem contar como evidência nem entrar no registro | `tests/aplicacao/test_responder.py` (três testes do mapa) | Passou |
| Diagrama sem gatilho, pelas `INSTRUCOES` | `tests/aplicacao/test_prompt.py` | Passou |
| Passo manual do diagrama | Consulta 48, confirmada pelo humano | Passou, com ressalva: o humano achou a resposta inteira ruim, não só o diagrama; precisa de muitos ajustes para ficar consistente e organizada (pendência "Qualidade da resposta") |
| Passo manual das três de "por quê" | Consultas 49 a 51, confirmadas pelo humano | Passou: as mesmas fontes A3 |
| Português do A5 | `tests/aplicacao/test_autoria_ingestao.py` | Passou |
| `uv run lint-imports` | Comando | Passou |
| Testes passam | `uv run pytest` | Passou |

```
884 passed, 1 deselected, 5 warnings in 35.71s
Contracts: 7 kept, 0 broken.
```

## Revisão acadêmica

- **Data:** 2026-10-24
- **Commit revisado:** `67582a2`
- **CBBs:** B2 (recuperação e uso: o mapa situa a estrutura em toda resposta com evidência) e C2 (o mapa é classificado A1 pela origem).
- **Objetivo:** construção do artefato (RF07, RF15), etapas de projeto e demonstração da DSR. Prazo: marco Melhoria das respostas (2026-10-26).

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| A ressalva do humano vale para a resposta inteira, não só para o diagrama | Registrar | Pendência "Qualidade da resposta" e linha da Verificação |
| O mapa vai ao LLM, mas não fica em `consultas.trechos`, e o RAGAS julgaria sem ele | Registrar como pendência | Pendência "Mapa no registro da consulta" (SPEC-010/011) |
| A configuração Base não recebe o mapa | Decidido: sem mapa | Nota em `backlog/010-modo-avaliacao.md` |
| A referência RF07 da skill ainda descreve o gatilho | Registrar como pendência | Pendência "Skill `tcc-rag-fabrica` desatualizada no RF07" |
| Duas chamadas ao LLM, `Enum` da taxonomia, ablação "RAG sem A3" e RF19 | Aceito: sem mudança | — |

### Para o texto

- Capítulo 4: o mapa do repositório como ativo A1 derivado da árvore do ramo padrão, com os tetos fixos (3 níveis, 35 pastas, 12 arquivos-chave, 8 extensões) e o motivo de cada um; o mapa como contexto fixo de toda resposta com RAG, fora da busca e das métricas de recuperação, sem contar como evidência (RF14).
- Capítulo 4: a troca do gatilho por termos pela decisão do modelo, motivada pelo passo manual (o mapa em 20º lugar na pergunta de diagrama), como iteração de construção da DSR.
- Capítulo 5: a delimitação da qualidade da resposta de estrutura (consulta 48) e a configuração Base sem mapa.
- Pergunta provável da banca: "o mapa fixo no contexto não infla o resultado?" Resposta: ele entra em todas as configurações com RAG, a Base não o recebe e o Recall@k mede só a busca.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- **2026-10-22, tarefa 7 (passo manual do diagrama falhou):** depois do reprocessamento, "Desenhe um diagrama do projeto para mim" não recupera o mapa: ele fica em 20º lugar (distância 0,367; o 8º tem 0,356). As perguntas com termo de estrutura recuperam o mapa em 1º lugar. Uma frase descritiva no início do mapa não mudou a distância (de 0,364 a 0,369). O registro está em [`testes-manuais/038-mapa-repositorio.md`](../../testes-manuais/038-mapa-repositorio.md). Tarefa 7 não marcada; a decisão fica com o humano.
- **Sugestão para outra spec (fora do escopo desta):** quando `pede_diagrama` dispara, acrescentar o mapa dos repositórios do escopo aos trechos recuperados. É regra fixa no código, sem chamada extra ao LLM, então continua RAG (regra 1 da skill). Ela muda o `responder` e o índice avaliado, por isso vem antes do congelamento da SPEC-010 ou entra como limitação.
- **2026-10-22, tarefa 7 (perguntas de "por quê"):** a recuperação das três perguntas não mudou depois do reprocessamento (mesmos 8 trechos, na mesma ordem). A geração variou: a consulta 45 virou abstenção com os mesmos trechos. Duas gerações falharam com 503 do Gemini, e o critério de citar as mesmas fontes não pôde ser fechado.
- **2026-10-22, entrega pausada:** o humano decidiu trancar a entrega na tarefa 7 e deixar o critério do diagrama e as duas gerações de "por quê" como pendência em [`pendencias.md`](../../memoria/pendencias.md). O código das tarefas 1 a 6 e o `fabricaTransparencia` reprocessado ficam na branch; a tarefa 8, o `/verificar`, o `/revisar` e o `/pr` esperam a retomada.
