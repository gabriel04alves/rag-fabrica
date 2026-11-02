---
description: Planeja ou replaneja todas as entregas do projeto, com uma spec Rascunho por entrega em docs/specs/backlog/
argument-hint: "[ajuste desejado, opcional]"
allowed-tools: Bash(git status:*), Bash(git branch:*), Bash(git log:*), Bash(git remote:*), Bash(ls:*)
disable-model-invocation: true
---

# /roadmap

Planeje o roadmap de entregas do projeto. Ajuste pedido (vazio = planejar ou revisar o roadmap inteiro): $ARGUMENTS

Siga o `AGENTS.md`, `docs/processo/fluxo-de-entrega.md` e `docs/processo/gitflow.md`. Em conflito, vale o `AGENTS.md`.

## Contexto

- Branch atual: !`git branch --show-current`
- Mudanças locais: !`git status --short`
- Branches: !`git branch -a`
- Specs: !`ls docs/specs/backlog docs/specs/ativas docs/specs/finalizadas docs/specs/abandonadas`

## 1. Pré-condições

- O repositório precisa ter remoto `origin` e as branches `main` e `dev`. Se faltar alguma, pare e aponte a seção "Configuração inicial" de `docs/processo/gitflow.md`.
- A árvore precisa estar limpa. Se houver mudanças locais, mostre-as e pare.
- Se já estiver numa branch `docs/roadmap-*`, continue nela. Senão, só crie a branch depois da aprovação (passo 4).

## 2. Leia

1. `docs/memoria/estado.md` (prazos) e `docs/memoria/pendencias.md`.
2. `docs/requisitos/funcionais.md` e `docs/requisitos/nao-funcionais.md`, incluindo prioridade, CBB, "Fora do escopo" e "Bônus".
3. `docs/arquitetura/visao-geral.md` e `docs/adr/README.md`, mais os ADRs que pesarem na ordem das entregas.
4. `docs/specs/README.md` (roadmap atual), `docs/specs/template.md` e as specs das pastas `backlog/`, `finalizadas/` e `abandonadas/`.
5. A skill `tcc-rag-fabrica`, com `references/decisoes.md` (cronograma e ordem de corte), `references/contexto-academico.md` (objetivos e etapas da DSR) e `references/avaliacao.md`. Ela dá o porquê acadêmico; nos detalhes, valem os documentos do repositório. Se divergirem, aponte a divergência.

## 3. Monte a proposta

Regras:

- **Uma entrega = uma spec = uma branch = um PR.** Prefira fatias verticais, em que cada entrega deixa algo funcionando de ponta a ponta, a camadas isoladas.
- **Pequena:** até uns 10 critérios em "Pronto quando". Se passar disso, divida.
- **Primeira entrega:** scaffold com a fatia vertical (uv, import-linter, pytest, CI no GitHub Actions rodando `uv run pytest` e `uv run lint-imports` em PR para `dev` e `main`, ingestão de um repositório e uma pergunta respondida com citação), a menos que o roadmap já tenha passado dela.
- **Caminho crítico primeiro:** requisitos Must, golden e avaliação. Ordene por dependência e risco; cada spec lista em "Depende de" as anteriores de que precisa.
- **Marcos:** associe cada entrega a um marco de `estado.md` e do cronograma da skill (por exemplo, "Núcleo (2026-10-25)"). O bônus fica por último, no marco "Bônus", na ordem da skill. Respeite a ordem de corte.
- **Rastreio:** cada spec cita os RFs e RNFs e os CBBs do KM que eles atendem. Todo RF e RNF vigente cai em ao menos uma spec ou entra em "Fora do roadmap" com motivo. O que está em "Fora do escopo" dos requisitos não entra.
- **Critérios:** "Pronto quando" vem do "Aceite" dos requisitos e precisa ser verificável (teste, comando ou passo manual descrito).
- **Pendências:** pendência que bloqueia uma entrega entra em "Depende de" como `pendência: <nome>`. Não decida a pendência.
- **Replanejamento:**
  - Não mexa em specs de `finalizadas/` e `abandonadas/` nem em specs ativas (elas só existem nas branches abertas; confira as branches e a tabela do roadmap).
  - Spec do `backlog/` que sai do roadmap não é apagada: vai para `abandonadas/` com `Abandonada (motivo)`.
  - Spec `Aprovada` do backlog cujos critérios mudarem volta a `Rascunho`.
  - Número nunca é reaproveitado: spec nova recebe o maior NNN existente + 1, olhando as quatro pastas e as branches `*/NNN-*`.

Mostre ao humano:

- a tabela Ordem | Spec | Título | Tipo | Requisitos | CBBs (KM) | Depende de | Marco;
- a lista "Fora do roadmap", com motivos;
- a conferência de cobertura (RFs e RNFs sem spec, CBBs do KM implementados sem entrega);
- os riscos de prazo segundo o cronograma.

Pergunte com `AskUserQuestion`: Aprovar / Ajustar / Parar. Em "Ajustar", revise e mostre de novo. Nada é gravado antes de "Aprovar".

## 4. Grave (só depois da aprovação)

1. Atualize a `dev` (`git switch dev && git pull --ff-only`) e crie `docs/roadmap-AAAA-MM-DD`, com a data de hoje (se já existir, use o sufixo `-2`).
2. Para cada entrega nova, copie `docs/specs/template.md` para `docs/specs/backlog/NNN-slug.md`. O slug é curto, em kebab-case, em português e sem acento.
   - Preencha: Status `Rascunho`, Tipo, Requisitos, CBBs, ADRs relacionados, Depende de, Marco, Objetivo, Fora do escopo, Pronto quando e Tarefas preliminares (escreva "preliminares; o `/plano` refina").
   - Deixe Branch, PR, Plano, Verificação e Revisão acadêmica como estão no template.
3. Atualize a tabela "Roadmap" e a lista "Fora do roadmap" em `docs/specs/README.md`. O link aponta para o arquivo na pasta atual.
4. Em `docs/memoria/estado.md`: "Próximo passo" passa a ser `/plano NNN` da primeira entrega elegível, e o Histórico ganha uma linha.
5. Faça o commit (`docs: plan the delivery roadmap` ou `docs: revise the delivery roadmap`), com a atribuição padrão do Claude Code.

## 5. Termine

Resuma: quantas entregas há por marco, qual é a primeira elegível e os riscos. Próximo: `/pr` para abrir o PR do roadmap; depois da revisão, `/merge`; então `/plano NNN`.
