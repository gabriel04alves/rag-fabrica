# SPEC-048: Polimento antes do congelamento: citação dentro de código, linha do tempo e trechos da abstenção

- **Status:** Abandonada (2026-11-22): o humano não congela as implementações antes da avaliação (roadmap de 2026-11-22, segundo); as três pendências seguem abertas em `memoria/pendencias.md`, como limitação ou trabalho futuro
- **Tipo:** fix
- **Requisitos:** RF12, RF14, RF16, RNF03
- **CBBs (KM):** B4, B5
- **ADRs relacionados:** ADR-0017, ADR-0026 (Proposto)
- **Depende de:** `pendência: Contagem de commits e link da linha do tempo`
- **Marco:** Avaliação (cerca de 2026-11-08, a confirmar com o orientador)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Os três defeitos que as pendências mandam corrigir antes da rodada são resolvidos, para que o índice e o comportamento congelados na SPEC-010 já os tragam: números entre colchetes dentro de código deixam de virar citação, a linha do tempo não contradiz o link que cita, e a abstenção pelo limiar guarda os trechos mais próximos.

## Fora do escopo

- A pendência "Qualidade da resposta" (consulta 48): ajustes amplos nas `INSTRUCOES` e na organização da resposta. Fica como limitação, salvo decisão do humano no `/plano`.
- Outras mudanças de prompt, de recuperação ou do fluxo agêntico.
- A reingestão final dos três projetos, que fica na SPEC-004.

## Pronto quando

- [ ] Um `[120, 200, 150]` dentro de um bloco ou trecho de código sai intacto, e as citações fora do código continuam renumeradas, nos dois modos (pendência "Citação dentro de código"; teste com a resposta da consulta 33).
- [ ] O texto e o rótulo da linha do tempo seguem a decisão da pendência "Contagem de commits e link da linha do tempo". A recomendação é dizer "em todos os ramos". Se o texto mudar, o `visao-geral.md` registra que vale depois de reingerir (teste).
- [ ] Na abstenção pelo limiar, `consultas` grava os top-k recuperados com a distância, separados dos trechos usados, e o painel mostra as classes deles (pendência "Trechos da abstenção pelo limiar"; teste).
- [ ] O hash das `INSTRUCOES` registrado em `consultas` muda só se o texto do prompt mudar, e a spec registra o hash novo.
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Renumeração das citações que ignora código (`com_fontes`)
- [ ] Texto da linha do tempo conforme a pendência
- [ ] Top-k na abstenção pelo limiar (migração e painel)
- [ ] Docs

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- Criada no roadmap de 2026-10-30 (segundo). Junta três pendências pequenas que pedem correção antes da rodada, numa só entrega, para economizar ciclos.
- Depois do merge, recomenda-se um `/release` para que o commit avaliado na SPEC-010 seja uma tag (RNF03).
