# ADR-0018: Gerar respostas com uma cadeia de modelos configurável, com a Groq como segundo provedor

- **Status:** Aceito (2026-10-27); alterado em parte pelo [ADR-0028](0028-cadeia-de-modelos-por-papel.md), na cadeia por papel e no fallback só na sobrecarga
- **Data:** 2026-10-18
- **Requisitos:** RF09, RF11, RF19, RNF02, RNF03, RNF05
- **Origem:** `/roadmap` de 2026-10-18, depois de o humano atingir o limite de geração da Gemini API no chat; entrega na [SPEC-026](../specs/backlog/026-gestao-modelos.md)

## Contexto

O gerador é um só modelo da Gemini, lido do `.env` (`GEMINI_MODELO_GERADOR`). No plano gratuito, a cota de geração acaba durante o uso do chat, e o app fica sem responder. O humano quer gerir os modelos no painel de admin: escolher quais provedores e modelos estão ativos e em que ordem um substitui o outro, começando pela Groq.

Restrições:

- O fallback só pode valer para a geração. Trocar o modelo de embedding invalida o índice (ADR-0010), e a Groq não oferece embeddings.
- A reprodutibilidade exige saber qual modelo produziu cada resposta (RNF03), e a avaliação congela o gerador (RF19, ADR-0004).
- O núcleo não importa SDK de provedor (ADR-0005), e as chaves ficam só no `.env` (RNF05).

## Decisão

A geração passa a usar uma cadeia ordenada de pares (provedor, modelo), gravada no perfil versionado e editada pelo admin. A Groq entra como segundo provedor.

- Cada provedor é um adaptador da porta `Gerador`. A Groq é chamada pela API compatível com OpenAI. O `/plano` da SPEC-026 decide entre `urllib`, como em `github.py`, e o SDK oficial, e justifica se escolher a dependência nova.
- Um caso de uso no núcleo percorre a cadeia. Erro de cota ou indisponibilidade passa ao próximo modelo; erro não temporário, não.
- `consultas` registra o provedor e o modelo que responderam, mais as tentativas que falharam.
- No modo avaliação, a cadeia fica desligada: só o primeiro modelo responde, e uma falha dele falha a rodada.
- As chaves (`GEMINI_API_KEY`, `GROQ_API_KEY`) ficam no `.env`. A tela só mostra se cada chave existe.

## Alternativas consideradas

- **Só esperar a cota ou pagar o plano da Gemini:** não depende de código, mas deixa o app parado no meio do desenvolvimento e da demonstração. Continua possível e não exclui a cadeia.
- **Trocar a Gemini pela Groq de vez:** perde o modelo assumido para o gerador (pendência "Gerador") e só muda o ponto de falha.
- **Cadeia fixa no `.env`:** mais simples, mas o humano quer decidir pelo painel. Fica como corte se o Núcleo apertar.
- **Fallback também nos embeddings:** inviável, porque invalida o índice.

## Consequências

- O chat continua respondendo quando a cota de um provedor acaba.
- As respostas de uma mesma configuração podem vir de modelos diferentes. A análise de uso (C4) precisa separar as consultas por modelo, e a avaliação não usa fallback.
- Cada provedor novo é um adaptador, sem mudar o núcleo.
- Como verificar: o import-linter impede o núcleo de importar adaptadores; um teste confere que o modo avaliação não passa ao segundo modelo; `consultas` sempre tem provedor e modelo preenchidos.

## Validação com o RAG agêntico (2026-10-27)

Conferido no `/plano` da SPEC-026, depois do modo multiagente (ADR-0025) e da cadeia por papel (ADR-0028). O humano aceitou com estas leituras:

| Parte | Situação |
| --- | --- |
| Cadeia no perfil versionado, editada pelo admin | Vale; é o que a SPEC-026 entrega |
| Uma cadeia para a geração | Superada: uma cadeia por papel (ADR-0028), mais a do modo simples (papel `resposta`) |
| `urllib` ou SDK para a Groq | Decidido na SPEC-039: `GeradorOpenAICompativel` com `urllib`, e o import-linter proíbe `openai` e `groq` no núcleo |
| Fallback em cota ou indisponibilidade | Vale, só em `ProvedorIndisponivel`; cada tentativa ocupa uma vaga do teto de 9 (ADR-0028) |
| `consultas` registra o modelo e as tentativas | Vale, em `consultas_etapas` (modelo e situação `sobrecarga`, SPEC-042) |
| Sem fallback na avaliação | Vale (`fallback=False`, ADR-0028) |
| Chaves só no `.env`, a tela mostra só se existem | Vale; o Ollama entra como terceiro provedor, sem chave |

