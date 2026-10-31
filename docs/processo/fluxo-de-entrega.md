# Fluxo de entrega

Toda entrega passa pelos mesmos commands, do plano ao merge. Eles ficam em [`.claude/commands/`](../../.claude/commands/) e são chamados por você no Claude Code; o agente não os dispara sozinho. As regras de branch, commit, PR e release estão em [`gitflow.md`](gitflow.md), e a decisão no [ADR-0014](../adr/0014-fluxo-de-entrega-gitflow.md).

Uma entrega é uma spec, uma branch e um PR.

```mermaid
flowchart LR
    roadmap["/roadmap"] --> plano["/plano NNN"]
    plano -- "você aprova a spec" --> impl["/implementar"]
    impl --> verif["/verificar"]
    verif -- "critério falhou" --> impl
    verif -- "tudo passou" --> rev["/revisar"]
    rev -- "ajuste combinado" --> impl
    rev -- "alinhada à tese" --> pr["/pr"]
    pr -- "revisão pede mudança" --> impl
    pr -- "revisão ok" --> merge["/merge"]
    merge -- "próxima spec" --> plano
    merge -- "marco fechado" --> release["/release"]
    release --> merge
```

## Commands

| Command | Quando rodar | O que faz | Sai com |
| --- | --- | --- | --- |
| `/roadmap [ajuste]` | No início do projeto e a cada replanejamento | Propõe a lista ordenada de entregas, com requisitos, CBBs, dependências e marcos; grava depois da sua aprovação | Branch `docs/roadmap-*`, uma spec `Rascunho` por entrega em `backlog/` e o índice atualizado |
| `/plano [NNN]` | Para começar a próxima entrega | Cria a branch, move a spec para `ativas/`, detalha Plano e Tarefas e pede aprovação | Spec `Aprovada` e PR em rascunho para a `dev` |
| `/implementar` | Até as tarefas acabarem, em uma ou várias sessões | Executa as tarefas em ordem, com teste e um commit por tarefa | Tarefas marcadas, `estado.md` atualizado e push |
| `/verificar` | Com as tarefas feitas | Roda testes, `lint-imports` e cada critério de "Pronto quando", sem corrigir nada | Seção "Verificação" com a evidência |
| `/revisar [foco]` | Com a verificação passando | Usa a skill `tcc-rag-fabrica` para conferir a entrega contra a tese e pondera os pontos com você | Seção "Revisão acadêmica" com as decisões |
| `/pr [nota]` | Com verificação e revisão feitas | Encerra a spec em `finalizadas/` e deixa o PR pronto para revisão | PR pronto, com evidência e revisão no corpo |
| `/merge [N]` | Com o PR revisado e os checks verdes | Faz o merge com merge commit e limpa a branch; na `main`, cria a tag e realinha a `dev` | `dev` ou `main` atualizada |
| `/release [vX.Y.Z]` | Ao fechar um marco | Abre o PR da `dev` para a `main`, com as notas | PR de release; depois, `/merge` |
| `/hotfix <defeito>` | Para defeito urgente na `main` | Cria `hotfix/NNN-slug`, uma spec curta em `ativas/` e um PR em rascunho para a `main` | Segue o ciclo a partir do `/implementar` |

## Pastas e status

A pasta da spec diz onde a entrega está; o campo Status dá o detalhe.

| Pasta | Significa | Status possíveis | Quem move |
| --- | --- | --- | --- |
| [`backlog/`](../specs/backlog/) | Planejada, ainda sem branch | `Rascunho`, `Aprovada` | `/roadmap` cria |
| [`ativas/`](../specs/ativas/) | Com branch e PR em rascunho abertos | `Rascunho`, `Aprovada`, `Em andamento` | `/plano` e `/hotfix` movem para cá |
| [`travadas/`](../specs/travadas/) | Pausada por decisão do humano, com branch e PR em rascunho abertos | `Em andamento`  | O humano pede; `/implementar` devolve para `ativas/` |
| [`finalizadas/`](../specs/finalizadas/) | Verificada, revisada e encerrada | `Concluída` | `/pr` move para cá |
| [`abandonadas/`](../specs/abandonadas/) | Saiu do roadmap ou foi interrompida, com o motivo no Status | `Abandonada (motivo)` | `/roadmap` move para cá |

- As specs mudam de pasta só com `git mv`, pelos commands, para preservar o histórico.
- O índice do roadmap, em [`docs/specs/README.md`](../specs/README.md), acompanha as pastas. Todo command que move uma spec atualiza a linha dela.
- Na `dev` só aparecem `backlog/`, `finalizadas/` e `abandonadas/`: a entrega ativa vive na branch dela e no PR em rascunho, e a spec chega à `dev` já em `finalizadas/`, no merge. Para ver o que está em andamento, olhe os PRs em rascunho no GitHub.

## Portões humanos

O agente para e espera você em cinco pontos:

1. **Roadmap:** você aprova a lista de entregas antes de qualquer arquivo ser gravado.
2. **Spec:** no fim do `/plano`, Aprovar, Ajustar ou Parar. Sem `Aprovada`, o `/implementar` não começa.
3. **Decisões:** decisão de arquitetura vira ADR Proposto e uma linha em `pendencias.md`, e o agente pergunta antes de seguir.
4. **Revisão acadêmica:** no `/revisar`, cada ponto que pede decisão vira uma pergunta. Você escolhe entre ajustar nesta entrega, registrar como pendência, levar ao orientador ou aceitar com justificativa.
5. **PR e merge:** você (ou o orientador) revisa o PR no GitHub, e o merge só acontece quando você roda `/merge`.

## O que o `/revisar` confere

A revisão acadêmica usa a skill `tcc-rag-fabrica` para checar se a entrega serve à pesquisa, e não só se funciona:

- **Rastreio CBB → requisito → funcionalidade → métrica:** nada entra sem requisito, e o que entra tem métrica e dados para medi-la. O CBB é o do KM do IT-CMF (ADR-0030); as specs finalizadas usam os códigos da KAM, com a tradução em `.claude/skills/tcc-rag-fabrica/references/km-itcmf.md`, seção 5.
- **Regras do trabalho:**
  - RAG agêntico planejado: no máximo 9 chamadas ao LLM por pergunta, sem tool calling nativo, sem laço decidido pelo modelo e sem framework de agentes, com o modo simples como queda (ADR-0025);
  - taxonomia num `Enum` único, preservando o diferencial A3 e a configuração "agêntico sem A3";
  - avaliação pelo mesmo `responder`;
  - reprodutibilidade e segredos.
- **Escopo:** nada de "Fora do escopo" ou de decisão fechada reaberto; pendências marcadas com `PENDENTE:`.
- **Tese:** que objetivo específico e que etapa da DSR a entrega avança, o que ela rende para os capítulos 4 e 5 e que pergunta da banca ela abre.
- **Prazo:** posição no caminho crítico e na ordem de corte.

A revisão técnica do código é outro passo, opcional: `/code-review` antes do `/pr`.

## Situações comuns

| Situação | O que fazer |
| --- | --- |
| Retomar em outra sessão | Rode o command da etapa. Ele lê a spec e o `estado.md` e continua da primeira tarefa desmarcada |
| `/verificar` falhou | `/implementar` com a correção e `/verificar` de novo |
| `/revisar` combinou um ajuste | O ajuste vira tarefa; `/implementar` → `/verificar` → `/revisar` |
| A revisão do PR pediu mudança | `/implementar` devolve a spec para `ativas/`; depois `/verificar` → `/revisar` → `/pr` |
| Uma pendência bloqueia a spec | O `/plano` recusa e aponta a pendência. Feche-a (ADR ou decisão registrada) ou escolha outra spec |
| Replanejar | `/roadmap <ajuste>`. Mexe só no `backlog/`; spec retirada vai para `abandonadas/` como `Abandonada (motivo)` |
| Abandonar uma entrega em andamento | Feche o PR sem merge e apague a branch. Numa branch `docs/` a partir da `dev`, mova a spec de `backlog/` para `abandonadas/` com `Abandonada (motivo)`, e depois `/pr` e `/merge` |
| Merge feito pela interface do GitHub | Rode `/merge` mesmo assim: ele percebe o merge e só faz a limpeza (e, na `main`, a tag e o realinhamento) |
| Duas entregas ao mesmo tempo | Evite. Se acontecer, cada uma fica na sua branch, e um conflito no índice do roadmap se resolve mantendo as duas linhas |
