# SPEC-053: Registro do armazenamento de dados

- **Status:** Rascunho
- **Tipo:** docs
- **Requisitos:** RNF07, RNF04, RNF05, RF18; toca RF03, RF15, RF16 e RF19 (entrega só de documentação)
- **CBBs (KM):** —; objetivo: descrever a instanciação (onde cada dado vive, para que serve e quem o usa) para a operação no servidor e para o Cap. 4
- **ADRs relacionados:** ADR-0003, ADR-0008, ADR-0009, ADR-0011, ADR-0012, ADR-0017, ADR-0023, ADR-0027
- **Depende de:** nada
- **Marco:** Texto (meados de novembro)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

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

- [ ] `docs/arquitetura/dados.md` existe, está no mapa de `docs/README.md` e recebe links de `visao-geral.md` (a seção "Camadas de dados" vira resumo), `capacidade.md` e `operacao-servidor.md`.
- [ ] Cobre cada armazenamento: clones, `<nome>.discussoes.json`, `<nome>.autores.json`, originais, versões e partes dos documentos, camada prata em memória, collections do Chroma, cada tabela do SQLite, pesos dos modelos (volume `modelos`), logs dos contêineres e `.env`.
- [ ] Para cada armazenamento, diz:
  - onde fica (caminho no volume);
  - o formato;
  - quem escreve e quem lê (app, worker, CLI de avaliação);
  - para que serve (caso de uso e requisito);
  - se pode ser refeito, e a partir de quê;
  - que dado sensível guarda (e-mail, segredo mascarado, usuário pseudônimo).
- [ ] Descreve o chunk: o texto, o embedding, cada metadado gravado pelo adaptador do Chroma e a regra de nome da collection (com a revisão dos pesos).
- [ ] Traz um diagrama mermaid do fluxo GitHub → camada bruta → camada prata → índice → resposta → `consultas`.
- [ ] Descreve o ciclo de vida: o que a sincronização, a reindexação, a remoção de repositório, a remoção de documento e o expurgo de ramos apagam ou mantêm.
- [ ] É conferido contra o código: toda tabela criada nas migrações e todo metadado de chunk gravado pelo adaptador do Chroma aparecem no documento. O comando de conferência fica registrado na spec.
- [ ] O vocabulário segue o guia [`conceitos.md`](../../memoria/conceitos.md), e o `grep` de termos proibidos da skill `tcc-rag-fabrica` não acha violação no arquivo novo.
- [ ] `git diff --stat dev` mostra só arquivos de `docs/`.

## Plano

Preenchido pelo `/plano`.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Levantar os armazenamentos no código: migrações, adaptadores `sqlite/`, `chroma.py`, `git.py`, `github/`, `documentos/armazem.py` e o Compose.
- [ ] Escrever `docs/arquitetura/dados.md`: visão geral e diagrama, uma seção por armazenamento, o chunk e o ciclo de vida.
- [ ] Reduzir a seção "Camadas de dados" de `visao-geral.md` a um resumo com link, e ligar `capacidade.md`, `operacao-servidor.md` e `docs/README.md`.
- [ ] Rodar a conferência contra o código e o `grep` de termos.

## Verificação

Preenchida pelo `/verificar`.

## Revisão acadêmica

Preenchida pelo `/revisar`.

## Desvios e notas

- Sugestão do roadmap de 2026-11-02, não aprovada: montar o volume `dados` num diretório escolhido do host (`RAG_DADOS_DIR`) e um `rag-worker backup` que copie o SQLite pela API de backup online, sem parar o app.
