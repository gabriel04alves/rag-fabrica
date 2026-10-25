# SPEC-042: Análise e otimização dos modelos por tarefa e por agente

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RNF02, RNF03, RNF09; toca RF06, RF12, RF14, RF19, RNF05
- **CBBs:** B2, C4, Suporte
- **ADRs relacionados:** ADR-0021, [ADR-0025](../../adr/0025-modo-multiagente-implementacao-propria.md) e [ADR-0026](../../adr/0026-resposta-aberta-com-atribuicao-de-origem.md) (Propostos)
- **Depende de:** SPEC-039
- **Marco:** Lapidação do RAG agêntico
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Cada papel do modo multiagente (reescrita, orquestrador, especialistas, compositor, verificador, revalidação) usa o modelo e o provedor que melhor equilibra qualidade, latência e cota gratuita para a tarefa dele. A escolha sai de uma análise registrada, e não de um palpite. A resposta continua saindo quando um provedor fica sobrecarregado, como a Gemini no uso do spin-off (503 e 429).

## Contexto

O spin-off da SPEC-039 foi considerado um sucesso pelo humano em 2026-10-25: as respostas saem com qualidade. O gargalo agora é o provedor. A API da Gemini responde que está sobrecarregada, e todos os papéis dependem dela quando o esforço não está configurado. Hoje o esforço por papel é fixo (`ESFORCO_POR_PAPEL`), e o mapa esforço → `provedor:modelo` vem de `RAG_MODELO_LEVE`, `MEDIO` e `FORTE`.

## Perguntas a responder

- Que modelo serve a cada papel? O orquestrador e o verificador precisam de JSON confiável; os especialistas, de leitura de código e de texto; o compositor, de escrita didática em português.
- O esforço por papel deve virar modelo por papel, e não só por nível?
- Que provedores gratuitos (Gemini, Groq, Ollama local, OpenRouter) aguentam os especialistas em paralelo sem estourar tokens por minuto?
- O que fazer na sobrecarga: repetir com espera, cair para outro provedor do mesmo nível ou degradar o papel (pular o verificador, por exemplo)?
- Quanto cada papel pesa na latência e nos tokens de uma pergunta típica (`consultas_etapas`)?

## Fora do escopo

- A página Admin › Modelos e o mapa no perfil versionado (SPEC-026). Aqui, a configuração continua na composição.
- Modelo e chave por usuário (BYOK), trabalho futuro do ADR-0025.
- A ablação com RAGAS (SPEC-037). Aqui, a comparação usa um conjunto pequeno de perguntas e as métricas do registro.
- Mudar os papéis, o fluxo ou o teto de chamadas.

## Pronto quando

A preencher no `/plano`. Esboço:

- [ ] Um relatório em `docs/` compara, por papel, ao menos dois modelos de provedores diferentes: JSON válido, latência, tokens, falhas por sobrecarga e a impressão do humano, a partir de `consultas` e `consultas_etapas`.
- [ ] O mapa de modelos aceita a escolha por papel, lida só na composição (ADR-0021, RNF05; teste).
- [ ] Na sobrecarga (503 ou 429 depois das repetições), o papel cai para o próximo modelo configurado, e a etapa registra o modelo que respondeu (RNF03; teste com HTTP falso).
- [ ] O `.env.example` traz a configuração recomendada pelo relatório.
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Preenchido pelo `/plano`.

## Tarefas

Preenchidas pelo `/plano`.

## Verificação

Preenchida pelo `/verificar`.

## Revisão acadêmica

Preenchida pelo `/revisar`.

## Desvios e notas

- Registrada a pedido do humano em 2026-10-25, depois do uso do modo multiagente com o depurador (SPEC-039). A cadeia de fallback no 429 sai da SPEC-026 para esta spec, só para os papéis do modo multiagente; a SPEC-026 fica com a página e o perfil.
