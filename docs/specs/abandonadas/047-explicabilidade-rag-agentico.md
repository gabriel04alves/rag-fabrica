# SPEC-047: Explicabilidade do RAG agêntico: papel e motivo de cada agente e das escolhas finas

- **Status:** Abandonada (2026-10-31): absorvida pela [SPEC-049](../finalizadas/049-capacidade-ingestao.md) como Parte B, por pedido do humano
- **Tipo:** docs
- **Requisitos:** objetivos específicos 2 (rastreio CBB → requisito) e 4 (recuperação com citação, proveniência e registro de uso); toca RF06, RF12, RF13, RF14, RF16, RNF09
- **CBBs:** B2, B4, C4, Suporte
- **ADRs relacionados:** [ADR-0025](../../adr/0025-modo-multiagente-implementacao-propria.md) e [ADR-0026](../../adr/0026-resposta-aberta-com-atribuicao-de-origem.md) (Propostos), ADR-0018, ADR-0027, ADR-0028
- **Depende de:** nada (a SPEC-045 ajuda, mas não bloqueia)
- **Marco:** Texto (meados de novembro de 2026)
- **Branch:** nenhuma; o trabalho segue na `feat/049-capacidade-ingestao`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Um documento em `docs/arquitetura/` explica o RAG agêntico como ele está no código: o que cada agente faz, com que entrada, saída e modelo, por que existe e por que a divisão é essa. Também dá o motivo de cada escolha fina e o ponto da literatura que a sustenta. É a base do Cap. 4: a justificativa de desempenho vem de trabalhos que já mostraram o ganho, e o texto a transpõe para o cenário da Fábrica. Pedido do humano no roadmap de 2026-10-30 (segundo): o RAG agêntico é o núcleo, e o foco passa a ser a explicabilidade, não a comparação entre os modos.

## Fora do escopo

- Comparar o modo simples com o agêntico por experimento (a SPEC-037 foi abandonada).
- Mudar código, prompts ou o teto de chamadas. Uma inconsistência achada entre o documento e o código vira sugestão nesta spec ou um `/hotfix`.
- Escrever o capítulo no Overleaf.
- Aceitar os ADR-0025 e 0026: é decisão do humano.

## Pronto quando

- [ ] Para cada papel (orquestrador, especialistas de código e mapa, documentação, porquê e autoria, compositor e verificador), o documento traz a função, a entrada, a saída, o papel e o modelo no mapa do perfil, as chamadas que consome dentro do teto de 9 e o motivo de existir. Cada item aponta o arquivo e a função do código (conferência lado a lado na Verificação).
- [ ] A divisão dos especialistas por classe da taxonomia (A1, A2, A3, A5) fica justificada como instanciação do constructo, com a ligação a cada CBB (B2, B4, C4).
- [ ] As escolhas finas têm o motivo e a origem (ADR, spec ou consulta do passo manual): o teto de 9 chamadas, as k vagas por especialista, a escalada única do verificador, `[n]` e `[geral]`, as duas vias de abstenção, o mapa como contexto fixo, a linha do tempo, a busca em duas etapas dos ramos, o ramo nomeado, o fallback só na sobrecarga e sem fallback na avaliação, e a queda para o modo simples com plano inválido.
- [ ] Um diagrama mermaid mostra o caminho de uma pergunta no modo agêntico, do `Perguntar` ao registro em `consultas` e `consultas_etapas`.
- [ ] Cada afirmação de ganho de desempenho aponta uma referência candidata da literatura marcada "a conferir". Nenhuma referência é inventada: sem fonte conhecida, o item fica como "procurar referência".
- [ ] Uma tabela de rastreio CBB → requisito → funcionalidade → métrica cobre os seis CBBs implementados e aponta a spec de avaliação que mede cada métrica.
- [ ] Uma seção reúne as delimitações que as pendências mandam "declarar no texto", cada uma com o link para a pendência, e outra reúne os trabalhos futuros (as specs abandonadas no roadmap de 2026-10-30, segundo, e as sugestões das specs).
- [ ] `visao-geral.md` aponta para o documento novo.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Levantar no código os papéis, prompts, modelos e chamadas (`aplicacao/multiagente/`, `aplicacao/chamadas.py`, `dominio/agentes.py`)
- [ ] Escrever papéis, divisão por classe e escolhas finas
- [ ] Diagrama do caminho de uma pergunta
- [ ] Referências candidatas, marcadas "a conferir"
- [ ] Rastreio CBB → métrica, delimitações e trabalhos futuros
- [ ] Link em `visao-geral.md`

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- Criada no roadmap de 2026-10-30 (segundo). Só mexe em documentos e cabe numa sessão com pouco recurso de máquina.
- Se a SPEC-034 mudar caminhos de arquivo depois, o `/plano` da 034 atualiza os apontamentos deste documento.
- **`/plano` da SPEC-049 (2026-10-31), pedido do humano:** as SPEC-047 e 049 viraram uma entrega e um documento só. Os critérios, o plano e as tarefas desta spec estão na Parte B da SPEC-049, ampliados com a revisão da documentação geral contra o código. Esta spec não tem branch nem PR próprios.
