# ADR-0027: Ramos principais sempre ingeridos; os demais, só os cinco mais recentes

- **Status:** Aceito (2026-10-26)
- **Data:** 2026-10-25
- **Requisitos:** RF02, RF12, RF14, RF15, RNF02, RNF03
- **Origem:** passo manual da SPEC-039, com o humano
- **Altera:** [ADR-0017](0017-ingerir-todos-os-ramos.md) (Aceito), na parte "todos os ramos"; os commits continuam em discussão (ver a SPEC-043)

## Contexto

O ADR-0017 manda ingerir todos os ramos. Nos dados reais isso pesa e confunde:

- o `FabricaAD_backend` tem 56 ramos, quase todos de feature já fundidos ou abandonados;
- no `fabricaTransparencia`, `master` e `dev` têm 31 arquivos cada; o `feature/new-version` tem 89 arquivos, com o `docker-compose.yml`;
- perguntas sobre "o que tem na dev" saíram como abstenção, embora o `dev` esteja ingerido: a recuperação não conhece o ramo que a pergunta nomeia (SPEC-043);
- cada ramo a mais multiplica blobs, embeddings e a cota diária do provedor (pendência "Cota diária de embeddings").

O humano quer tratar o `main` ou `master` e o `dev` como o que o projeto é, e os demais como implementação em andamento.

## Decisão

Cada ramo do remoto tem uma classe:

| Classe | Quais | Ingestão | Resposta |
| --- | --- | --- | --- |
| Principal | o ramo padrão (`origin/HEAD`) e, se existirem, `main` e `master` | sempre | tem prioridade na busca e na citação |
| Integração | `dev`, `develop` e `development` (sem distinguir maiúsculas) | sempre | considerado junto com o principal |
| Em andamento | todos os outros | só os 5 de commit mais recente | só entra quando o principal e a integração não têm a evidência, e o texto e o rótulo dizem "em andamento" |

- **Expurgo automático:** a cada ingestão, o worker tira do índice os chunks que só existem em ramos fora do conjunto escolhido, e atualiza a lista de ramos dos chunks que continuam. O catálogo segue listando todos os ramos, com a classe e se o ramo está no índice.
- **Só o worker escreve** no Chroma, como hoje (AGENTS.md).
- **Registro (RNF03):** cada ingestão grava a classe de cada ramo e quais entraram ou saíram.

## Alternativas consideradas

- **Todos os ramos (ADR-0017):** índice completo, mas caro e ruidoso; o código de um ramo velho parece o atual.
- **Só principal e integração:** mais simples, mas perde o PR em aberto e o trabalho que só existe em feature (caso do `feature/new-version`).
- **Limite de idade em vez de contagem:** acompanha melhor repositórios parados, mas deixa o tamanho do índice sem teto.

## Consequências

- O índice cai em tamanho e em custo de embedding, o que ajuda a cota e o disco.
- Quem pergunta por um ramo fora do índice recebe a informação de que ele existe e não foi ingerido, em vez de uma abstenção muda.
- A SPEC-024 e a pergunta de "versões de ramos diferentes misturadas" (pendência de qualidade da SPEC-038) ficam menores, porque o ramo em andamento deixa de disputar o top-k com o principal.
- O ADR-0017 passa a **Substituído em parte por ADR-0027** se o humano aceitar; a skill `tcc-rag-fabrica` e `docs/arquitetura/visao-geral.md` acompanham.
- Muda o índice avaliado: entra antes do congelamento da SPEC-010 ou só depois da avaliação.
