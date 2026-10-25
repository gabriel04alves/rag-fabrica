# SPEC-044: Ramo nomeado na pergunta: busca restrita ao ramo e aviso de onde o conteúdo está

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF06, RF12, RF14, RNF03; toca RF07
- **CBBs:** B2, C1
- **ADRs relacionados:** [ADR-0017](../../adr/0017-ingerir-todos-os-ramos.md), [ADR-0025](../../adr/0025-modo-multiagente-implementacao-propria.md) (Proposto)
- **Depende de:** SPEC-024, SPEC-039
- **Marco:** Lapidação do RAG agêntico (2026-10-28)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Quem pergunta por um ramo ("o que já tem desenvolvido na dev?") recebe a resposta sobre o conteúdo desse ramo, com citações, em vez de uma abstenção. Se o ramo não tem a evidência, a resposta diz onde ela está. A entrega mexe só na recuperação e não muda o índice: os chunks de código e de documentação já guardam a lista `ramos`.

Veio da divisão da SPEC-043 no roadmap de 2026-10-25 (segundo). Corrige a limitação do passo manual da SPEC-039, em que duas perguntas sobre o `dev` do `fabricaTransparencia` saíram como abstenção errônea.

## Fora do escopo

- Classes de ramo (principal, integração, em andamento), o limite de 5 ramos em andamento, o expurgo e a prioridade do principal na busca: ficam na SPEC-043, com o ADR-0027.
- Guardar o ramo nos chunks de commit, PR e issue, e filtrar a trajetória (A3) de um ramo: SPEC-043, porque muda o índice.
- Reindexar ou mudar a ingestão.
- O orquestrador escolher o ramo: o reconhecimento fica no núcleo, como o escopo (os agentes não escolhem o repositório, ADR-0025).

## Pronto quando

- [ ] O nome oficial do ramo é normalizado num ponto só do núcleo: `origin/dev`, `DEV` e `dev` são reconhecidos como o mesmo ramo, e toda saída (rótulo, texto, registro, mensagem de ausência) mostra o nome como no GitHub, com a caixa original (teste).
- [ ] Se a pergunta nomeia um ramo do catálogo do escopo, a busca de código e de documentação fica restrita aos chunks que trazem esse ramo em `ramos`, no modo simples e no agêntico (teste com o índice falso e com o Chroma real em `tmp_path`).
- [ ] A resposta descreve o que o ramo tem, com as citações rotuladas pelo ramo quando ele não é o padrão (RF12; teste).
- [ ] Se o ramo nomeado não tem evidência abaixo do limiar, a resposta diz em que ramo o conteúdo existe, ou que o ramo existe e não tem o conteúdo, ou que o ramo não existe no repositório, em vez de só se abster. O registro continua marcando abstenção quando não há evidência no ramo (RF14; teste).
- [ ] A consulta registra o ramo reconhecido (RNF03; teste e migração).
- [ ] Passo manual no `fabricaTransparencia`: "O que já tem desenvolvido na dev do repo?" e "Desenhe um diagrama do projeto com base no que está rodando na dev" descrevem o conteúdo do `dev`, com citações; uma pergunta sobre um ramo inexistente recebe o aviso.
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Normalização do nome do ramo no domínio
- [ ] Reconhecimento do ramo na pergunta, contra os ramos do catálogo do escopo
- [ ] Filtro por ramo na busca (`IndiceVetorial` e adaptador Chroma), nos dois modos
- [ ] Aviso de onde o conteúdo está e registro do ramo na consulta
- [ ] Docs e passo manual

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- Pontos para o `/plano`, herdados da SPEC-043:
  - o Chroma aceita filtro por lista (`$contains` no metadado `ramos`) ou é preciso outro formato;
  - a pergunta reescrita com histórico ("e na dev?") também precisa reconhecer o ramo;
  - nomes de integração variam (`dev`, `Dev`, `develop`, `development`), e a pergunta pode usar um nome que o repositório não tem.
- Entra antes do congelamento da SPEC-010 porque muda as respostas avaliadas (F1). Se não fechar até 2026-10-28, vai para depois da avaliação, e a abstenção errônea em perguntas que nomeiam um ramo fica como limitação no texto (ordem de corte).
