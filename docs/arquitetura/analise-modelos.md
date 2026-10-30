# Análise dos modelos por papel (SPEC-042)

Medida de 2026-10-25, para escolher o mapa papel → modelo do modo multiagente e estimar a rodada da avaliação (SPEC-010). A escolha final é do humano (pendência "Gerador"). Os números valem para a data: as cotas gratuitas mudam sem aviso.

## Método

- **Conjunto:** 8 perguntas no projeto Fábrica Transparência (`fabricadesoftware-ifc/fabricaTransparencia`), escolhidas para acionar cada papel:

  | # | Pergunta | Papel que exercita |
  | --- | --- | --- |
  | 1 | Onde fica o código dos gráficos do projeto? | código (A1) |
  | 2 | Como eu rodo o projeto localmente? | documentação (A2) |
  | 3 | Por que o projeto usa ECharts nos gráficos? | porquê (A3) |
  | 4 | Quem trabalhou em components/charts? | autoria (A5) |
  | 5 | E o que essa pessoa mudou lá? (na conversa da 4) | reescrita, com histórico |
  | 6 | Qual o histórico do projeto? | porquê, linha do tempo |
  | 7 | Desenhe um diagrama do projeto para mim | código, mapa |
  | 8 | O que é um serializer no Django? | sem evidência |

- **Mapas:** dois, com cada papel em ao menos dois provedores no total.

  | Papel | Mapa G | Mapa M |
  | --- | --- | --- |
  | Reescrita, orquestrador | `groq:qwen/qwen3.8-27b` | `groq:qwen/qwen3.8-27b` |
  | Código | `gemini:gemini-3.5-flash-lite` | `groq:openai/gpt-oss-120b`, depois `gemini:gemini-3.5-flash-lite` |
  | Documentação, autoria | `gemini:gemini-3.5-flash-lite` | `groq:openai/gpt-oss-20b`, depois `gemini:gemini-3.5-flash-lite` |
  | Porquê | `gemini:gemini-3.5-flash-lite` | `groq:qwen/qwen3.8-27b`, depois `gemini:gemini-3.5-flash-lite` |
  | Verificador, revalidação | `gemini:gemini-3.5-flash-lite` | `groq:openai/gpt-oss-120b`, depois `gemini:gemini-3.5-flash-lite` |
  | Compositor | `gemini:gemini-3.6-flash` | `groq:openai/gpt-oss-120b`, depois `gemini:gemini-3.6-flash` |

- **Execução:** o agente rodou as perguntas no chat do app em Docker Compose, com o código da branch `feat/042-modelos-por-agente`. O mapa G deu as consultas 33 a 40 e o mapa M, as 41 a 48 (banco do volume `dados`). No mapa M, a pergunta 6 caiu, por erro de clique, na conversa das perguntas 4 e 5 e ganhou uma reescrita.
- **Impressão do humano:** leu as 16 respostas no app e julgou o mapa G melhor.
- **Mapa L (correção da verificação):** o G com o nível leve em `gemini:gemini-3.5-flash-lite`, para que o orquestrador e a reescrita também tenham dois provedores. Perguntas 1, 4, 5 e 8, consultas 49 a 52. Na 8, o nível forte ganhou a cadeia `gemini:gemini-3.6-flash,groq:openai/gpt-oss-120b` (abaixo).

## Consultas usadas

```sql
-- Por consulta: latência, chamadas, modo e abstenção.
SELECT id, modo, chamadas, latencia_ms, abstencao FROM consultas WHERE id BETWEEN 33 AND 48;

-- Por papel e modelo: chamadas, latência, tokens, JSON inválido, sobrecarga e falha.
SELECT papel, modelo, COUNT(*) AS n,
       GROUP_CONCAT(latencia_ms) AS latencias,           -- a mediana sai fora do SQL
       SUM(COALESCE(tokens_entrada, 0)) AS entrada, SUM(COALESCE(tokens_saida, 0)) AS saida,
       SUM(situacao = 'invalida') AS json_invalido,
       SUM(situacao = 'sobrecarga') AS sobrecarga,
       SUM(situacao = 'falha') AS falha
FROM consultas_etapas
WHERE consulta_id BETWEEN 33 AND 40                    -- 41 a 48 para o mapa M
GROUP BY papel, modelo;
```

## Resultado por consulta

| | Mapa G | Mapa M |
| --- | --- | --- |
| Latência mediana | 33,4 s | 32,8 s |
| Pior caso | 46,5 s (histórico) | 85,6 s (follow-up: o orquestrador levou 429 e a pergunta caiu no modo simples por falha) |
| Chamadas nas 8 perguntas | 37 | 34 |
| Modo simples por falha | 0 | 1 |
| Abstenções | 2 (ECharts, serializer) | 1 (serializer) |
| Impressão do humano | Melhor | Pior |

## Resultado por papel

| Papel | Modelo | n | Latência mediana | Tokens entrada/saída | JSON inválido | Sobrecarga/falha |
| --- | --- | --- | --- | --- | --- | --- |
| Orquestrador | `groq:qwen/qwen3.8-27b` (G) | 8 | 0,9 s | 3.825 / 642 | 0 | 0 / 0 |
| Orquestrador | `groq:qwen/qwen3.8-27b` (M) | 8 | 0,5 s | 3.327 / 452 | 0 | 0 / 1 (429) |
| Orquestrador | `gemini:gemini-3.5-flash-lite` (L) | 4 | 1,1 s | 1.885 / 281 | 0 | 0 / 0 |
| Reescrita | `groq:qwen/qwen3.8-27b` | 3 | 0,8 a 5,5 s | 1.577 / 67 | — | 0 / 0 |
| Reescrita | `gemini:gemini-3.5-flash-lite` (L) | 1 | 1,0 s | 416 / 39 | — | 0 / 0 |
| Código | `gemini:gemini-3.5-flash-lite` | 5 | 2,5 s | 17.509 / 1.154 | — | 0 / 0 |
| Código | `groq:openai/gpt-oss-120b` | 3 | 1,5 s | 8.774 / 1.959 | — | 0 / 0 |
| Documentação | `gemini:gemini-3.5-flash-lite` | 4 | 3,2 s | 6.025 / 446 | — | 0 / 0 |
| Documentação | `groq:openai/gpt-oss-20b` | 4 | 0,6 s | 4.969 / 1.072 | — | 0 / 0 |
| Porquê | `gemini:gemini-3.5-flash-lite` | 3 | 1,9 s | 4.842 / 648 | — | 0 / 0 |
| Porquê | `groq:qwen/qwen3.8-27b` | 2 | 5,9 s | 2.509 / 321 | — | 0 / 0 |
| Autoria | `gemini:gemini-3.5-flash-lite` | 2 | 1,0 s | 3.090 / 104 | — | 0 / 0 |
| Autoria | `groq:openai/gpt-oss-20b` | 1 | 0,6 s | 1.388 / 113 | — | 0 / 0 |
| Compositor | `gemini:gemini-3.6-flash` | 8 | 16,9 s | 9.792 / 5.266 | — | 0 / 0 |
| Compositor | `groq:openai/gpt-oss-120b` | 7 | 3,4 s | 8.281 / 7.832 | — | 0 / 0 |
| Verificador | `gemini:gemini-3.5-flash-lite` | 6 | 2,8 s | 18.399 / 5.479 | 0 | 0 / 0 |
| Verificador | `groq:openai/gpt-oss-120b` | 6 | 10,4 s | 12.831 / 9.372 | 0 | 0 / 0 |

## O que a medida mostra

- **JSON:** os três modelos testados no orquestrador e no verificador devolveram JSON válido em todas as chamadas.
- **Limite por minuto da Groq:** com o `gpt-oss-120b` em três papéis, uma pergunta passa dos 8.000 tokens por minuto do modelo. O adaptador espera o `Retry-After`, e o verificador chegou a 43 s. Os modelos `gpt-oss` gastam tokens de raciocínio, que contam na saída e no limite.
- **Papel sem cadeia:** o único 429 que derrubou uma etapa foi no orquestrador, o único papel do mapa M sem reserva. A pergunta caiu no modo simples, com o `gemini-3.8-flash` do perfil, e levou 85,6 s. Todo papel precisa de cadeia.
- **Compositor:** é a maior parte da latência no mapa G (16,9 s de 33,4 s). A Groq compõe em 3,4 s, mas o humano julgou as respostas do mapa G melhores.
- **Orquestrador e reescrita na Gemini:** o `gemini-3.5-flash-lite` devolveu JSON válido nas 4 perguntas, em cerca de 1 s, e reescreveu o acompanhamento. Serve de reserva do nível leve, e a Groq continua mais rápida (0,5 a 0,9 s).
- **Cota diária do `gemini-3.6-flash`:** na pergunta 5 do mapa L, o compositor levou 429 em 0,3 s, cota diária esgotada, depois de 15 respostas nas 24 horas anteriores. O limite gratuito desse modelo fica na casa de 20 por dia, como o do `gemini-3.8-flash`. Sem cadeia no nível forte, a resposta saiu com as partes prontas.
- **Fallback real:** na pergunta 8 do mapa L, com a cadeia no nível forte, a etapa 3 ficou `sobrecarga` (`gemini:gemini-3.6-flash`, 429) e a etapa 4 respondeu com `groq:openai/gpt-oss-120b` em 1,9 s (consulta 52). É o caminho que os testes cobrem, agora visto com provedores reais.
- **Defeito visto, fora do escopo:** na pergunta 1 do mapa G, um exemplo de código com `[120, 200, 150]` saiu como `[120][200][150]`. A renumeração das citações trata números entre colchetes dentro de bloco de código como citação. Registrado em `pendencias.md`.

## Estimativa da rodada da SPEC-010

> **Nota (SPEC-045, 2026-10-30):** a estimativa abaixo é de 2026-10-28 e ficou como registro. Desde o roadmap de 2026-10-30 (segundo), a rodada tem quatro configurações (Base, RAG agêntico, agêntico sem A3, Cruzado), sem a RAG simples, e uma repetição completa mais duas do agêntico e do agêntico sem A3. A conta é refeita na SPEC-010.

A rodada tem 50 perguntas, cinco configurações e 3 rodadas, ou seja, 150 perguntas por configuração, sem histórico. As chamadas por pergunta vêm do mapa G sem a reescrita: orquestrador 1, especialistas 1,75, compositor 1 e verificador 0,75, cerca de 4,5 por pergunta.

| Configuração | Perguntas | Modelo | Chamadas |
| --- | --- | --- | --- |
| Base (sem RAG) | 150 | o do perfil | 150 |
| RAG simples | 150 | o do perfil | 150 |
| RAG agêntico, agêntico sem A3, Cruzado | 450 | o mapa | cerca de 2.000 |

| Modelo | Papéis | Chamadas na rodada | Cota gratuita conhecida | Dias, no mínimo |
| --- | --- | --- | --- | --- |
| `groq:qwen/qwen3.8-27b` | orquestrador | 450 | 1.000 por dia; 8.000 tokens por minuto | 1 |
| `gemini:gemini-3.5-flash-lite` | especialistas, verificador | cerca de 1.130 | por modelo, não medida | a medir |
| `gemini:gemini-3.6-flash` | compositor, no mapa G | 450 | cerca de 20 por dia (medida em 2026-10-25) | **23** |
| `groq:openai/gpt-oss-120b` | compositor, na recomendação | 450 | 1.000 por dia; 8.000 tokens por minuto | 1 |
| `gemini-3.8-flash` (perfil) | Base e RAG simples | 300 | 20 por dia | **15** |

Consequências:

- **O modelo do perfil não aguenta a rodada:** Base e RAG simples usam o modelo do perfil, e 300 chamadas a 20 por dia levam 15 dias. Antes da SPEC-010, o perfil precisa de um modelo com cota maior, por exemplo o mesmo `gemini-3.6-flash` do compositor, o que também deixa a comparação mais limpa (mesmo gerador final em todas as configurações). Decisão do humano, na pendência "Gerador".
- **O `gemini-3.6-flash` não aguenta o compositor da rodada:** com cerca de 20 por dia, as 450 composições levariam 23 dias. Por isso a recomendação põe a Groq na frente do nível forte.
- **A cota diária do `gemini-3.5-flash-lite` não foi medida:** a SPEC-010 lê a cota no primeiro 429 (`GenerateRequestsPerDayPerProjectPerModel-FreeTier`) e divide a rodada em dias. A rodada retomável já está prevista.
- **Na avaliação não há fallback** (`fallback=False`): a sobrecarga deixa a pergunta pendente, e a rodada a refaz com os mesmos modelos. As reservas das cadeias valem só no chat.

## Recomendação: mapa G, com o compositor na Groq e cadeias

| Variável | Cadeia | Primário na avaliação |
| --- | --- | --- |
| `RAG_MODELO_LEVE` | `groq:qwen/qwen3.8-27b,gemini:gemini-3.5-flash-lite` | `groq:qwen/qwen3.8-27b` |
| `RAG_MODELO_MEDIO` | `gemini:gemini-3.5-flash-lite,groq:openai/gpt-oss-20b` | `gemini:gemini-3.5-flash-lite` |
| `RAG_MODELO_FORTE` | `groq:openai/gpt-oss-120b,gemini:gemini-3.6-flash` | `groq:openai/gpt-oss-120b` |

Por quê:

- **Especialistas e verificador na Gemini:** o humano julgou o mapa G melhor. Com eles na Gemini, a Groq não concentra tokens num modelo só, o que no mapa M fez o verificador esperar até 43 s.
- **Compositor na Groq, decidido pelo humano em 2026-10-25:** o `gemini-3.6-flash` tem cerca de 20 chamadas por dia e não aguenta a rodada. O `gpt-oss-120b` tem 1.000 por dia e compôs em 3,4 s de mediana. Ficam com ele só o compositor e a reserva do nível forte, cerca de 2.500 tokens por pergunta, abaixo do limite por minuto.
- **Risco:** a qualidade do compositor na Groq foi julgada só dentro do mapa M, em que os especialistas e o verificador também mudaram. A SPEC-037 e o RAGAS medem isso na rodada.
- **Reservas:** cada nível cai para outro provedor. Os níveis bastam, e as variáveis por papel ficam para ajuste fino.
