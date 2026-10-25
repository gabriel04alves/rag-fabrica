# SPEC-042: Análise e otimização dos modelos por tarefa e por agente

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RNF02, RNF03, RNF09; toca RF06, RF12, RF14, RF19, RNF05
- **CBBs:** B2, C4, Suporte
- **ADRs relacionados:** ADR-0021, [ADR-0025](../../adr/0025-modo-multiagente-implementacao-propria.md) e [ADR-0026](../../adr/0026-resposta-aberta-com-atribuicao-de-origem.md) (Propostos)
- **Depende de:** SPEC-039
- **Marco:** Lapidação do RAG agêntico (2026-10-28)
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
- [ ] No modo avaliação, nenhum papel cai para outro modelo: a falha propaga, para que a SPEC-010 deixe a pergunta pendente e a refaça com os mesmos modelos (RF19; teste).
- [ ] O relatório estima as chamadas por modelo de uma rodada da SPEC-010 (50 perguntas, cinco configurações, 3 rodadas) contra a cota gratuita de cada provedor e recomenda o mapa papel → modelo que a rodada congela (pendência "Gerador").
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
- **Medida de 2026-10-25 (insumo para o `/plano`):** o perfil e os três níveis vazios mandavam todas as chamadas ao `gemini-3.8-flash`, cuja cota gratuita é de 20 requisições por dia, por projeto e modelo. Uma pergunta multiagente gasta até 9. Teste com os adaptadores do projeto, instruções de sistema e `formato_json`:

  | Modelo | Resultado | Latência | Limite gratuito |
  | --- | --- | --- | --- |
  | `gemini-3.8-flash`, `gemini-3.7-flash` | 429, cota diária esgotada | — | 20 por dia, por modelo |
  | `gemini-3.6-flash` | JSON válido | 15,6 s | cota própria, por modelo |
  | `gemini-3.5-flash` | JSON válido depois de repetições (503) | 302 s | cota própria |
  | `gemini-3.5-flash-lite` | JSON válido | 0,9 s | cota própria (não medida) |
  | `gemini-3.1-flash-lite`, `gemma-4-26b-a4b-it`, `gemma-4-31b-it` | JSON válido | 12 a 67 s | cota própria |
  | `gemini-2.5-flash`, `gemini-2.5-flash-lite` | 404, fora da API | — | — |
  | Groq `qwen/qwen3.8-27b`, `openai/gpt-oss-20b`, `openai/gpt-oss-120b` | JSON válido | 0,5 a 0,9 s | 1.000 por dia e 8.000 tokens por minuto, por modelo |

  Configuração provisória no `.env`, sem mudar código: `RAG_MODELO_LEVE=groq:qwen/qwen3.8-27b` (orquestrador e reescrita, poucas chamadas pequenas), `RAG_MODELO_MEDIO=gemini:gemini-3.5-flash-lite` (até 6 chamadas em paralelo; os 8.000 tokens por minuto da Groq não comportam 4 especialistas de uma vez) e `RAG_MODELO_FORTE=gemini:gemini-3.6-flash` (só o compositor). O modo simples por falha continua com o modelo do perfil.
- Roadmap de 2026-10-25 (segundo): passa ao caminho crítico, antes do congelamento da SPEC-010. Sem modelos que aguentem a rodada, a avaliação do modo agêntico não roda. Ganhou dois critérios: sem fallback no modo avaliação e a estimativa da rodada contra as cotas.
