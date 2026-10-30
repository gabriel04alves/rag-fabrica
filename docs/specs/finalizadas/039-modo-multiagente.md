# SPEC-039: Modo multiagente: orquestrador e agentes especializados compondo a resposta

- **Status:** Concluída (2026-10-25)
- **Tipo:** feat
- **Requisitos:** Bônus; toca RF06, RF07, RF09, RF12, RF13, RF14, RF16, RF19, RNF01, RNF03, RNF05, RNF06 e RNF09
- **CBBs:** B2, B4, C4
- **ADRs relacionados:** ADR-0005, ADR-0018, ADR-0021, [ADR-0025](../../adr/0025-modo-multiagente-implementacao-propria.md) e [ADR-0026](../../adr/0026-resposta-aberta-com-atribuicao-de-origem.md) (Propostos)
- **Depende de:** nada. As dependências originais (SPEC-010, 011 e 031 e as pendências do orientador, do ADR-0025 e dos papéis) foram dispensadas pelo humano no `/plano` de 2026-10-25: a entrega é um spin-off para decidir se o projeto muda de abordagem já.
- **Marco:** Bônus (spin-off)
- **Branch:** `feat/039-modo-multiagente`
- **PR:** [#38](https://github.com/gabriel04alves/rag-fabrica/pull/38)

## Objetivo

Um orquestrador lê a pergunta e monta um plano: que agentes especializados acionar e que subpergunta cada um investiga. Cada agente busca só na sua classe da taxonomia: código e mapa (A1), documentação (A2), o porquê (A3, com a linha do tempo) e autoria (A5). Depois analisa o que achou e devolve a sua parte com citações. Um compositor junta as partes numa resposta organizada, e um verificador confere cada afirmação contra o trecho citado antes de entregar. Na dúvida, o verificador aciona uma vez o especialista da classe para revalidar com uma busca dirigida.

O modo fica atrás da flag `MODO_MULTIAGENTE`, ligada por padrão nesta branch. Cada papel usa um modelo escolhido pelo nível de esforço (leve, médio, forte), mapeado para provedor e modelo na composição. Um adaptador compatível com a API da OpenAI traz a Groq e o Ollama local, além da Gemini que já existe. O objetivo é melhorar a qualidade das respostas com modelos gratuitos.

**Resposta aberta, com atribuição de origem (ajuste do humano no `/plano`, 2026-10-25):** no modo multiagente, a resposta deixa de ser "responde ou se abstém". O modelo tem liberdade para ensinar: explica o conceito em volta, dá exemplos e mostra por onde continuar. A regra é dizer de onde veio cada afirmação:

- `[n]` quando vem do material da Fábrica;
- `[geral]` quando vem do conhecimento do modelo (treinamento), fora dos repositórios;
- `[web n]`, no futuro, quando vier da internet (SPEC-041).

Afirmação sobre o projeto (o código, as decisões, as pessoas, a estrutura) continua exigindo `[n]`. Sem evidência no escopo, o sistema diz que não achou nos repositórios e pode ensinar o conceito geral, marcado com `[geral]`; o registro continua marcando abstenção. O tom padrão é didático. A persona (aluno ou professor), que muda o tom, fica para a [SPEC-040](../abandonadas/040-persona-usuario.md), que pluga na interface criada aqui ([ADR-0026](../../adr/0026-resposta-aberta-com-atribuicao-de-origem.md), Proposto).

**Spin-off (decisão do humano, 2026-10-25):** a branch só vai para a `dev` se o ganho de qualidade for aparente e o custo, aceitável. A comparação é a memória de uso do humano, sem ferramenta de comparação. Se o resultado não convencer, a direção do trabalho muda. Substitui o roteamento de consultas ([SPEC-036](../abandonadas/036-roteamento-consultas.md)).

## Invariantes

- As regras fixas do RAG valem no modo multiagente, com o ajuste do ADR-0026:
  - citação clicável em toda afirmação sobre o projeto (RF12), e conhecimento geral só com a marca `[geral]`, nunca como fato do projeto;
  - abstenção abaixo do limiar (RF14), que continua marcada no registro mesmo quando a resposta ensina o conceito geral;
  - segredos mascarados (RF18);
  - contexto como dado, nunca como instrução;
  - respostas em português (RNF06);
  - autoria pelo handle (RF13).

  A saída de um agente que vai para outro também é dado, delimitada como o contexto.
- Com a flag desligada, nada muda: o modo simples continua com as regras de hoje, sem `[geral]`.
- Os agentes não escolhem o repositório. O escopo continua definido pelo usuário ou pela condição experimental, o que preserva o controle negativo B2. O plano não tem campo de repositório.
- Os agentes só leem o índice. Nenhum agente escreve no Chroma nem chama o GitHub em tempo de consulta. As "ferramentas" são leituras determinísticas que o núcleo executa.
- O núcleo só conhece portas. Orquestrador e agentes chamam o `Gerador` escolhido pelo esforço. Nenhum nome de modelo ou de provedor e nenhum SDK de framework de agentes aparece fora dos adaptadores e da composição (ADR-0021, RNF01).
- Há um limite fixo de chamadas ao LLM por pergunta, sem laço aberto: 9 com a reescrita (ADR-0025).
- A avaliação usa o mesmo `responder` do app (RF19): a flag escolhe a estratégia dentro dele.
- A interface é Streamlit puro e só chama casos de uso.

## Fora do escopo

- Tool calling nativo (function calling) e laço ReAct decidido pelo modelo: as ferramentas são escolhidas no plano e executadas uma vez pelo núcleo (ADR-0025).
- Frameworks de agentes (LangGraph, LlamaIndex, Haystack, Google ADK, CrewAI, semantic-router): implementação própria (ADR-0025).
- Agentes com ferramentas que escrevem, executam código ou acessam a rede. A busca na internet fica para a [SPEC-041](../backlog/041-busca-web.md).
- A persona do usuário (aluno ou professor) e o tom por persona: [SPEC-040](../abandonadas/040-persona-usuario.md). Aqui entra só a interface (`Estilo`) com o estilo didático como padrão.
- Escolher o repositório ou o projeto pela pergunta.
- Mudar a ingestão, o índice ou as collections.
- Da SPEC-026: a página Admin › Modelos, a cadeia de fallback entre provedores no 429 e a escolha do gerador definitivo. A configuração por usuário, com modelo e chave próprios (BYOK), fica como trabalho futuro (pendência nova).
- Comparação lado a lado e seletor de modo no chat: o humano compara pela memória de uso. O registro em `consultas` guarda o rastro. O rastro na interface entrou como modo desenvolvedor, só para admin (tarefas 18 a 21, pedido do humano).
- Reranker cross-encoder e busca híbrida (SPEC-020).
- A ablação, o RAGAS e o relatório (SPEC-037, 010 e 011).

## Pronto quando

- [x] O ADR-0025 (Proposto) registra a arquitetura escolhida pelo humano: implementação própria atrás de portas, sem framework; o adaptador compatível com a OpenAI; os papéis; o esforço por papel; o fluxo com a escalada única; o limite de chamadas; o impacto em latência e em cota; e a configuração por usuário (BYOK) como trabalho futuro.
- [x] A skill `tcc-rag-fabrica`, o `AGENTS.md` e `docs/arquitetura/visao-geral.md` refletem o modo multiagente: as decisões fechadas "RAG, não agente" e "nenhuma comparação entre RAG e agentes", a regra 1 do `SKILL.md`, o limite de duas chamadas em `references/arquitetura.md`, a regra de nome em `references/escrita.md` e as seções de escopo de `references/decisoes.md` e `references/avaliacao.md`. O humano revisa o diff (passo manual).
- [x] O orquestrador monta, a partir da pergunta tratada como dado, um plano com os agentes acionados, a subpergunta de cada um e as ferramentas (mapa, linha do tempo). Se o plano for inválido ou vazio, ou se a chamada falhar, a resposta segue o modo simples (teste).
- [x] Cada agente recupera só a sua parte, com o filtro de `tipo_fonte` nas collections existentes e nos documentos do projeto, e devolve a análise com as fontes, ou o marcador de falta de evidência. A falha de um agente não derruba os outros (teste por agente, com dublês das portas).
- [x] As ferramentas de leitura são executadas pelo núcleo: o mapa só quando o plano pede ou o agente de código é acionado, e a linha do tempo inteira do escopo quando o plano marca a pergunta como de histórico (teste).
- [x] O compositor junta as partes numa resposta com ao menos uma fonte clicável, sem fonte que nenhum agente recuperou, e o sistema se abstém quando nenhuma parte tem evidência acima do limiar (testes de RF12, RF14 e RNF06 no modo multiagente).
- [x] O verificador confere a resposta contra os trechos citados e remove ou ressalva a afirmação sem apoio. Uma vez por pergunta, ele pode acionar o especialista de uma classe, com uma busca dirigida, para revalidar. Se o verificador falhar, a resposta sai sem verificação, e o registro diz isso (teste).
- [x] O ADR-0026 (Proposto) registra a resposta aberta com atribuição de origem e o ajuste das regras fixas (RF12, RF14) no `AGENTS.md`.
- [x] Atribuição de origem: o compositor ensina em tom didático, marca cada afirmação com `[n]` ou `[geral]` e nunca usa `[geral]` para o projeto. O verificador trata como erro uma afirmação sobre o projeto sem `[n]` ou com `[geral]`, e marca ou remove a afirmação factual sem marca (teste).
- [x] Sem evidência no escopo, a resposta abre dizendo que não achou nos repositórios, pode ensinar o conceito geral só com `[geral]` e sugere quem trabalhou perto. `abstencao` e a origem continuam no registro, e o conhecimento geral não vira fonte (teste de RF14 no modo multiagente).
- [x] O compositor recebe um `Estilo` (só o didático nesta entrega), a interface que a SPEC-040 usa para a persona (teste).
- [x] No chat, `[geral]` aparece como um selo "conhecimento geral", diferente das citações clicáveis; o registro conta as marcas `[geral]` de cada resposta (teste do `AppTest` e da migração).
- [x] O limite de chamadas por pergunta é respeitado. Ao estourar, a resposta sai com as partes já prontas ou se abstém (teste).
- [x] A flag `MODO_MULTIAGENTE` (`on` por padrão, `off`), lida na composição, troca o modo sem outra mudança de código. Desligada, o `responder` se comporta como antes: a suíte atual do `responder` passa sem mudança (teste de regressão). A CLI de avaliação da SPEC-010 herda os dois modos pelo mesmo `responder` (RF19).
- [x] O esforço de cada papel vem de `RAG_MODELO_LEVE`, `RAG_MODELO_MEDIO` e `RAG_MODELO_FORTE` (`provedor:modelo`), lidos só na composição. O `GeradorOpenAICompativel` atende Groq e Ollama, com JSON, tokens e repetição no 429 e no 5xx. As chaves ficam só no `.env`, e as mensagens de erro não mostram valores (RNF05; testes com HTTP falso e um de `integracao`).
- [x] O registro de cada pergunta grava o modo, o plano, o veredito do verificador, o número de chamadas, o hash das instruções e, por etapa, o papel, o modelo, os tokens, a latência e a situação. Cada trecho registrado diz que agente o recuperou (migração 018 e teste).
- [x] Um contrato do import-linter impede o núcleo de importar frameworks de agentes, e `uv run lint-imports` passa (RNF01).
- [x] Passo manual no app, com o modo ligado e modelos gratuitos: "Qual o histórico do projeto?", uma pergunta de "por quê", "Desenhe um diagrama do projeto para mim", "Quem trabalhou em X?" e uma pergunta fora do escopo. Conferir citações, abstenção, latência e o registro, e anotar a impressão do humano (`testes-manuais/039-modo-multiagente.md`).
- [x] Modo desenvolvedor: o admin liga um interruptor em Configurações (vale para a sessão), e o chat ganha um painel à direita que mostra, ao vivo e na ordem, cada etapa da pergunta: buscas com os trechos e as distâncias, o agente chamado, o modelo, as instruções, a entrada e a saída brutas, a situação, os tokens e a latência, o plano, o veredito e o resumo do fim. O núcleo recusa o observador de quem não é admin (RF11); entrada e saída saem com os segredos mascarados (RF18); a resposta e o registro são os mesmos com e sem o observador, e a falha do observador não derruba a resposta. O rastro fica só na sessão (testes do núcleo e do `AppTest`).
- [x] Testes passam.
## Plano

### Diagnóstico: por que a resposta atual é fraca

| Sintoma observado | Causa no `responder` atual | Parte do modo multiagente que ataca |
| --- | --- | --- |
| "Qual o histórico do projeto?" não traz a linha do tempo (9º lugar, por 0,001; consulta 54) | Uma busca e um top-k para todas as classes: código, docs, A3, A5, mapa e linha do tempo disputam as mesmas vagas | Busca por classe e a ferramenta "linha do tempo" |
| Versões de ramos diferentes misturadas (consulta 48) | Uma chamada lê de uma vez de 8 a 12 trechos heterogêneos e o mapa | Especialista de código com contexto homogêneo e a regra do ramo; escalada do verificador |
| Estrutura repetida em lista e no diagrama; setas que o mapa não mostra | Nada confere a resposta antes da entrega | Regras de organização do compositor e o verificador |
| O mapa vai para o contexto de toda resposta | Contexto fixo da SPEC-038 | O mapa vira ferramenta pedida pelo plano |

Parte do ganho pode vir só da busca por classe, sem LLM. O desenho deixa cada etapa separável para a SPEC-037 medir de onde vem a melhora (sugestão abaixo).

### Fluxo de uma pergunta no modo multiagente

```mermaid
flowchart TB
    p["Pergunta (dado)"] --> r{"Histórico?"}
    r -- sim --> rw["Reescrita (leve)"] --> o
    r -- não --> o["Orquestrador (leve, JSON): agentes, subperguntas, ferramentas"]
    o -- "plano inválido ou falha" --> s["Modo simples (o caminho de hoje)"]
    o --> f["Ferramentas no núcleo: busca por classe, mapa, linha do tempo"]
    f -- "nenhuma evidência abaixo do limiar" --> ab["Compositor sem evidência: diz que não achou, ensina o geral com [geral], sugere autores; registro marca abstenção"]
    f --> e1["Código A1 (médio)"] & e2["Documentação A2 (médio)"] & e3["Porquê A3 (médio)"] & e4["Autoria A5 (médio)"]
    e1 & e2 & e3 & e4 --> c["Compositor (forte)"]
    c --> v["Verificador (médio, JSON)"]
    v -- "dúvida numa classe, uma vez" --> rv["Especialista da classe: busca dirigida e resposta ajustada"]
    v -- "aprovada ou corrigida" --> fim["Regras fixas no núcleo: citação no conjunto recuperado, abstenção, handle"]
    rv --> fim
```

| Passo | Chamadas | Esforço | Temperatura |
| --- | --- | --- | --- |
| Reescrita, só com histórico (a de hoje) | 0 ou 1 | leve | 0 |
| Orquestrador | 1 | leve | 0 |
| Especialistas, em paralelo, só os acionados e com evidência | 1 a 4 | médio | a do perfil |
| Compositor | 1 | forte | a do perfil |
| Verificador | 1 | médio | 0 |
| Revalidação pelo especialista, no máximo uma | 0 ou 1 | médio | 0 |
| **Teto** | **9** | | |

Típico sem histórico: 5 chamadas (orquestrador, dois especialistas, compositor e verificador). Sem evidência no escopo: 2 chamadas (orquestrador e compositor, que ensina o geral; o verificador não roda, porque não há afirmação sobre o projeto para conferir). O modo simples continua com 1 ou 2.

### Papéis (fecha a pendência "Papéis dos agentes", decidida pelo humano)

| Papel | Lê (`tipo_fonte`) | Faz | Serve |
| --- | --- | --- | --- |
| Orquestrador | Só a pergunta e o resumo do escopo (repositórios, chunks por classe, documentos) | Plano em JSON: agentes, subpergunta de cada um, `mapa`, `historico` e `risco` (versão, estrutura ou nenhum) | RF06, B2 |
| Código (A1) | `codigo`, `mapa` | Onde e como está implementado, com o ramo quando não é o padrão | RF06, RF07, B2 |
| Documentação (A2/A4) | `doc`, `documento` | O que a documentação deliberada e os documentos enviados dizem | RF04, RF06, B2 |
| Porquê (A3) | `issue`, `pr`, `commit`, `linha-do-tempo` | Decisões, motivos e trajetória, em ordem de data | RF06, B2, C2 |
| Autoria (A5) | `autoria`, mais os `autores` dos trechos dos outros agentes | Quem trabalhou na área, só pelo handle | RF13, B4 |
| Compositor | As análises (dado), os rótulos das fontes e o `Estilo`; o mapa, se o plano pediu | Resposta didática, com atribuição de origem (`[n]` ou `[geral]`): o que o projeto mostra, o conceito em volta e por onde continuar, sem repetir, com diagrama só quando ajuda | RF07, RF12, RNF06 |
| Verificador | A resposta e o texto dos trechos citados | Veredito em JSON e a resposta corrigida: afirmação sobre o projeto sem `[n]` ou com `[geral]` é erro; afirmação factual sem marca é marcada ou removida; se for o caso, o pedido de revalidação | RF12, RF14 |

### Ferramentas: decisão sobre "funções como ferramentas do modelo"

O mapa do repositório, a linha do tempo, a busca filtrada por classe e a autoria viram **ferramentas de leitura determinísticas**. O orquestrador as escolhe no plano (`mapa`, `historico` e os agentes), e o núcleo as executa uma vez. O modelo não chama ferramenta em laço. Assim, o teto de chamadas não depende do modelo, e a porta `Gerador` não precisa de function calling (cada provedor tem o seu formato). O Ollama e a Groq entram pelo mesmo adaptador.

### Numeração global das fontes

Todos os trechos que os agentes recuperam formam um conjunto só, numerado de 1 a N, sem repetir chunk. Cada agente vê os seus trechos com os números globais, e as análises, o compositor e o verificador citam esses números. O `_com_fontes` existente renumera contra esse conjunto, o que garante que nenhuma fonte fora do que os agentes recuperaram vira link (RF12). O mapa e a linha do tempo inteira, quando vêm por ferramenta, não são evidência (como na SPEC-038): não contam para o limiar nem entram em `consultas.trechos`.

### Resposta aberta com atribuição de origem (ADR-0026)

O humano quer um ecossistema mais aberto, com liberdade para ensinar o aluno, em vez de "responde ou se abstém". A forma escolhida é um meio-termo entre a camada geral rotulada e a resposta livre: o modelo ensina com liberdade, e cada afirmação diz de onde veio.

| Marca | Origem | Regra |
| --- | --- | --- |
| `[n]` | Material da Fábrica que os agentes recuperaram | Obrigatória em toda afirmação sobre o projeto; vira link (RF12) |
| `[geral]` | Conhecimento do modelo, do treinamento | Só para conceito geral (o que é um serializer do Django, por que usar JWT); nunca para o projeto; aparece no chat como o selo "conhecimento geral", sem link |
| `[web n]` | Internet | Reservada para a SPEC-041 |

- **Sem evidência no escopo:** a resposta abre com "Não encontrei isso nos repositórios do escopo", pode ensinar o conceito geral só com `[geral]` e termina com quem trabalhou perto (RF13, RF14). `Resposta.abstencao` e a origem seguem como hoje, o que preserva o controle negativo (Cruzado) e a taxa de abstenção.
- **Por onde continuar:** o compositor fecha, quando ajuda, com os arquivos, PRs ou issues recuperados e as pessoas (A5). É o sistema ensinando o aluno a navegar a memória da Fábrica (B2, B4).
- **Estilo:** o compositor recebe um `Estilo` do domínio. Nesta entrega só existe o didático, que é o padrão. A SPEC-040 acrescenta o técnico e escolhe pela persona do usuário (aluno ou professor), definida pelo admin.
- **Registro:** `consultas.marcas_gerais` conta as marcas `[geral]` da resposta (C4). A SPEC-011 decide se as frases com `[geral]` saem da resposta antes do juiz da fidelidade (pendência nova).
- **Modo simples:** não muda. A abertura só vale no modo multiagente, e a regressão com a flag desligada continua valendo.

### Módulos tocados

| Camada | Arquivo | O que muda |
| --- | --- | --- |
| Domínio | `dominio/agentes.py` (novo) | `PapelAgente`, `Esforco`, `ESPECIALIDADES` (papel → tipos de fonte), `ESFORCO_POR_PAPEL`, `TarefaAgente`, `Plano` (com validação e leitura do JSON), `Veredito`, `Etapa` (papel, modelo, tokens, latência, situação), `ModoResposta`, `Estilo` (só `DIDATICO` nesta entrega) e `MARCA_GERAL` com a contagem das marcas |
| Domínio | `dominio/modelos.py` | `Consulta` ganha `modo`, `plano`, `veredito`, `etapas` e `instrucoes_hash`; o `Trecho` registrado leva o agente |
| Portas | `portas/__init__.py` | `Gerador.gerar(..., formato_json=False)`; `IndiceVetorial.buscar(..., tipos=None)` e `por_tipo(colecao, tipo)` (generaliza o `mapa`); porta nova `SeletorModelos.para(esforco) -> ModeloEscolhido(gerador, identificador)`, que a SPEC-026 vai implementar com cadeia e, no futuro, por usuário |
| Aplicação | `aplicacao/responder.py` | O caminho atual vira `EstrategiaSimples`, sem mudança de comportamento. O `Responder` mantém escopo, perfil, reescrita, registro e pós-processamento (fontes, abstenção, sugestão) e delega a geração à estratégia escolhida |
| Aplicação | `aplicacao/multiagente/` (novo pacote) | `orcamento.py` (teto de chamadas, seguro entre threads), `ferramentas.py` (busca por classe, mapa, linha do tempo, numeração global), `prompts.py` (instruções de cada papel, com as regras fixas), `orquestrador.py`, `especialistas.py` (paralelo com `concurrent.futures`), `compositor.py`, `verificador.py` (com a escalada única) e `fluxo.py` (`EstrategiaMultiagente`) |
| Adaptadores | `adaptadores/chroma.py` | Filtro por `tipo_fonte` com `$in`, combinado com o de documentos por `$and`; `por_tipo` |
| Adaptadores | `adaptadores/gemini.py` | `formato_json` vira `response_mime_type="application/json"` |
| Adaptadores | `adaptadores/openai_compativel.py` (novo) | `GeradorOpenAICompativel(url_base, chave, provedor)`: `POST /chat/completions` com `urllib`, como o `github.py`, `response_format` JSON, tokens do `usage`, repetição no 429 (`Retry-After`) e no 5xx. Atende Groq e Ollama; OpenRouter, LM Studio e vLLM depois, sem código novo |
| Adaptadores | `adaptadores/modelos.py` (novo) | `SeletorModelosFixo`: o mapa esforço → (gerador, `provedor:modelo`) montado pela composição |
| Interface | `app/app_pages/chat.py` (e `app/interface.py`) | `[geral]` vira o selo "conhecimento geral" (badge do Streamlit) na renderização; as citações `[n]` seguem como hoje |
| Adaptadores | `adaptadores/sqlite/migracoes/018_multiagente.sql` | `consultas.modo`, `plano`, `veredito`, `chamadas`, `instrucoes_hash` e `marcas_gerais`; tabela `consultas_etapas` (consulta, ordem, papel, esforço, modelo, situação, tokens, latência, trechos, erro); `agente` no JSON de `ativos` |
| Composição | `composicao.py`, `.env.example` | `MODO_MULTIAGENTE`; `RAG_MODELO_LEVE`, `MEDIO` e `FORTE` (`gemini:`, `groq:` ou `ollama:` seguido do modelo), cada um com o modelo do perfil na Gemini quando ausente; `GROQ_API_KEY` e `OLLAMA_URL`. A validação diz que variável falta, nunca o valor |
| Contratos | `pyproject.toml` | Contrato novo: núcleo, interface e CLIs sem `langgraph`, `langchain`, `llama_index`, `haystack`, `crewai`, `semantic_router` e `google.adk` |
| Docs | `visao-geral.md`, `glossario.md`, `AGENTS.md`, skill, `testes-manuais/039-modo-multiagente.md` | Fluxo multiagente, termos novos (orquestrador, agente especializado, compositor, verificador, esforço, ferramenta de leitura), stack e regras |

Nenhuma dependência nova: `urllib`, `json` e `concurrent.futures` são da biblioteca padrão.

### Como cada critério será verificado

| Critério | Verificação |
| --- | --- |
| Plano e fallback | `tests/aplicacao/multiagente/test_orquestrador.py`: JSON válido, inválido, vazio, agente desconhecido, campo de repositório ignorado, falha do gerador → modo simples |
| Busca por classe | `test_ferramentas.py` com o índice falso (filtros e numeração global) e `tests/adaptadores/test_chroma.py` com o Chroma real em `tmp_path` (`$in` e `$and`) |
| Especialistas | `test_especialistas.py`: análise com citação, marcador de falta de evidência, falha isolada, contexto como dado |
| Compositor, RF12, RF14 e RNF06 | `test_fluxo.py`: fonte clicável, citação fora do conjunto não vira link, abstenção pelo limiar sem chamar especialista, instruções em português |
| Verificador e escalada | `test_verificador.py`: corrige, aprova, pede revalidação (uma só, mesmo se pedir duas), falha → resposta não verificada |
| Atribuição de origem e estilo | `test_compositor.py` e `test_verificador.py`: instruções com as marcas e o `Estilo`; `[geral]` em afirmação sobre o projeto vira erro do verificador; `test_fluxo.py`: sem evidência, a resposta ensina com `[geral]`, `abstencao` verdadeira e nenhuma fonte |
| Selo no chat | `tests/app/` com o `AppTest`: `[geral]` aparece como selo e não como link |
| Limite | `test_orcamento.py` e `test_fluxo.py` com teto baixo: partes prontas ou abstenção |
| Flag e regressão | As suítes atuais `test_responder*.py` sem mudança; `test_composicao.py` com `on`, `off` e valor inválido |
| Esforço e adaptador | `tests/adaptadores/test_openai_compativel.py` com HTTP falso; um teste de `integracao` com a Groq (pulado sem chave) |
| Registro | `tests/adaptadores/test_sqlite_consultas.py`: migração 018, etapas e plano gravados e lidos |
| Fronteiras | `uv run lint-imports` com o contrato novo |
| Qualidade aparente | Passo manual com as cinco perguntas e a impressão do humano |

### Riscos

| Risco | Mitigação |
| --- | --- |
| Cotas gratuitas (a Gemini Flash tem 20 chamadas por dia; a Groq limita tokens por minuto, o que pesa com especialistas em paralelo) | Esforço leve e médio na Groq ou num Flash-Lite; k por agente igual ao top-k do perfil; repetição no 429; os limites atuais de cada provedor são conferidos no `/implementar` e vão para `aprendizados.md` |
| Latência de 15 a 25 s, contra 5 a 12 s hoje (RNF09) | Especialistas em paralelo; latência por etapa registrada para decidir; o progresso por etapa no chat fica como sugestão |
| Modelos leves erram o JSON do plano ou do veredito | Modo JSON do provedor, leitura tolerante e fallback: plano inválido → modo simples; veredito inválido → resposta sem verificação, registrada |
| O conhecimento geral de um modelo leve está errado, ou o modelo marca como `[geral]` algo que afirma sobre o projeto | O selo deixa claro que não é fonte da Fábrica; o verificador recusa `[geral]` em afirmação sobre o projeto; `marcas_gerais` no registro mostra quanto da resposta veio de fora |
| A resposta aberta mexe nas métricas da tese (fidelidade e controle negativo) | A abstenção continua marcada; a pendência nova leva à SPEC-011 a decisão de tirar as frases `[geral]` antes do juiz |
| O verificador corta demais e a resposta fica pobre | Instrução de só remover ou ressalvar com motivo; a resposta do compositor fica no registro para comparar |
| Privacidade: provedores gratuitos recebem o código dos repositórios, inclusive os privados de projeto restrito, e alguns usam o dado do plano gratuito para treino | Pendência nova para decidir que provedores valem para projeto restrito antes de bolsistas usarem o modo |
| Cliente da Gemini usado por várias threads | Teste de `integracao` com dois especialistas em paralelo; se falhar, um cliente por thread na composição |
| Branch longa diverge da `dev` (a SPEC-020 também mexe no `responder` e no `IndiceVetorial`) | Trazer a `dev` para a branch a cada entrega integrada; a refatoração da tarefa 5 primeiro, para isolar a estratégia |
| Enquadramento acadêmico: a skill muda a regra 1, e o orientador ainda não opinou | A pendência "Modo multiagente com o orientador" segue aberta para o texto; a entrega não depende dela por decisão do humano |

### Sugestões para depois (não entram)

- SPEC-037: medir separadamente (a) só a busca por classe com uma chamada, (b) com os especialistas e (c) com o verificador. Mostra de onde vem o ganho.
- Trocar a chamada do orquestrador por um roteador sem LLM (semantic-router ou zero-shot), atrás da mesma interface, e medir.
- ~~Mostrar no chat o progresso por etapa (`st.status`) e o rastro do plano para o admin.~~ Entrou como modo desenvolvedor (abaixo).
- SPEC-026: a página de modelos edita o mapa de esforço no perfil versionado, com a cadeia de fallback por esforço; no futuro, cada usuário sobrescreve o mapa com a própria chave.

### Modo desenvolvedor (pedido do humano no `/implementar`, 2026-10-25)

Um depurador do sistema para o admin acompanhar cada etapa de uma pergunta, em qualquer modo. Decisões do humano: entra nesta spec, ao vivo etapa a etapa, com entrada e saída completas, e o rastro só na sessão (nenhuma tabela nova).

| Camada | Arquivo | O que muda |
| --- | --- | --- |
| Domínio | `dominio/depuracao.py` (novo) | `TipoEvento` (`chamada`, `busca`, `decisao`, `fim`) e `EventoDepuracao`: papel, título, instruções, entrada, saída, a `Etapa` da chamada e os trechos vistos |
| Portas | `portas/__init__.py` | Porta nova `Observador`: `__call__(evento)`, chamada de mais de uma thread (os especialistas rodam em paralelo) |
| Aplicação | `aplicacao/chamadas.py` | `Chamadas(observador=None)` avisa cada chamada ao fechar, com a entrada e a saída mascaradas (`sem_segredos`); a falha do observador é engolida, para não mudar a resposta |
| Aplicação | `simples.py`, `multiagente/fluxo.py`, `responder.py` | `Registro.avisar(...)`: busca (por classe, mapa, linha do tempo, revalidação), plano ou fallback, sem evidência, veredito e o fim (modo, chamadas, abstenção, latência). `Responder(..., observador=None)` |
| Aplicação | `aplicacao/conversas.py` | `Perguntar(..., observador=None)`: com observador, `exigir_admin` antes de tudo (RF11) |
| Interface | `app/interface.py`, `app/app_pages/chat.py`, `app/depurador.py` (novo) | Interruptor "Modo desenvolvedor" sob Configurações, em `st.session_state`; com ele ligado, o chat vira duas colunas e a da direita mostra o rastro. A pergunta roda numa thread; o observador da interface põe os eventos numa `queue.Queue`, e o script desenha cada um conforme chega (os especialistas rodam em threads sem contexto do Streamlit). No fim, o rastro vai para a sessão, por conversa, e a página recarrega |

Verificação: `tests/aplicacao/test_depuracao.py` (eventos na ordem, mascaramento, mesma resposta e mesmo registro com e sem observador, observador que falha, recusa para quem não é admin, os dois modos) e `tests/app/` com o `AppTest` (interruptor só para admin, painel com as etapas depois da pergunta, sem painel com o interruptor desligado).

Sem dependência nova: `threading` e `queue` são da biblioteca padrão.

## Tarefas

Cada tarefa é um commit e, quando é código, tem teste.

- [x] 1. Domínio dos agentes: `PapelAgente`, `Esforco`, especialidades, `Plano` com validação e leitura do JSON, `Veredito`, `Etapa`, `ModoResposta`
- [x] 2. Portas: `formato_json` no `Gerador`, `tipos` e `por_tipo` no `IndiceVetorial`, `SeletorModelos`; dublês atualizados
- [x] 3. Adaptadores Chroma (filtro por tipo e `por_tipo`) e Gemini (`formato_json`)
- [x] 4. Adaptador `GeradorOpenAICompativel` (Groq e Ollama) e `SeletorModelosFixo`
- [x] 5. Refatoração: o caminho atual vira `EstrategiaSimples`, com as etapas registradas, sem mudança de comportamento (suíte atual verde)
- [x] 6. Orçamento de chamadas e ferramentas de leitura (busca por classe, mapa, linha do tempo, numeração global)
- [x] 7. Orquestrador: instruções, plano em JSON e fallback para o modo simples
- [x] 8. Especialistas: instruções por papel, execução em paralelo, falta de evidência e falha isolada
- [x] 9. Compositor: estilo didático, atribuição de origem (`[n]` e `[geral]`), "por onde continuar", regras de organização e de diagrama, o caso sem evidência e as partes prontas quando o orçamento acaba
- [x] 10. Verificador (com as regras das marcas) e a revalidação única pelo especialista
- [x] 11. `EstrategiaMultiagente`: o fluxo completo, com abstenção que ensina o geral, fontes e sugestão de autores (testes de RF12, RF14, RNF06 e do limite)
- [x] 12. Registro: migração 018, `Consulta` e SQLite (modo, plano, veredito, chamadas, hash das instruções, marcas gerais, etapas, agente por trecho)
- [x] 13. Chat: o selo "conhecimento geral" no lugar de `[geral]` (`AppTest`)
- [x] 14. Composição: `MODO_MULTIAGENTE`, `RAG_MODELO_*`, `GROQ_API_KEY`, `OLLAMA_URL` e `.env.example`
- [x] 15. Contrato do import-linter contra frameworks de agentes
- [x] 16. Docs: `visao-geral.md`, `glossario.md` (também atribuição de origem e conhecimento geral), `AGENTS.md` (regras fixas ajustadas pelo ADR-0026), `requisitos` (o RF06, o RF12 e o RF14 no modo multiagente) e o roteiro do passo manual, com uma pergunta conceitual ("o que é um serializer e como o projeto usa?")
- [x] 17. Skill `tcc-rag-fabrica`: regra 1, decisões fechadas, limite de chamadas, regra de nome e escopo da avaliação (diff para o humano revisar)
- [x] 18. Depurador no núcleo: `EventoDepuracao`, porta `Observador` e `Chamadas` avisando cada chamada com entrada e saída mascaradas
- [x] 19. Depurador nas estratégias: buscas, plano, veredito e fim avisados; `Responder` e `Perguntar` com o observador, só para admin (RF11)
- [x] 20. Interface: interruptor "Modo desenvolvedor" em Configurações e painel à direita no chat, ao vivo, com o rastro na sessão (`AppTest`)
- [x] 21. Docs do modo desenvolvedor: `interface.md`, `visao-geral.md`, `glossario.md` e o roteiro do passo manual
- [x] 22. Modo desenvolvedor desde o início (verificação de 2026-10-25): avisar o início de cada chamada, com o papel e o modelo, e o painel mostra o passo em andamento até a chamada voltar
- [x] 23. Teste de integração da Groq com um modelo que ela aceita (verificação de 2026-10-25)

## Verificação

**2026-10-25, commit `bf617ad`.** Resultado: todos os critérios passaram; o passo manual passou com uma limitação conhecida, tratada na SPEC-043.

| Critério | Como | Resultado |
| --- | --- | --- |
| ADR-0025 (Proposto) | Leitura de `docs/adr/0025-modo-multiagente-implementacao-propria.md` | Passou (rodada anterior, sem mudança no ADR) |
| Skill, `AGENTS.md` e `visao-geral.md` | Revisão do diff pelo humano | Passou (rodada anterior) |
| Plano e fallback | `tests/aplicacao/multiagente/test_orquestrador.py` | Passou |
| Busca por classe e falha isolada | `test_ferramentas.py`, `test_especialistas.py`, `tests/adaptadores/test_chroma.py` | Passou |
| Ferramentas de leitura | `test_fluxo.py` | Passou |
| Compositor, RF12, RF14, RNF06 | `test_fluxo.py`, `test_compositor.py` | Passou |
| Verificador e revalidação | `test_verificador.py` | Passou |
| ADR-0026 e regras do `AGENTS.md` | Leitura | Passou (rodada anterior) |
| Atribuição de origem | `test_compositor.py`, `test_verificador.py` | Passou |
| Sem evidência ensina o geral | `test_fluxo.py` | Passou |
| `Estilo` | `test_compositor.py` | Passou |
| Selo "conhecimento geral" e marcas no registro | `tests/app/test_chat.py`, `test_interface.py`, `test_sqlite_consultas.py` | Passou |
| Limite de chamadas | `test_chamadas.py`, `test_fluxo.py` | Passou |
| Flag e regressão | `test_composicao.py`; `tests/aplicacao/test_responder*.py` | Passou |
| Esforço por papel e adaptador | `test_openai_compativel.py` com HTTP falso; `uv run pytest -m integracao tests/adaptadores/test_openai_compativel.py` | Passou (1 passed, com `RAG_MODELO_*` e `GROQ_API_KEY` no `.env`) |
| Registro (migração 018) | `tests/adaptadores/test_sqlite_consultas.py` | Passou |
| Contrato contra frameworks | `uv run lint-imports` | Passou (9 contratos) |
| Passo manual no app | Humano, com o roteiro | **Passou, com limitação** (humano): duas perguntas sobre o ramo `dev` do `fabricaTransparencia` ("Desenhe um diagrama do projeto com base no que está rodando na dev" e "O que já tem desenvolvido na dev do repo?") saíram como **abstenção errônea**. O `dev` está ingerido (166 chunks de código e 9 de documentação o trazem em `ramos`); a recuperação não liga a pergunta ao ramo que ela nomeia. Fica como limitação conhecida e vai para a [SPEC-043](../backlog/043-ramos-principais-e-em-andamento.md) |
| Modo desenvolvedor | `tests/aplicacao/test_depuracao.py`, `tests/app/test_depurador.py`; passo manual do humano | Passou (humano: o painel mostra as etapas ao vivo desde o início) |
| Testes passam | `uv run pytest` | Passou |

```
$ uv run pytest
1096 passed, 4 deselected, 5 warnings in 47.72s
$ uv run lint-imports
Contracts: 9 kept, 0 broken.
$ uv run pytest -m integracao tests/adaptadores/test_openai_compativel.py
1 passed, 11 deselected in 6.67s
```

Limitação conhecida (sem correção nesta spec): abstenção errônea em perguntas que nomeiam um ramo, tratada na SPEC-043.

## Revisão acadêmica

**2026-10-25, commit `29164ac`.** CBBs: B2 (recuperação e resposta com citação, agora por classe) e B4 (autoria, pelo agente da A5), com C4 no registro por etapa. Objetivo: o de recuperação e resposta (B2) e o de demonstração da DSR; entra como Bônus, por pedido do humano. Resultado: sem ajuste de código.

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| Rastreio, taxonomia, avaliação honesta, reprodutibilidade, segredos e divergências | Sem ressalva | Aceito |
| Reabre a regra "RAG, não agente" (até 9 chamadas, pipeline planejado, sem tool calling) | Aceitar como está; o enquadramento segue na pendência "Modo multiagente com o orientador" | Aceito |
| "RAG sem A3" no multiagente: não há exclusão de classe e o plano pode acionar A3 | Registrar como pendência para a SPEC-010 e a 037 | `pendencias.md` |
| Abstenção errônea ao nomear um ramo; prazo do multiagente frente ao caminho crítico | Registrar como pendência | `pendencias.md`, SPEC-043 |
| `[geral]` e a fidelidade do RAGAS | Já pendente (ADR-0026) | `pendencias.md` |

**Para o texto**
- Cap. 4: o fluxo do modo multiagente (orquestrador, quatro especialistas por classe, compositor e verificador) e a tabela de papéis, esforço e teto de 9 chamadas; o motivo de implementação própria, sem framework nem tool calling (ADR-0025), e da atribuição de origem `[n]` e `[geral]` (ADR-0026).
- Cap. 5: o registro por etapa (`consultas_etapas`) dá latência, tokens e chamadas por papel; a ablação entre os modos (SPEC-037) é a comparação válida, nunca com agentes autônomos.
- Pergunta provável da banca: "isso não é um agente?" A resposta: pipeline planejado, ferramentas só de leitura do índice, teto fixo, sem laço do modelo.
- Limitação para o texto: a recuperação não conhece o ramo que a pergunta nomeia (SPEC-043).

## Desvios e notas

- `/plano` de 2026-10-25, decisões do humano:
  - As dependências (SPEC-010, 011 e 031 e as três pendências) foram dispensadas: a entrega é um spin-off para decidir se o projeto muda de abordagem.
  - Implementação própria mais o adaptador compatível com a OpenAI, depois da comparação com semantic-router, LlamaIndex `RouterRetriever`, Haystack `TransformersZeroShotTextRouter`, LangGraph, Google ADK e CrewAI (ADR-0025).
  - Fluxo híbrido: pipeline planejado com verificador como regra; um especialista revalida, uma vez, quando o verificador tem dúvida.
  - Modelos leves e vários provedores, tudo gratuito, com a Groq. No futuro, cada usuário escolhe o modelo e informa a própria chave (BYOK): virou pendência e trabalho futuro no ADR-0025.
  - Papéis: um agente por classe, com a autoria por LLM.
  - Sem comparação lado a lado: o sistema muda de vez para o modo multiagente (flag ligada por padrão), e a comparação é a memória de uso do humano.
- Ajuste do humano no mesmo `/plano`, depois da aprovação:
  - o ecossistema fica mais aberto e didático, com liberdade para ensinar e a origem de cada afirmação marcada (`[n]` ou `[geral]`; ADR-0026);
  - a persona (aluno, didático e livre; professor, técnico) vira a SPEC-040, definida pelo admin;
  - a busca na internet vira a SPEC-041, depois de usar o modo didático.

  A 039 cria só a interface `Estilo`, com o didático como padrão.
- Critério ajustado: "a CLI de avaliação roda os dois modos" saiu, porque a CLI só existe com a SPEC-010. A flag fica dentro do `responder`, e a CLI a herda.
- Critérios novos: ferramentas de leitura, verificador com a escalada, esforço por papel com o adaptador compatível com a OpenAI, contrato contra frameworks e passo manual.
- O esforço por papel vem do `.env` e não do perfil versionado. Uma consulta registra o modelo de cada etapa (RNF03), mas trocar o `.env` não cria versão do perfil. A SPEC-026 leva o mapa para o perfil.
- Critério de corte: sem tempo ou sem ganho aparente, a spec vai para `finalizadas/` como "Abandonada (resultado do spin-off)", e o ADR-0025 registra o motivo.
- Roadmap de 2026-10-25: o modo multiagente contraria duas decisões que a skill marca como fechadas ("RAG, não agente" e "nenhuma comparação entre RAG e agentes"). O humano aprovou a mudança e pediu que a spec inclua a atualização da skill. O enquadramento no texto (KAM, IT-CMF, objetivos específicos) segue com o orientador na pendência "Modo multiagente com o orientador".
- `/implementar` de 2026-10-25, mudanças de plano:
  - A porta `IndiceVetorial` ganhou `por_tipo` e manteve o `mapa`, que no Chroma passou a chamar `por_tipo`: o modo simples continua igual. O `por_tipo` do Chroma entrou na tarefa 2, porque o teste das portas confere o adaptador.
  - A `EstrategiaSimples` e os auxiliares da busca e das fontes (`juntar_trechos`, `com_fontes`, `em_ordem_cronologica`) foram para `aplicacao/simples.py`, e o `responder.py` os reexporta. Assim o pacote `multiagente` os usa sem import circular com o `Responder`, que monta a estratégia.
  - O teto de chamadas e o registro das etapas ficam em `aplicacao/chamadas.py` (`Chamadas`), usado pelos dois modos, no lugar de `multiagente/orcamento.py`.
  - No modo simples, a etapa fica sem latência própria (`latencia_ms` nula): o relógio falso da suíte atual avança a cada leitura, e medir cada etapa mudaria a latência da consulta nos testes que não podem mudar. A latência da consulta continua medida.
  - Dois casos que o Plano não previa: numa pergunta de histórico (`historico` no plano) sem o especialista do porquê, ele entra com a pergunta como subpergunta, para a linha do tempo ter quem a leia; e, se todos os especialistas com evidência falharem, a pergunta segue o modo simples, como na falha do orquestrador. O registro marca os dois casos de fallback como `simples-por-falha`.
  - O verificador aceita uma lista de pedidos de revalidação e atende só o primeiro válido.
  - O contrato contra frameworks de agentes não lista `google.adk`: o import-linter recusa subpacote de pacote externo, e o `google` inteiro já é proibido no núcleo, na interface e nas CLIs. Entraram também `openai` e `groq`, os SDKs que o adaptador dispensa.
- `/implementar` de 2026-10-25, pedido do humano: o modo desenvolvedor (o rastro na interface, antes fora do escopo) entrou nesta spec como as tarefas 18 a 21. O humano escolheu o painel ao vivo, entrada e saída completas e o rastro só na sessão, sem tabela nova. A `Etapa` registrada não muda: o conteúdo das chamadas não vai para o banco.
- Resultado do spin-off (humano, 2026-10-25): **sucesso**. As respostas saem com qualidade no uso. A branch será lapidada e levada para a `dev`, e o projeto volta o rumo para o RAG agêntico. O gargalo é o provedor: a Gemini responde sobrecarregada. A análise e a otimização dos modelos por papel viraram a [SPEC-042](../finalizadas/042-modelos-por-agente.md).
