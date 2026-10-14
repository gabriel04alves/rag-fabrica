# SPEC-013: Painel de uso

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF16 (painel)
- **CBBs:** C4
- **ADRs relacionados:** ADR-0001
- **Depende de:** SPEC-002, SPEC-006
- **Marco:** Avaliação (2026-11-01)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O admin acompanha o uso numa página com os gráficos nativos do Streamlit e vê a lista das perguntas sem resposta, que são lacunas de documentação da Fábrica e alimentam o objetivo específico 6. O repositório trata o RF16 inteiro como Must, e a skill chama o painel de parte Should; por isso ele fica fora do caminho crítico.

## Fora do escopo

- Métricas da avaliação (SPEC-010 a SPEC-012).
- Feedback dos usuários (SPEC-018).

## Pronto quando

- [ ] A página Admin › Painel mostra as consultas por dia, por projeto e por classe recuperada, com gráficos nativos do Streamlit.
- [ ] A página lista as perguntas que terminaram em abstenção, com data e escopo.
- [ ] A página lê `consultas` só por casos de uso, que conferem o papel de admin no núcleo (teste).
- [ ] Nenhum e-mail aparece no painel (RNF04, teste).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Consultas agregadas por caso de uso
- [ ] Página Admin › Painel

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
