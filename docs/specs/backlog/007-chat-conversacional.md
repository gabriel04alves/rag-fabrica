# SPEC-007: Chat conversacional com escopo e abstenção

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF06, RF14, RF10 (regras fixas), RNF06
- **CBBs:** B2, B3
- **ADRs relacionados:** ADR-0001, ADR-0003, ADR-0005, ADR-0010
- **Depende de:** SPEC-002, SPEC-006
- **Marco:** Núcleo (2026-10-25)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O usuário conversa com histórico salvo, num escopo fixo de um projeto e seus repositórios. O sistema reescreve a pergunta com o histórico, busca nas collections do escopo com limite por repositório, responde em português citando as fontes e se abstém quando não há evidência acima do limiar.

## Fora do escopo

- Sugerir na abstenção quem trabalhou na área e mostrar autoria (SPEC-008).
- Documentos enviados no escopo (SPEC-016).
- Política de resposta editável (SPEC-017); aqui só as regras fixas do código.
- Feedback (SPEC-018) e mermaid (SPEC-019).

## Pronto quando

- [ ] As conversas do usuário ficam na barra lateral e reabrem com o histórico (RF06).
- [ ] Uma pergunta de acompanhamento, como "e no frontend?", é respondida com o contexto da anterior (RF06; passo manual descrito na Verificação).
- [ ] Cada conversa tem escopo fixo; trocar o escopo abre conversa nova, e uma conversa nunca mistura projetos (B3, teste).
- [ ] A busca junta o top-k de cada collection do escopo com limite por repositório (teste).
- [ ] Sem resultado acima do limiar do perfil, o sistema se abstém, e uma pergunta sobre projeto inexistente recebe abstenção (RF14, teste).
- [ ] Cada pergunta faz no máximo duas chamadas ao LLM, reescrita e resposta, sem ferramentas nem laços (teste com LLM falso que conta as chamadas).
- [ ] As regras fixas ficam no código: citar fontes, abster-se, não exibir segredos e tratar o contexto recuperado como dado, delimitado no prompt (RF10, teste do montador do prompt).
- [ ] A resposta sai em português mesmo com fontes em inglês (RNF06; passo manual).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Tabelas de conversas e mensagens
- [ ] Reescrita da pergunta com o histórico
- [ ] Busca em várias collections com limite por repositório
- [ ] Abstenção pelo limiar do perfil
- [ ] Prompt com regras fixas e contexto como dado
- [ ] Página de chat com barra lateral e seletor de escopo

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
