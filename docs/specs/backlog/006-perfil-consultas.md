# SPEC-006: Perfil versionado e registro de consultas

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF16, RF09 (só a versão do perfil), RNF03, RNF04, RNF09
- **CBBs:** C4, Suporte
- **ADRs relacionados:** ADR-0005, ADR-0008
- **Depende de:** SPEC-001
- **Marco:** Núcleo (2026-10-25)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O `responder` passa a ler a configuração de um perfil versionado (modelo gerador, temperatura, top-k e limiar de abstenção), e toda consulta fica registrada com o que a avaliação e a analítica de uso (C4) precisam. A reprodutibilidade vale desde a primeira consulta.

## Fora do escopo

- Tela para editar o perfil e a política de resposta (SPEC-017); aqui o perfil inicial vem de uma semente, e uma versão nova é criada por caso de uso.
- Escolher o gerador definitivo (`pendência: Gerador`); a semente usa o modelo assumido, marcado com `PENDENTE:`.
- Painel de uso (SPEC-013).
- Definir a meta de latência do RNF09; aqui a latência só é medida.

## Pronto quando

- [ ] O perfil fica no SQLite com versões imutáveis; alterar um parâmetro cria a versão seguinte e nunca sobrescreve a anterior (teste).
- [ ] O `responder` usa o modelo, a temperatura, o top-k e o limiar da versão ativa do perfil (teste com portas falsas).
- [ ] Toda resposta gera uma linha em `consultas` com pergunta, escopo, ativos e classes recuperados, versão do perfil, modelo, latência e tokens (RF16, RNF03, RNF09, teste).
- [ ] `consultas` registra o embedder que gerou o índice consultado e, em cada trecho recuperado, o ramo citado e o blob, além do SHA (RNF03; revisão da SPEC-024, que trocou o modelo de embedding e passou a ingerir todos os ramos). A versão do perfil de indexação vem da SPEC-027 (ADR-0019) (teste).
- [ ] As consultas feitas depois de uma versão nova do perfil registram essa versão (teste).
- [ ] `consultas` guarda um id pseudônimo do usuário, nunca o e-mail (RNF04, teste).
- [ ] `consultas` guarda também o texto da resposta e as fontes citadas. Uma falha de geração vira uma linha com o erro, sem resposta, em vez de não deixar registro (C4, objetivo 6; vindo da revisão da SPEC-001, teste).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Entidade e tabela do perfil, com semente
- [ ] Caso de uso que cria versão do perfil
- [ ] `responder` lendo o perfil ativo
- [ ] Campos completos de `consultas` e id pseudônimo

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
