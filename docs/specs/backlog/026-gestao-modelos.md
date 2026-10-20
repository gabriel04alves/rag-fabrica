# SPEC-026: Gestão dos modelos: provedores, Groq e ordem de fallback no Admin

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF09, RF11, RF19, RNF02, RNF03, RNF05
- **CBBs:** Suporte
- **ADRs relacionados:** ADR-0005, ADR-0018
- **Depende de:** SPEC-002, SPEC-006, `pendência: ADR-0018`
- **Marco:** Avaliação (2026-11-01)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O admin escolhe, numa página, quais provedores e modelos geram as respostas e em que ordem um substitui o outro quando a cota acaba. A Groq entra como segundo provedor, depois da Gemini. O chat continua respondendo quando a cota de geração de um provedor acaba, e cada consulta registra o modelo que respondeu.

## Fora do escopo

- Fallback de embeddings: trocar o modelo invalida o índice (ADR-0010), e a Groq não oferece embeddings. A cota de embeddings continua em `pendencias.md`.
- O juiz do RAGAS (SPEC-011).
- Provedores além de Gemini e Groq; a porta já permite acrescentá-los depois.
- Editar a chave de API pela tela.
- Roteamento por custo, latência ou tipo de pergunta.
- Escolher o gerador definitivo (`pendência: Gerador`).
- Temperatura, top-k, limiar e política de resposta na tela (SPEC-017).

## Pronto quando

- [ ] O adaptador `GeradorGroq` implementa a porta `Gerador`, e a `GROQ_API_KEY` fica só no `.env` e no `.env.example`, lida pela composição (RNF05, teste com cliente falso).
- [ ] Um caso de uso de admin grava a cadeia ordenada de pares (provedor, modelo), com ativar e desativar, numa versão nova do perfil, e confere o papel no núcleo (RF09, RF11, teste).
- [ ] A página Admin › Modelos mostra os provedores, se cada chave existe (nunca o valor) e a ordem, e permite reordenar, ativar, desativar e escolher o modelo (passo manual).
- [ ] Um erro de cota ou de indisponibilidade no modelo N passa ao N+1; um erro não temporário não passa (teste com geradores falsos).
- [ ] Se todos os modelos ativos falharem, o usuário recebe uma mensagem em português, e `consultas` ganha uma linha com o erro, sem resposta (RNF02, teste).
- [ ] `consultas` registra o provedor e o modelo que responderam e as tentativas que falharam (RNF03, teste).
- [ ] No modo avaliação, o `responder` usa só o primeiro modelo da cadeia, sem fallback, e a falha dele é propagada (RF19, teste).
- [ ] Com a Gemini desativada na cadeia, uma pergunta é respondida pela Groq em português e com ao menos uma fonte clicável (RF12, RNF06, passo manual).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Adaptador `GeradorGroq` (decidir entre `urllib` e o SDK, conforme o ADR-0018)
- [ ] Cadeia de modelos no perfil versionado e caso de uso de admin
- [ ] Geração com fallback no núcleo, desligada no modo avaliação
- [ ] Provedor, modelo e tentativas em `consultas`
- [ ] Página Admin › Modelos
- [ ] `.env.example`, composição e `visao-geral.md`

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- Corte se o Núcleo apertar: a cadeia fica fixa no `.env`, sem a página (alternativa do ADR-0018).
