# SPEC-026: Gestão dos modelos no Admin: mapa de modelos por papel no perfil versionado

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF09, RF11, RF19, RNF03, RNF05
- **CBBs:** Suporte
- **ADRs relacionados:** ADR-0005, ADR-0018, ADR-0021, [ADR-0025](../../adr/0025-modo-multiagente-implementacao-propria.md) (Proposto)
- **Depende de:** SPEC-042, `pendência: ADR-0018`
- **Marco:** Complementos
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O admin escolhe numa página o modelo de cada papel (reescrita, orquestrador, especialistas, compositor, verificador e o modo simples) e a cadeia de fallback de cada um, numa versão nova do perfil, em vez de editar o `.env`. Cada consulta registra a versão do perfil que tinha o mapa, o que fecha a lacuna de reprodutibilidade do ADR-0025 (o esforço por papel vem do `.env` e não cria versão).

Reescrita no roadmap de 2026-10-25 (segundo). O adaptador da Groq já existe (`GeradorOpenAICompativel`, SPEC-039), e a cadeia de fallback na sobrecarga e o mapa por papel vêm da SPEC-042. Aqui ficam a página e o perfil versionado.

## Fora do escopo

- Os adaptadores de geração e a lógica do fallback (SPEC-039 e SPEC-042).
- Modelo e chave por usuário (BYOK), trabalho futuro do ADR-0025.
- Fallback de embeddings: vetores de modelos diferentes não se comparam (ADR-0019, ADR-0023).
- O juiz do RAGAS (SPEC-011).
- Editar a chave de API pela tela.
- Temperatura, top-k, limiar e política de resposta na tela (SPEC-017).

## Pronto quando

- [ ] O mapa papel → cadeia ordenada de (provedor, modelo) fica no perfil versionado. Um caso de uso de admin grava uma versão nova e confere o papel no núcleo (RF09, RF11, teste).
- [ ] A composição lê o mapa do perfil ativo. O `.env` serve só de semente para a primeira versão, e nenhum nome de modelo entra no núcleo (ADR-0021, teste).
- [ ] A página Admin › Modelos mostra os provedores, se cada chave existe (nunca o valor), o modelo e a cadeia de cada papel, e permite trocar o modelo e a ordem (`AppTest`).
- [ ] Um provedor sem chave no `.env` não pode ser escolhido, e a página diz que variável falta (RNF05, teste).
- [ ] As consultas registram a versão do perfil com o mapa, além do modelo que respondeu em cada etapa (RNF03, teste).
- [ ] No modo avaliação, o `responder` usa o mapa da versão fixada na rodada, sem fallback (RF19, teste).
- [ ] Passo manual: trocar pela página o modelo do compositor para outro provedor e responder uma pergunta com ao menos uma fonte clicável, em português (RF12, RNF06).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Mapa por papel no perfil versionado e caso de uso de admin
- [ ] Composição lendo o perfil, com o `.env` como semente
- [ ] Página Admin › Modelos
- [ ] Registro da versão nas consultas e mapa fixo na avaliação
- [ ] `.env.example` e `visao-geral.md`

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- Corte se o prazo apertar: o mapa fica fixo no `.env`, sem a página (alternativa do ADR-0018).
- Roadmap de 2026-10-25 (segundo): reescrita. Saíram o `GeradorGroq` (existe desde a SPEC-039, como `GeradorOpenAICompativel`) e a cadeia de fallback (SPEC-042). Entrou o mapa por papel do modo agêntico. Vem depois da avaliação: a rodada congela o mapa pelo `.env` e o registra (SPEC-010).
