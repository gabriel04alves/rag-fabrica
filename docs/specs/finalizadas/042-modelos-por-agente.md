# SPEC-042: Análise e otimização dos modelos por tarefa e por agente

- **Status:** Concluída (2026-10-25)
- **Tipo:** feat
- **Requisitos:** RNF02, RNF03, RNF09; toca RF06, RF12, RF14, RF19, RNF05
- **CBBs:** B2, C4, Suporte
- **ADRs relacionados:** ADR-0021, [ADR-0018](../../adr/0018-geracao-com-fallback-entre-provedores.md), [ADR-0028](../../adr/0028-cadeia-de-modelos-por-papel.md) (Proposto, desta spec), [ADR-0025](../../adr/0025-modo-multiagente-implementacao-propria.md) e [ADR-0026](../../adr/0026-resposta-aberta-com-atribuicao-de-origem.md) (Propostos)
- **Depende de:** SPEC-039
- **Marco:** Lapidação do RAG agêntico (2026-10-28)
- **Branch:** `feat/042-modelos-por-agente`
- **PR:** [#41](https://github.com/gabriel04alves/rag-fabrica/pull/41)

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

- [x] Um relatório em [`docs/arquitetura/analise-modelos.md`](../../arquitetura/analise-modelos.md) compara, por papel, ao menos dois modelos de provedores diferentes: JSON válido, latência mediana, tokens, falhas por sobrecarga e a impressão do humano, a partir de `consultas` e `consultas_etapas`, com as consultas SQL usadas.
- [x] Cada papel aceita a sua cadeia de modelos (`RAG_MODELO_<PAPEL>`, com vírgulas para a ordem), que vale acima do nível (`RAG_MODELO_LEVE`, `MEDIO`, `FORTE`); só a composição lê as variáveis, e a mensagem de erro diz a variável, nunca o valor (ADR-0021, RNF05; teste).
- [x] Na sobrecarga (503 ou 429 depois das repetições do adaptador, ou cota diária esgotada), o papel cai para o próximo modelo da cadeia; a tentativa que caiu fica como etapa `sobrecarga` e a etapa seguinte registra o modelo que respondeu (RNF03; teste com HTTP falso nos dois adaptadores e teste do núcleo com gerador falso).
- [x] Erro não temporário (400, 401, resposta vazia) não cai para o próximo modelo (teste).
- [x] Cada tentativa conta no teto de 9 chamadas; o teto não muda (ADR-0025; teste).
- [x] Com o fallback desligado (`Responder(..., fallback=False)`, o que a CLI da SPEC-010 vai usar), nenhum papel cai para outro modelo, nem para o modo simples por falha: a sobrecarga propaga, para a SPEC-010 deixar a pergunta pendente e refazê-la com os mesmos modelos (RF19; teste).
- [x] O depurador mostra a tentativa em sobrecarga e o modelo que assumiu (teste da função de formatação).
- [x] O relatório estima as chamadas por modelo de uma rodada da SPEC-010 (50 perguntas, cinco configurações, 3 rodadas) contra a cota gratuita de cada provedor e recomenda o mapa papel → modelo que a rodada congela (pendência "Gerador"; a escolha é do humano).
- [x] O `.env.example` traz a configuração recomendada pelo relatório, e `docs/arquitetura/modelos.md` a tabela em uso.
- [x] `uv run lint-imports` passa (RNF01).
- [x] `uv run pytest` passa.

## Plano

### Diagnóstico

| Sintoma no uso de 2026-10-25 | Causa | Parte do plano |
| --- | --- | --- |
| Todas as chamadas iam ao `gemini-3.8-flash`, cota de 20 por dia | Nível vazio usa o modelo do perfil | Cadeia por papel e a recomendação do relatório |
| `gemini-3.5-flash` levou 302 s com 503 repetidos | Um modelo só por nível; o adaptador só repete | Fallback na sobrecarga, para o próximo da cadeia |
| Os 4 especialistas estouram os 8.000 tokens por minuto da Groq | Nível médio inteiro num provedor | Modelo por papel: especialistas e verificador podem ir para provedores diferentes |
| A rodada da SPEC-010 (cerca de 2.000 chamadas) não cabe numa cota | Sem estimativa | Estimativa no relatório |

### Decisões (ADR-0028, Proposto)

| Decisão | Escolha | Por quê | Alternativa descartada |
| --- | --- | --- | --- |
| Granularidade | Cadeia por papel (`RAG_MODELO_ORQUESTRADOR`, `_REESCRITA`, `_CODIGO`, `_DOCUMENTACAO`, `_PORQUE`, `_AUTORIA`, `_COMPOSITOR`, `_VERIFICADOR`, `_REVALIDACAO`), acima do nível, que continua valendo | Os papéis do mesmo nível têm necessidades diferentes (JSON no verificador, leitura de código nos especialistas); o nível evita repetir nove variáveis | Só por nível: não resolve o limite por minuto da Groq nos especialistas |
| Onde fica | No `.env`, lido só pela composição | É o corte previsto no ADR-0018; a SPEC-026 leva o mapa para o perfil versionado e a página | No perfil já: é a SPEC-026 |
| Formato | `provedor:modelo[,provedor:modelo...]`, na ordem de tentativa | Uma variável por papel, legível, sem arquivo novo | JSON numa variável: difícil de editar |
| Gatilho do fallback | Só `ProvedorIndisponivel`, exceção nova em `portas/`, que os adaptadores levantam no 429 e no 5xx depois das repetições e na cota diária | O núcleo não importa SDK (ADR-0005) e só a sobrecarga justifica trocar de modelo (ADR-0018) | Qualquer exceção: esconderia erro de configuração |
| Teto | Cada tentativa conta no teto de 9 | O ADR-0025 fixa chamadas ao LLM, e a tentativa que caiu foi uma chamada; se o teto acabar, vale o comportamento de hoje (partes prontas ou abstenção) | Fallback fora do teto: muda o ADR-0025 |
| Fim da cadeia | Sem modelo do perfil implícito no fim | A cadeia é a que está escrita (RNF03); quem quiser o perfil o põe na lista | Perfil sempre por último: muda o modelo sem registro na configuração |
| Avaliação | `fallback=False` no `Responder`: usa só o primeiro de cada cadeia, e a sobrecarga propaga, inclusive no lugar do modo simples por falha | Regra 6 da skill e RF19: a rodada é reproduzível com os mesmos modelos | Fallback com registro: a rodada mistura modelos e a comparação entre configurações perde sentido |
| Repetições do adaptador | Mantidas (5 tentativas) | Mudar o comportamento de repetição sai do escopo; o relatório mede a latência e, se pesar, sugere | Cortar a repetição quando há próximo modelo |

### Pacotes e módulos tocados

| Camada | Arquivo | Mudança |
| --- | --- | --- |
| Portas | `portas/__init__.py` | `ProvedorIndisponivel(RuntimeError)`; `CadeiaModelos` (tupla de `ModeloEscolhido`, com `principal`); `SeletorModelos.para(papel: PapelAgente) -> CadeiaModelos \| None` |
| Domínio | `dominio/agentes.py` | `SituacaoEtapa.SOBRECARGA`; `ESFORCO_POR_PAPEL` continua, como nível padrão de cada papel e para o registro |
| Aplicação | `aplicacao/chamadas.py` | `gerar` recebe a cadeia; em `ProvedorIndisponivel`, fecha a etapa como `sobrecarga` e tenta o próximo, cada um com vaga no teto; sem fallback, só o principal |
| Aplicação | `aplicacao/responder.py`, `multiagente/fluxo.py` e os quatro módulos de papel | Escolhem por papel, não por nível; `fallback` vai do `Responder` às `Chamadas`; sem fallback, a sobrecarga não aciona o modo simples por falha |
| Adaptadores | `adaptadores/gemini.py`, `openai_compativel.py` | Levantam `ProvedorIndisponivel` no lugar do erro temporário final (mensagem sem corpo nem cabeçalho, RNF05) |
| Adaptadores | `adaptadores/modelos.py` | `SeletorModelosFixo` por papel |
| Composição | `composicao.py` | Lê `RAG_MODELO_<PAPEL>` e os níveis como cadeias; valida provedor, chave da Groq por variável; um gerador por provedor |
| Interface | `app/depurador.py` | Rótulo e estado da etapa `sobrecarga` ("sobrecarga, tentou o próximo"); trabalho de design numa tarefa própria, delegada a um subagente Sonnet com esforço médio, a pedido do humano |
| Docs | `docs/arquitetura/analise-modelos.md` (novo), `modelos.md`, `visao-geral.md`, `.env.example`, ADR-0028 | Relatório, tabela em uso e configuração recomendada |

Sem tabela nova nem migração: `consultas_etapas.situacao` e `modelo` já são texto, e cada tentativa é uma linha. Contratos do import-linter: os de hoje bastam (portas sem adaptador, núcleo sem SDK); `ProvedorIndisponivel` fica em `portas/`, que os adaptadores já importam.

### O relatório (análise registrada)

1. Conjunto pequeno: 8 perguntas do uso real em dois projetos, cobrindo código, documentação, porquê, autoria, uma sem evidência e uma com histórico.
2. Dois mapas candidatos, cada papel com ao menos dois provedores diferentes no total: mapa G (Gemini nos especialistas e no compositor, Groq no leve) e mapa M (Groq nos especialistas, por papel, e Gemini no compositor), mais um terceiro se o primeiro resultado pedir.
3. As perguntas rodam no chat com o modo desenvolvedor, pelo humano ou pelo agente; as métricas saem por SQL de `consultas_etapas` (JSON válido = etapas `invalida`; sobrecarga = etapas `sobrecarga` e `falha`; latência e tokens por papel e modelo), e a impressão do humano entra numa coluna.
4. Estimativa da rodada: chamadas por configuração (Base 1, RAG simples 1, agêntico e agêntico sem A3 cerca de 5, Cruzado cerca de 2) × 50 × 3, distribuídas pelo mapa, contra os limites por dia e por minuto de cada modelo. Os limites vêm da medida de 2026-10-25 e da documentação dos provedores, com a data.
5. Recomendação do mapa a congelar, para o humano decidir (pendência "Gerador").

### Rastreio

| Parte | RF/RNF | CBB | Métrica da avaliação |
| --- | --- | --- | --- |
| Cadeia por papel e fallback | RNF02, RNF09 | B2 | Latência por pergunta; a rodada cabe na cota |
| Etapa `sobrecarga` com o modelo | RNF03 | C4 | Uso por modelo no painel e nas etapas |
| Sem fallback na avaliação | RF19 | B2, B3, Avaliação | Comparação válida entre as cinco configurações |
| Relatório e mapa recomendado | RNF03, RNF09 | Suporte | Insumo do congelamento da SPEC-010 |

### Riscos

- **A cota muda sem aviso:** os limites gratuitos já mudaram durante o trabalho. O relatório data cada número e a recomendação deixa folga.
- **Repetições longas antes do fallback:** com 5 tentativas e espera crescente, uma sobrecarga pode custar de 15 a 30 s antes de cair. Medido no relatório.
- **Teto com fallback:** com muitas sobrecargas, o teto acaba antes do compositor. Comportamento de hoje (partes prontas ou abstenção), visível no registro.
- **Modelos diferentes por papel mudam a qualidade:** o relatório mede, mas com 8 perguntas é indício, não prova; a SPEC-037 mede com o RAGAS.
- **ADR-0028 Proposto:** a implementação segue o ADR; se o humano recusar, a mudança se limita ao `.env`.

## Tarefas

1. [x] `ProvedorIndisponivel` e `CadeiaModelos` em `portas/`, `SituacaoEtapa.SOBRECARGA`; os dois adaptadores levantam a exceção depois das repetições e na cota diária. Testes com HTTP e SDK falsos (503 e 429 depois das repetições, 429 de cota diária, 400 que não vira sobrecarga).
2. [x] `Chamadas.gerar` percorre a cadeia: etapa `sobrecarga` por tentativa, uma vaga do teto cada, erro não temporário propaga; `fallback=False` usa só o principal. Testes com gerador falso.
3. [x] Escolha por papel no núcleo: `SeletorModelos.para(papel)`, `responder`, `fluxo` e os módulos de papel; `fallback` do `Responder`; sem fallback, a sobrecarga não aciona o modo simples por falha. Testes do fluxo multiagente nos dois modos.
4. [x] Composição: `RAG_MODELO_<PAPEL>` e os níveis como cadeias, papel acima do nível, validação e chave da Groq por variável, sem mostrar valor. Testes em `test_composicao.py`.
5. [x] Interface (subagente Sonnet, esforço médio): o depurador mostra a etapa `sobrecarga` e o modelo que assumiu. Teste da formatação; captura em `docs/capturas/042/`.
6. [x] Medida: rodar as 8 perguntas com os mapas candidatos e escrever `docs/arquitetura/analise-modelos.md`, com as consultas SQL, a tabela por papel, a estimativa da rodada e a recomendação. Commit `docs:`.
7. [x] `.env.example`, `docs/arquitetura/modelos.md` e `visao-geral.md` com a configuração recomendada e a cadeia; `aprendizados.md` se aparecer armadilha de provedor. Commit `docs:`.
8. [x] Correção da verificação: medir o orquestrador e a reescrita também na Gemini (mapa L: o G com o nível leve em `gemini:gemini-3.5-flash-lite`, perguntas 1, 4, 5 e 8), acrescentar ao relatório e atualizar o `aplicacao/multiagente/README.md`. Commit `docs:`.

## Verificação

2026-10-25, commit `c6375a0` (segunda rodada, depois da correção da tarefa 8).

| Critério | Como | Resultado |
| --- | --- | --- |
| Relatório compara, por papel, dois modelos de provedores diferentes | Leitura de `docs/arquitetura/analise-modelos.md`: orquestrador e reescrita agora com Groq (G, M) e Gemini (L); os demais com Gemini (G) e Groq (M) | Passou |
| Cadeia por papel, lida só na composição, erro sem valor | `tests/test_composicao.py`; nenhum `RAG_MODELO`, `os.environ` ou `dotenv` em `.py` fora de `composicao.py` (o `git.py` só passa o ambiente ao `git`) | Passou |
| Sobrecarga cai para o próximo e registra o modelo | `test_gemini.py`, `test_openai_compativel.py`, `test_chamadas.py`, `test_fluxo.py`; também visto com provedores reais na consulta 52 | Passou |
| Erro não temporário não cai | `test_erro_nao_temporario_*` | Passou |
| Cada tentativa conta no teto | `test_teto_vale_para_as_tentativas_da_cadeia` | Passou |
| Sem fallback, a sobrecarga propaga, sem modo simples por falha | `test_sem_fallback_*` (núcleo e fluxo) | Passou |
| Depurador mostra a sobrecarga | `tests/app/test_depurador.py` | Passou |
| Estimativa da rodada e recomendação | Seção "Estimativa da rodada" do relatório, com a cota medida do `gemini-3.6-flash` | Passou |
| `.env.example` com a configuração recomendada | `grep RAG_MODELO_FORTE=groq:openai/gpt-oss-120b .env.example` (1) | Passou |
| `lint-imports` | `uv run lint-imports` | Passou |
| Testes | `uv run pytest` | Passou |

```
$ uv run pytest -q
1119 passed, 4 deselected, 5 warnings in 49.68s
$ uv run lint-imports
Contracts: 9 kept, 0 broken.
```

A captura do depurador em `docs/capturas/042/` não foi feita: não é critério de "Pronto quando", e o fallback ficou registrado no banco (consulta 52).

## Revisão acadêmica

2026-10-25, commit `abb539c`.

- **CBBs:** B2 (recuperação que responde mesmo com o provedor sobrecarregado), C4 (uso por modelo em `consultas_etapas`) e Suporte (o mapa de modelos da avaliação).
- **Objetivo:** viabiliza a avaliação do artefato (etapa de avaliação da DSR). Sem um mapa que caiba na cota gratuita, a rodada da SPEC-010 não roda.

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| Gerador final diferente entre as configurações (Base e RAG simples na Gemini, agêntico na Groq) | Pendência para a SPEC-010 | `pendencias.md`, "Gerador final igual entre as configurações" |
| Mapa de modelos não gravado na rodada | Pendência para a SPEC-010 | `pendencias.md`, "Mapa de modelos na rodada" |
| Medida pequena: 8 perguntas, 1 projeto, impressão de uma leitura | Registrar o desvio e delimitar no texto | "Desvios e notas" desta spec |
| Cota do `gemini-3.6-flash` inferida pela contagem | Aceito como estimativa datada | `analise-modelos.md` |
| Sem laço nem ferramentas, teto mantido, segredos, escopo, taxonomia | Passaram sem ressalva | — |

**Para o texto:**

- **Cap. 4 (artefato):** a cadeia de modelos por papel com fallback só na sobrecarga e nunca na avaliação, ilustra como o desenho atrás de portas (ADR-0021) isola a escolha do provedor. Cada tentativa fica registrada e conta no teto. O mapa recomendado é uma tabela, com o motivo de cada escolha (cota diária e limite por minuto).
- **Cap. 5 (avaliação):** a estimativa de chamadas da rodada contra as cotas gratuitas justifica dividir a rodada em dias e congelar o mapa. Delimitações: a medida de modelos é operacional, e o gerador final difere entre as configurações (se a pendência não for resolvida).
- **Pergunta provável da banca:** "a diferença entre o RAG simples e o agêntico vem da arquitetura ou do modelo?". A resposta depende da pendência do gerador final.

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
- `/plano` de 2026-10-25: o ADR-0028 (Proposto) registra as decisões do Plano. A pedido do humano, a tarefa de interface (5) é delegada a um subagente com o Sonnet em esforço médio, para economizar tokens; as demais seguem no modelo da sessão.
- `/implementar` de 2026-10-25: tarefas 1 a 5 feitas. A captura do depurador (`docs/capturas/042/`) fica para a tarefa 6, com a sobrecarga real. O subagente da tarefa 5 não marcou o passo ao lado; a verificação foi refeita na sessão principal (1.119 testes, 9 contratos). A tarefa 6 depende do humano: rodar as 8 perguntas no chat e dar a impressão das respostas.
- Tarefa 6 (2026-10-25): o agente rodou as 16 perguntas pelo navegador, a pedido do humano, no app em Docker Compose reconstruído a partir da branch; o `.env` foi restaurado depois. O humano julgou o mapa G melhor e escolheu recomendar o mapa G com cadeias. Nenhuma etapa entrou em `sobrecarga` na medida; o 429 do orquestrador no mapa M, sem cadeia, confirmou que todo papel precisa de reserva.
- Tarefa 8 (2026-10-25): mapa L (orquestrador e reescrita na Gemini) nas perguntas 1, 4, 5 e 8. A medida achou a cota diária do `gemini-3.6-flash` (cerca de 20) e viu o fallback com provedores reais (consulta 52). O humano trocou a recomendação do nível forte para `groq:openai/gpt-oss-120b`, com o `gemini-3.6-flash` de reserva. O `.env` foi restaurado.
- Desvio (revisão de 2026-10-25): o Plano previa 8 perguntas em dois projetos; a medida usou um só, o Fábrica Transparência, o único indexado. As perguntas foram rodadas pelo agente, e a impressão do humano vem de uma leitura das respostas. A escolha do mapa é operacional (cota e latência); a qualidade por configuração fica para a SPEC-037.
