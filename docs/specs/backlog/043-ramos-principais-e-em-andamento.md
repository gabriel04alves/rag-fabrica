# SPEC-043: Ramos principais sempre ingeridos, ramos em andamento limitados e expurgo automático

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF02, RF12, RF14, RF15, RNF02, RNF03; toca RF06, RF13
- **CBBs:** C1, C2, B2
- **ADRs relacionados:** [ADR-0027](../../adr/0027-ramos-principais-e-em-andamento.md) (Proposto), [ADR-0017](../../adr/0017-ingerir-todos-os-ramos.md), [ADR-0003](../../adr/0003-chromadb-collection-por-repositorio.md)
- **Depende de:** SPEC-024, SPEC-039
- **Marco:** a definir (F1: muda o índice; antes do congelamento da SPEC-010 ou depois da avaliação)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O principal (`main` ou `master`) e o `dev` de cada repositório são sempre ingeridos e têm prioridade na resposta. Os outros ramos são tratados como implementação em andamento: só os 5 mais recentes entram no índice, e o resto sai sozinho. Quem pergunta por algo que só existe num ramo em andamento, ou fora do índice, é informado de onde está.

## Contexto

Dois casos do passo manual da SPEC-039, no `fabricaTransparencia`, saíram como abstenção ("Não encontrei isso nos repositórios do escopo"):

- "Desenhe um diagrama do projeto com base no que está rodando na dev";
- "O que já tem desenvolvido na dev do repo?".

"Está rodando" e "tem desenvolvido" pedem o mesmo: o que existe naquele ramo. O ramo existe e foi ingerido. Conferido nos dados: o clone tem `origin/dev`, o catálogo o lista, e 166 chunks de código e 9 de documentação trazem `dev` em `ramos`. A falha é que a recuperação não conhece ramo:

- a pergunta não é ligada ao ramo que ela nomeia, e a busca é só semântica, sem filtro nem prioridade por ramo;
- os chunks de commit, PR e issue não guardam o ramo, então a trajetória do `dev` não se separa da dos outros;
- no `fabricaTransparencia`, `dev` e `master` têm os mesmos 31 arquivos (o último commit do `dev` é a fusão do `master`), e o `feature/new-version` tem 89, com o `docker-compose.yml`; a abstenção também não diz que há trabalho em outro ramo.

Outro dado: o `FabricaAD_backend` tem 56 ramos, e os repositórios usam `dev`, `Dev`, `develop` e `development`.

## Decisões abertas (propostas para o `/plano`)

| Tema | Proposta | Alternativa |
| --- | --- | --- |
| Quem é o principal | `origin/HEAD`, mais `main` e `master` se existirem (no `fabricaNeeds` o padrão é `development` e existe `main`) | só `origin/HEAD` |
| Nomes de integração | `dev`, `develop`, `development`, sem distinguir maiúsculas | só `dev` |
| "Últimos 5" | os 5 ramos em andamento de commit mais recente (`for-each-ref`) | por idade, sem teto |
| Commits e linha do tempo (A3) | continuam de todos os ramos: são baratos e dão a trajetória; só os arquivos seguem a regra | também limitar |
| Espaço no clone da camada bruta | medir antes; o grosso é o Chroma, e os objetos do git são compartilhados | apagar refs expurgadas |
| Ramo nomeado na pergunta | reconhecido pelo nome, contra os ramos do catálogo, no núcleo; compara sem `origin/` e sem distinguir maiúsculas, mas devolve sempre o nome oficial | o orquestrador identifica |

Se a proposta mudar a regra do ADR-0017, o humano aceita o ADR-0027 antes do `/plano`.

## Fora do escopo

- Sincronização incremental e agendada (SPEC-015); aqui o expurgo roda na ingestão que já existe.
- Escolher o ramo por usuário ou por projeto.
- Busca híbrida (SPEC-020) e mudança de chunking.
- Apagar repositórios ou documentos.

## Pronto quando

- [ ] Cada ramo do remoto tem classe (principal, integração ou em andamento), calculada no núcleo e gravada no catálogo junto com "está no índice" (teste com repositório git falso: `master` + `Dev` + 8 ramos de feature).
- [ ] A ingestão sempre indexa o principal e o de integração, e dos demais só os 5 de commit mais recente (teste).
- [ ] Expurgo: a ingestão seguinte remove do Chroma os chunks que só existem em ramos que saíram do conjunto e atualiza a lista de ramos dos chunks que ficam; um ramo apagado no remoto também sai (teste com Chroma real em `tmp_path`). Só o worker escreve.
- [ ] O registro da ingestão guarda a classe de cada ramo e os que entraram ou saíram (RNF03; teste), e a página de repositórios os mostra (`AppTest`).
- [ ] Na busca, o principal e o de integração vêm primeiro; o ramo em andamento só entra se eles não têm evidência acima do limiar, e o rótulo e o texto dizem "em andamento" com o nome do ramo (RF12; teste no `responder` simples e no multiagente).
- [ ] Se a pergunta nomeia um ramo (ex.: "o que já tem desenvolvido na dev?"), a busca fica restrita aos chunks desse ramo (`ramos`) e aos commits dele, e a resposta descreve o que o ramo tem e, quando for o caso, o que ele tem a mais ou a menos que o principal (teste com índice falso e com o Chroma real).
- [ ] Chunks de commit, PR e issue passam a guardar o ramo (ou os ramos) a que pertencem, para a trajetória de um ramo poder ser separada (teste e migração do metadado pela reindexação).
- [ ] Se a pergunta nomeia um ramo e ele não tem evidência, a resposta diz em que ramo o conteúdo existe, ou que o ramo existe e não está no índice, em vez de só abster (RF14; teste).
- [ ] Nome oficial do ramo: toda saída (rótulo, texto da resposta, registro, página de repositórios, mensagens de ausência) mostra o nome como no GitHub, sem `origin/` nem `refs/remotes/origin/`, com a caixa original (`Dev`, `feature/new-version`). A normalização fica num ponto só do núcleo, e a pergunta que digita `origin/dev` ou `DEV` é reconhecida como o mesmo ramo (teste).
- [ ] `ramo_citado` do chunk prefere principal, depois integração, depois o mais recente (teste).
- [ ] Reindexação: `rag-worker reindexar` aplica a regra aos repositórios já ingeridos, e o `--estimar` mostra quantos textos a nova regra poupa (comando).
- [ ] Passo manual no `fabricaTransparencia`: repetir "O que já tem desenvolvido na dev do repo?" e "Desenhe um diagrama do projeto com base no que está rodando na dev" e conferir que as respostas descrevem o conteúdo do `dev`, com citações; e perguntar pelo `feature/new-version` e conferir que vem rotulado "em andamento".
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Preenchido pelo `/plano`. Pontos a verificar: se o Chroma aceita filtro por lista (`$contains`) ou se vale gravar `em_principal` e `em_integracao` como booleanos no metadado; onde a classe do ramo é calculada (domínio, junto de `Ramo`); onde o rótulo "em andamento" entra (`Trecho.fonte`, já prevê `ramo_padrao`).

## Tarefas

- [ ] A definir no `/plano`.

## Verificação

Preenchida pelo `/verificar`.

## Revisão acadêmica

Preenchida pelo `/revisar`.

## Desvios e notas

- Altera a parte "todos os ramos" do ADR-0017 (Aceito); por isso o ADR-0027 nasce Proposto. Medir, com `rag-worker ingerir --estimar`, quanto a regra poupa de embeddings no `FabricaAD_backend` (56 ramos).
- Sugestão fora do escopo: oferecer no admin o limite de ramos em andamento (hoje 5, fixo).
