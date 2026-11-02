# SPEC-053: Registro do armazenamento de dados

- **Status:** Concluída (2026-11-02)
- **Tipo:** docs
- **Requisitos:** RNF07, RNF04, RNF05, RF18; toca RF03, RF15, RF16 e RF19 (entrega só de documentação)
- **CBBs (KM):** —; objetivo: descrever a instanciação (onde cada dado vive, para que serve e quem o usa) para a operação no servidor e para o Cap. 4
- **ADRs relacionados:** ADR-0003, ADR-0008, ADR-0009, ADR-0011, ADR-0012, ADR-0017, ADR-0023, ADR-0027
- **Depende de:** nada
- **Marco:** Texto (meados de novembro)
- **Branch:** `docs/053-registro-armazenamento-dados`
- **PR:** #55

## Objetivo

Um documento de arquitetura, `docs/arquitetura/dados.md`, registra cada lugar onde o sistema guarda dados: clones, JSON de issues, PRs e autores, documentos enviados, camada prata, chunks e collections do Chroma, tabelas do SQLite, pesos dos modelos, logs e `.env`. Para cada um, diz o que é, onde fica, para que serve e quem o escreve e lê. Serve ao Gabriel para operar o servidor e escrever o Cap. 4, e a quem assumir o sistema depois.

## Contexto

Pedido do humano no roadmap de 2026-11-02, ao avaliar Postgres e um armazenamento de objetos para o deploy. As duas trocas ficaram como trabalhos futuros (ver "Fora do roadmap" em [`specs/README.md`](../README.md)). O que existe hoje está espalhado: a tabela "Camadas de dados" de [`visao-geral.md`](../../arquitetura/visao-geral.md), os tamanhos de [`capacidade.md`](../../arquitetura/capacidade.md), o backup de [`operacao-servidor.md`](../../processo/operacao-servidor.md) e as migrações.

## Fora do escopo

- Trocar o SQLite pelo Postgres ou a camada bruta por um armazenamento de objetos: trabalhos futuros, com ADR se voltarem.
- Mudar o Compose (diretório do host no lugar do volume nomeado) ou criar um comando de backup: sugestão do roadmap de 2026-11-02, não aprovada.
- Alterar código, migrações, nomes de tabela ou metadados de chunk. Divergência entre o código e um documento vai para "Desvios e notas" como sugestão.
- Repetir os números de `capacidade.md`: o documento novo aponta para lá.

## Pronto quando

- [x] `docs/arquitetura/dados.md` existe, está no mapa de `docs/README.md` e recebe links de `visao-geral.md` (a seção "Camadas de dados" vira resumo), `capacidade.md` e `operacao-servidor.md`.
- [x] Cobre cada armazenamento: clones, `<nome>.discussoes.json`, `<nome>.autores.json`, originais, versões e partes dos documentos, camada prata em memória, collections do Chroma, cada tabela do SQLite, pesos dos modelos (volume `modelos`), logs dos contêineres e `.env`.
- [x] Para cada armazenamento, diz:
  - onde fica (caminho no volume);
  - o formato;
  - quem escreve e quem lê (app, worker, CLI de avaliação);
  - para que serve (caso de uso e requisito);
  - se pode ser refeito, e a partir de quê;
  - que dado sensível guarda (e-mail, segredo mascarado, usuário pseudônimo).
- [x] Descreve o chunk: o texto, o embedding, cada metadado gravado pelo adaptador do Chroma e a regra de nome da collection (com a revisão dos pesos).
- [x] Traz um diagrama mermaid do fluxo GitHub → camada bruta → camada prata → índice → resposta → `consultas`.
- [x] Descreve o ciclo de vida: o que a sincronização, a reindexação, a remoção de repositório, a remoção de documento e o expurgo de ramos apagam ou mantêm.
- [x] É conferido contra o código: toda tabela criada nas migrações e todo metadado de chunk gravado pelo adaptador do Chroma aparecem no documento. O comando de conferência fica registrado na spec.
- [x] O vocabulário segue o guia [`conceitos.md`](../../memoria/conceitos.md), e o `grep` de termos proibidos da skill `tcc-rag-fabrica` não acha violação no arquivo novo.
- [x] `git diff --stat dev` mostra só arquivos de `docs/`.

## Plano

Entrega só de documentação: nenhum pacote, porta, adaptador, tabela, migração ou contrato do import-linter muda. Serve ao RNF07 (manutenibilidade: quem assume o sistema sabe onde está cada dado) e ao Cap. 4 (descrição da instanciação, DSR). Não instrumenta CBB nem mexe em métrica da avaliação; registra, para a RF19, que o índice congelado e o `consultas` são os dados que a avaliação lê.

**Fontes no código (só leitura):** as 23 migrações de `adaptadores/sqlite/migracoes/`, os repositórios de `adaptadores/sqlite/`, `adaptadores/chroma.py` (`_metadados` e o nome da collection), `adaptadores/git.py`, `adaptadores/github/`, `adaptadores/documentos/`, `composicao/settings.py` e `factories.py` (caminhos e `RAG_DIR_DADOS`), `docker/compose.yaml` (volumes `dados` e `modelos`, `HF_HOME`) e os casos de uso de remoção, reindexação, sincronização e expurgo de ramos.

**Estrutura de `docs/arquitetura/dados.md`:** (1) visão geral com tabela-resumo e diagrama mermaid GitHub → camada bruta → camada prata → índice → resposta → `consultas`; (2) camada bruta: clones, `.discussoes.json`, `.autores.json`, documentos (originais, versões e partes); (3) camada prata em memória; (4) Chroma: collections, regra de nome com a revisão dos pesos, o chunk e cada metadado; (5) SQLite: uma linha por tabela viva, agrupadas por contexto; (6) pesos dos modelos, logs e `.env`; (7) dados sensíveis (RNF04, RNF05, RF18, RF13); (8) ciclo de vida. Cada armazenamento traz os seis campos do "Pronto quando". Números de tamanho só por link a `capacidade.md`.

**Verificação:**

- Conferência contra o código (registrada aqui e rodada no `/verificar`):

  ```sh
  for t in $(grep -hoP "CREATE TABLE \K\w+" src/rag_fabrica/adaptadores/sqlite/migracoes/*.sql | grep -v _nova | sort -u); do grep -q "\`$t\`" docs/arquitetura/dados.md || echo "falta tabela $t"; done
  for m in $(sed -n '/^def _metadados/,/return metadados/p' src/rag_fabrica/adaptadores/chroma.py | grep -oP '"\K[a-z_]+(?=")' | sort -u); do grep -q "\`$m\`" docs/arquitetura/dados.md || echo "falta metadado $m"; done
  ```

  Saída vazia passa. Tabela temporária de migração (`repositorios_nova`) e tabela removida por migração posterior são citadas como tal.
- `grep` de termos proibidos da skill `tcc-rag-fabrica` no arquivo novo.
- `git diff --stat dev` só com `docs/`.
- Links: `visao-geral.md`, `capacidade.md`, `operacao-servidor.md` e `docs/README.md` apontam para o arquivo novo.

**Riscos:** o documento envelhecer com a próxima migração (mitigação: a conferência acima vira o roteiro de atualização, anotado no próprio documento); descrever o que o código não faz (mitigação: cada afirmação de ciclo de vida citada pelo caso de uso); divergência achada no código vai para "Desvios e notas", sem corrigir.

**ADRs propostos:** nenhum. **Dependência nova:** nenhuma.

## Tarefas

1. [x] Levantar os armazenamentos no código (migrações, `sqlite/`, `chroma.py`, `git.py`, `github/`, `documentos/`, composição, Compose) e o ciclo de vida nos casos de uso; anotar divergências em "Desvios e notas".
2. [x] Escrever `docs/arquitetura/dados.md`: visão geral, tabela-resumo e diagrama.
3. [x] Escrever as seções por armazenamento: camada bruta, camada prata, Chroma com o chunk, SQLite, modelos, logs e `.env`, dados sensíveis.
4. [x] Escrever o ciclo de vida: sincronização, reindexação, remoção de repositório e de documento, expurgo de ramos.
5. [x] Reduzir "Camadas de dados" de `visao-geral.md` a resumo com link; ligar `capacidade.md`, `operacao-servidor.md` e `docs/README.md`.
6. [x] Rodar a conferência contra o código, o `grep` de termos e o `git diff --stat dev`.
7. [x] Correção da verificação de 2026-11-02: acrescentar **Para quê** à camada prata, aos pesos do embedder e aos logs.
8. [x] Revisão acadêmica: corrigir no ciclo de vida do `dados.md` a frase que dizia que nada apaga `feedback`.

## Verificação

**2026-11-02, commit `9137c81`** (refeita depois da revisão acadêmica, que corrigiu a frase sobre `feedback`). Resultado: **todos os critérios passaram.** A rodada anterior (`7587613`) falhou no critério 3, corrigido na tarefa 7.

| Critério | Como | Resultado |
| --- | --- | --- |
| 1. Arquivo, mapa e links | `grep -c 'dados\.md'` em `docs/README.md` (1), `visao-geral.md` (4), `capacidade.md` (1), `operacao-servidor.md` (1); "Camadas de dados" virou resumo | Passou |
| 2. Cobre cada armazenamento | `grep -F` de cada item (clones, os dois JSON, partes, `documentos_versoes`, camada prata, collections, `/modelos`, logs, `.env`) | Passou: nenhum faltando |
| 3. Os seis campos por armazenamento | `awk` por seção. Todas têm Onde, Escreve, Para quê, Refeito e Dado sensível; o SQLite traz os campos por tabela. O formato do índice, dos logs e do `.env` está na tabela-resumo | Passou |
| 4. O chunk | Seção "O chunk" (texto, embedding, id, metadados) e regra de nome com a revisão dos pesos | Passou |
| 5. Diagrama mermaid | 1 bloco `mermaid` do GitHub até `consultas` | Passou |
| 6. Ciclo de vida | Tabela com as 5 operações | Passou |
| 7. Conferência contra o código | Script do Plano | Passou: saída vazia |
| 8. Vocabulário e `grep` de termos | `grep` das linhas 124 e 130 da skill em `dados.md` | Passou: 0 ocorrências |
| 9. Só `docs/` | `git diff --name-only dev \| grep -vc '^docs/'` | Passou: 0 |

```text
1526 passed, 4 deselected, 5 warnings in 84.80s (0:01:24)
Contracts: 16 kept, 0 broken.
```

## Revisão acadêmica

**2026-11-02, commit `e520ca5`.**

**CBBs e objetivo:** a spec não atribui CBB, e a revisão confirma que não deve atribuir. A entrega serve a RNF07, RNF04, RNF05 e RF18 e, no texto, descreve a instanciação de KM A4 (o sistema como ferramenta de KM) e de KM B3 (classes, metadados e permissão por projeto). Avança o objetivo de documentar a instanciação para o Cap. 4, na etapa de demonstração da DSR. Está fora do caminho crítico da avaliação.

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| Rastreio, escopo, vocabulário, taxonomia (#1, #4, #7) | Sem ressalva | — |
| Avaliação e `responder` (#3, #5) | Não se aplicam: a entrega não toca o `responder` | — |
| `dados.md` dizia que nada apaga `feedback` | Ajustar nesta entrega | Tarefa 8 |
| Retenção de `consultas`, `conversas` e `mensagens` (RNF04) | Registrar como pendência | `pendencias.md`, "Retenção dos dados pessoais" |
| Dados da avaliação fora do `dados.md` (SPEC-004, 010, 011) | Registrar como pendência | `pendencias.md`, "`dados.md` e a avaliação" |
| Três divergências do código (`alterada_por`, clone, collections antigas) | Registrar como pendência | `pendencias.md`, "Três divergências do código" |

**Para o texto:**
- Cap. 4, instanciação: a tabela-resumo e o diagrama do fluxo mostram onde cada dado vive e que só o worker escreve no índice. O ciclo de vida mostra o que é refeito (clone, índice) e o que não é (`catalogo.db`, original dos documentos).
- Cap. 4, ética e privacidade: a tabela de dados sensíveis (e-mail só em quatro tabelas, pseudônimo no log, segredo mascarado antes do embedding). A retenção sem prazo é uma delimitação a declarar.
- Pergunta provável da banca: como fica a LGPD e o apagamento de dados de usuário.

## Desvios e notas

- Sugestão do roadmap de 2026-11-02, não aprovada: montar o volume `dados` num diretório escolhido do host (`RAG_DADOS_DIR`) e um `rag-worker backup` que copie o SQLite pela API de backup online, sem parar o app.
- Levantamento (tarefa 1), divergências do código com os documentos, sem correção no código:
  - `agenda_sincronizacao.alterada_por` guarda o `usuario.id`, que é o e-mail do admin (`aplicacao/gestao/sincronizacao.py:83`). A seção "Camadas de dados" de `visao-geral.md` dizia que o e-mail só fica em `usuarios`, `jobs.solicitado_por` e `projetos_usuarios`. `dados.md` registra os quatro. Sugestão: gravar o pseudônimo, ou aceitar como auditoria, como em `jobs`.
  - `inventario` e `inventario_ramos` ficam depois da remoção do repositório, e a linha de `repositorios` também fica, com `sha`, `colecao` e `ingerido_em` nulos (`catalogo/repositorios.py:89`). A camada bruta fica no disco (`remocao.py`). Não há caso de uso que apague o clone; a limpeza é manual.
  - A reindexação não apaga as collections do embedder anterior (`reindexacao.py`, SPEC-033). Elas ocupam disco até uma remoção manual.
- Tarefa 5: a linha da camada prata de `visao-geral.md` ficou inteira, porque detalha os ativos e `dados.md` aponta para ela; as linhas da bruta, do índice e do operacional viraram resumo com link. Em `operacao-servidor.md`, a frase do backup dizia que toda a camada bruta se refaz; passou a ressalvar o original dos documentos enviados, que só existe no volume.
