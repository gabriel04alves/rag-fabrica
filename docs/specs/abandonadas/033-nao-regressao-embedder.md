# SPEC-033: Checagem de não regressão do embedder local contra o Gemini

- **Status:** Abandonada (2026-10-30: item 2 da ordem de corte, na fase de finalização; o EmbeddingGemma 2 fica justificado pela literatura, ADR-0023)
- **Tipo:** test
- **Requisitos:** RF19 (mesma recuperação do `responder`), RF08, RNF03
- **CBBs:** B2, Avaliação
- **ADRs relacionados:** ADR-0003, ADR-0020, ADR-0023
- **Depende de:** SPEC-004, SPEC-032, `pendência: Validação do embedder sem vazamento`
- **Marco:** Avaliação (2026-11-05)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Antes de congelar o índice avaliado, conferir que o embedder local da SPEC-032 não piora a recuperação em relação ao `gemini-embedding-2`. A checagem mede Recall@k e MRR só da recuperação, com o mesmo chunking e os mesmos SHAs, e registra a escolha do embedder no ADR-0023. É uma checagem de não regressão, não um resultado da tese (decisão do humano no roadmap de 2026-10-21).

## Fora do escopo

- Comparar embeddings como pergunta de pesquisa ou como resultado do Cap. 5: segue em "Fora do escopo" dos requisitos.
- Gerar respostas, chamar o juiz ou calcular métricas do RAGAS (SPEC-010 e SPEC-011).
- Comparar chunkings, top-k ou limiares.
- Calibrar o limiar de abstenção (pendência "Calibração do limiar sem vazamento", SPEC-010).
- Outros embedders além do `gemini-embedding-2`, do EmbeddingGemma 2 e do Harrier-0.6b.

## Pronto quando

- [ ] Um comando da CLI de avaliação roda só a recuperação do `responder` (mesma função, histórico vazio) sobre o conjunto de perguntas escolhido, uma vez por embedder, e guarda os trechos recuperados de cada pergunta (RF19, teste).
- [ ] Os índices comparados têm os mesmos SHAs, o mesmo chunking e os mesmos documentos. O comando recusa rodar se divergirem (RNF03, teste).
- [ ] Recall@k e MRR no nível do ativo são calculados das saídas guardadas, por embedder e por categoria do RF08, com a regra do golden: qualquer versão do mesmo caminho conta como acerto (teste). A função de cálculo fica no módulo de avaliação, para a SPEC-031 reaproveitar.
- [ ] O relatório registra o embedder, a revisão dos pesos, a dimensão, os SHAs, o conjunto de perguntas e a latência do embedding da consulta (RNF03).
- [ ] O critério de não regressão (por exemplo, Recall@k do local não abaixo do Gemini menos uma margem) é fixado antes de rodar e fica no relatório (passo manual).
- [ ] A decisão (EmbeddingGemma 2, Harrier ou volta ao Gemini) fica registrada no ADR-0023, e o embedder do índice avaliado é congelado para a SPEC-010.
- [ ] `uv run lint-imports` passa (RNF01) e os testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Comando de recuperação por embedder na CLI de avaliação
- [ ] Conferência de SHAs, chunking e documentos entre os índices
- [ ] Recall@k e MRR das saídas guardadas
- [ ] Relatório e registro no ADR-0023

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- Vazamento: escolher o embedder pelo golden e avaliar no mesmo golden infla os resultados. A pendência "Validação do embedder sem vazamento" decide entre um conjunto separado (o mesmo da calibração do limiar, por exemplo) e o golden com a delimitação declarada.
- O índice Gemini dos três projetos precisa existir. A cota de 1.000 textos por dia continua valendo para ele: reaproveitar as collections guardadas pela SPEC-032 ou indexar em lotes diários.
- Se o tempo apertar, a checagem roda num só projeto, e a delimitação fica no relatório.
- Roadmap de 2026-10-25 (segundo): é o primeiro corte do método. Se o prazo apertar, sai inteira, e o EmbeddingGemma 2 (ADR-0023, aceito) fica no texto como escolha justificada pela literatura, sem checagem. A recuperação conferida é a mesma função de busca nos dois modos; o `/plano` decide se basta a busca do modo simples ou se entra também a busca por classe dos especialistas.
