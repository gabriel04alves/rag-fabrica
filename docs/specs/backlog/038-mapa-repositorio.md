# SPEC-038: Mapa do repositório na ingestão: estrutura do projeto como ativo A1 citável

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF07, RF06, RF12, RF15, RF18, RNF03
- **CBBs:** B2, C2
- **ADRs relacionados:** ADR-0015, ADR-0017
- **Depende de:** SPEC-024, SPEC-019
- **Marco:** Melhoria das respostas (2026-10-26)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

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
- Forçar o mapa no `responder` ou dar peso a ele na recuperação. Se o critério do passo manual falhar, isso vira sugestão para outra spec.
- Mudar o gatilho (`pede_diagrama`) ou a nota de diagrama da SPEC-019.
- Pergunta de estrutura no golden: pendência própria ("diagrama no golden").
- Documentos por upload.
- Reindexar o índice congelado da avaliação: é tarefa da SPEC-010.

## Pronto quando

- [ ] A ingestão gera um ativo mapa por repositório, com a árvore, os arquivos-chave e as extensões dentro dos limites fixos (teste com captura sintética).
- [ ] O texto do mapa é mascarado (RF18) e determinístico: a mesma captura dá o mesmo texto (teste).
- [ ] Num repositório grande, o mapa respeita o teto, com "e mais N", e nenhum chunk dele passa do limite de tokens do embedder (teste).
- [ ] A fonte do mapa é clicável e aponta para a árvore do repositório no SHA ingerido (RF12) (teste do link).
- [ ] O ativo tem classe A1 e um `tipo_fonte` próprio no metadado, e o catálogo o conta (RF15) (teste).
- [ ] `uv run rag-worker ingerir <owner/repo> --reprocessar` gera o mapa de novo só a partir do disco, sem rede (comando).
- [ ] Passo manual: no `fabricaTransparencia` reprocessado, "Desenhe um diagrama do projeto para mim" recupera o mapa entre os trechos, e a resposta traz um diagrama com citação ao mapa, sem abstenção. Registrado em `docs/testes-manuais/`.
- [ ] Passo manual: três perguntas de "por quê", registradas antes de reprocessar, continuam citando as mesmas fontes A3 depois.
- [ ] O resumo A5 diz "do repositório", não "de o repositório", o que fecha a pendência "Português do ativo A5" (teste).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

Decisões para o `/plano`:

- O `tipo_fonte` do mapa: um valor novo (proposta: `mapa`) ou o `codigo`. Afeta a pendência "Mapa das rotas" da SPEC-036.
- A profundidade da árvore e os tetos de entradas, com o custo de embedding medido.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Domínio: o `tipo_fonte` do mapa e o link para a árvore no SHA.
- [ ] Prata: `_de_mapa` em `aplicacao/ativos.py`, com árvore, arquivos-chave, extensões e tetos.
- [ ] Correção do português do A5 em `_de_autoria`.
- [ ] Chroma e catálogo: o metadado e a contagem do ativo novo.
- [ ] Reprocessar o `fabricaTransparencia` e executar os passos manuais.
- [ ] Docs: `requisitos/funcionais.md` (RF07 e RF15), `arquitetura/visao-geral.md` e a memória.

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
