# SPEC-019: Diagramas mermaid nas respostas

- **Status:** Concluída (2026-10-21)
- **Tipo:** feat
- **Requisitos:** RF07
- **CBBs:** B2
- **ADRs relacionados:** ADR-0001
- **Depende de:** SPEC-007
- **Marco:** Complementos
- **Branch:** `feat/019-mermaid`
- **PR:** #29

## Objetivo

Perguntas sobre estrutura ou fluxo recebem, além do texto, um diagrama mermaid renderizado no chat.

## Fora do escopo

- Diagrama em perguntas que não são de estrutura ou fluxo.
- Rodar a avaliação. Como esta spec fecha antes da SPEC-010, o diagrama entra nas respostas avaliadas; como tratá-lo nas métricas com juiz fica para a SPEC-011 (sugestão em "Desvios e notas").
- Termos do gatilho editáveis no perfil (RF09 e RF10, SPEC-017): o gatilho é regra fixa, no código.
- Diagrama na abstenção.

## Pronto quando

- [x] O prompt só pede diagrama quando a pergunta é sobre estrutura ou fluxo (teste do montador do prompt).
- [x] Uma pergunta sobre um fluxo exibe o diagrama renderizado (RF07; passo manual).
- [x] Um diagrama com erro de sintaxe aparece como código, sem quebrar a resposta (teste).
- [x] Um número entre colchetes dentro do diagrama não vira citação nem fonte (teste do `responder`).
- [x] `uv run lint-imports` passa (RNF01).
- [x] Testes passam.

Mudança na leitura: entrou o critério das citações. O `responder` lê `[n]` como citação (RF12), e um nó mermaid como `A[1]` viraria fonte.

## Plano

Um módulo novo no domínio, que separa e confere os diagramas, uma nota a mais no prompt e a renderização no chat. Nenhuma porta, tabela, migração ou dependência nova; nenhum contrato novo do import-linter.

### Decisões do plano

| Decisão | Motivo |
| --- | --- |
| O gatilho é uma lista fixa de termos (fluxo, estrutura, arquitetura, diagrama, etapas, sequência, ciclo de vida, pipeline, "como funciona", "como se organiza", "relação entre", em português e inglês), sem acento e sem caixa, aplicada à pergunta de busca (a reescrita, quando há histórico) | O RF07 pede o diagrama só "quando cabe", para não poluir a avaliação. Um termo fixo é determinístico e testável; pedir ao LLM que decida mudaria o prompt de toda pergunta. A reescrita entende "e o fluxo do frontend?" com o contexto. |
| O pedido vai como "Nota do sistema" no conteúdo, como o alerta de segredo, e as `INSTRUCOES` não mudam | Em pergunta que não é de estrutura nem de fluxo, o prompt fica idêntico ao de hoje, byte a byte. A comparação com as rodadas anteriores e a regra 6 da skill (reprodutibilidade) ficam preservadas. |
| A nota pede uma explicação didática das partes que os trechos mostram e de como se ligam, com citação no texto, e um só bloco ` ```mermaid `, `flowchart` ou `sequenceDiagram`, até 15 nós, rótulos entre aspas, em português, só com elementos dos trechos e sem citação dentro do diagrama. Com estrutura parcial nos trechos, desenha e explica a parte que há e diz o que falta, sem `SEM_EVIDENCIA`; sem nenhuma parte, nenhum diagrama (tarefa 6) | Mantém o diagrama apoiado na evidência (RF12, RF14) e dentro do que o validador aceita. |
| O domínio separa a resposta em texto e diagramas (`dominio/diagramas.py`) e confere cada diagrama: cabeçalho de tipo conhecido (`flowchart`/`graph` com direção, `sequenceDiagram`, `classDiagram`, `stateDiagram-v2`, `erDiagram`), colchetes, parênteses, chaves e aspas balanceados, sem `click` nem diretiva `%%{init}%%`, e até 60 linhas | O Streamlit 1.66 mostra só "Mermaid diagram error" quando a sintaxe falha, sem o código; o RF07 pede o código. Não há parser de mermaid em Python, e uma dependência para isso não se justifica. A conferência é conservadora: pega o erro comum do LLM e recusa o que pode virar link (o contexto é dado, não instrução). O erro que passar dela ainda aparece no aviso do Streamlit, sem quebrar o resto da resposta. |
| O chat desenha o diagrama válido com `st.mermaid_chart(alt=...)` e o inválido com `st.code(language="text")` e uma legenda | O `st.mermaid_chart` dá nome acessível ao diagrama e o botão de copiar o código; o `st.markdown` também renderizaria, mas sem `alt`. O texto da resposta é guardado como veio; a conversão é só na tela. |
| O `responder` renumera citações só fora dos blocos mermaid | Um nó `A[1]` não é citação (RF12). Dentro do diagrama, o texto fica como o modelo escreveu. |

### Partes

| Parte | Módulo | Serve a |
| --- | --- | --- |
| Domínio: `Segmento` (texto ou diagrama, com o código e se é válido), `separar_diagramas(texto) -> list[Segmento]` e `diagrama_valido(codigo) -> bool`. | `dominio/diagramas.py` | RF07 |
| Prompt: `pede_diagrama(pergunta) -> bool` e a nota no `montar_conteudo` quando ele dá verdadeiro. | `aplicacao/prompt.py` | RF07, RF12 |
| `responder`: `_com_fontes` aplica as duas expressões de citação só nos segmentos de texto. | `aplicacao/responder.py` | RF12 |
| Interface: `mostrar` percorre os segmentos: texto com `st.markdown`, diagrama válido com `st.mermaid_chart`, inválido com legenda e `st.code`. Vale para o histórico, que vem do banco. | `app/app_pages/chat.py` | RF07 |
| Documentação: fluxo da pergunta em `visao-geral.md`, RF07 em `docs/requisitos/funcionais.md` (gatilho e conferência), o aviso do Streamlit 1.66 em `aprendizados.md` e o passo manual em `docs/testes-manuais/`, se ficar para depois. | docs | — |

**Contratos do import-linter:** nenhum novo. `dominio/diagramas.py` só usa a biblioteca padrão; o chat chama o domínio para desenhar, como já faz com `Resposta` e `Fonte`.

**CBB e métrica:** o RF07 é Could e serve ao B2 (busca e acesso ao conhecimento): a resposta sobre estrutura ou fluxo fica mais legível. Não tem métrica própria. Na avaliação, o gatilho limita o efeito às perguntas de estrutura ou fluxo do golden; o resto das respostas não muda.

### Como cada critério será verificado

| Critério | Verificação |
| --- | --- |
| O prompt só pede diagrama em estrutura ou fluxo | `tests/aplicacao/test_prompt.py`: "Qual o fluxo de login?" e "How is the project structured?" levam a nota; "Quem escreveu o login?" e "Por que trocaram o banco?" não, e o conteúdo é igual ao de hoje. As `INSTRUCOES` não mudam. |
| Diagrama renderizado numa pergunta de fluxo | Passo manual com o app e o Gemini, num repositório ingerido. Se o ambiente não permitir, vai para `docs/testes-manuais/019-mermaid.md`. |
| Diagrama com erro aparece como código | `tests/dominio/test_diagramas.py` (cabeçalho desconhecido, colchete aberto, aspas, `click`, `%%{init}%%`, bloco sem fechamento) e `AppTest` do chat: resposta com diagrama inválido mostra o texto, um `code` com o diagrama e as fontes, sem exceção; com diagrama válido, sem `code`. |
| Número no diagrama não vira citação | Teste do `responder`: resposta com `A[1] --> B[2]` dentro do bloco e `[2]` no texto cita só o trecho 2, e o bloco fica intacto. |
| `lint-imports` e testes | `uv run lint-imports` e `uv run pytest`. |

### Riscos

| Risco | Mitigação |
| --- | --- |
| A conferência deixa passar um erro que o mermaid recusa | O Streamlit mostra o aviso no lugar do diagrama e o resto da resposta segue. Registrar no passo manual se acontecer. |
| O gatilho por termo erra: pede diagrama onde não cabe, ou não pede onde caberia | A nota manda não fazer diagrama sem estrutura nos trechos. Os termos ficam numa constante, fácil de ajustar; o efeito no golden aparece na SPEC-010. |
| O código do diagrama pesa no RAGAS (fidelidade e relevância) | Sugestão para a SPEC-011 em "Desvios e notas". |
| O diagrama aumenta a resposta e os tokens | Limite de 15 nós na nota; os tokens já ficam em `consultas` (RF16). |

## Tarefas

- [x] 1. Domínio: separar e conferir diagramas, com testes (`feat: split and validate mermaid diagrams in answers`).
- [x] 2. Prompt: gatilho de estrutura ou fluxo e nota do diagrama, com testes (`feat: ask for a mermaid diagram on structure and flow questions`).
- [x] 3. `responder`: citações só fora dos diagramas, com teste (`fix: ignore brackets inside mermaid diagrams when citing`).
- [x] 4. Chat: diagrama com `st.mermaid_chart` e o inválido como código, com `AppTest` (`feat: render mermaid diagrams in chat with code fallback`).
- [x] 5. Documentação: visão geral, RF07, aprendizado e passo manual (`docs: document mermaid diagrams in answers`).
- [x] 6. Ajuste do humano: nota do diagrama mais branda e didática, com estrutura parcial aceita, com teste (`fix: make the mermaid note didactic and accept partial structure`).

## Verificação

**Data:** 2026-10-21. **Commit verificado:** `1b50422`.

| Critério | Como | Resultado |
| --- | --- | --- |
| O prompt só pede diagrama em estrutura ou fluxo | `tests/aplicacao/test_prompt.py`: 11 perguntas de estrutura ou fluxo levam a nota; 4 outras não, e o conteúdo fica igual ao de antes; hash das `INSTRUCOES` inalterado | Passou |
| Pergunta de fluxo exibe o diagrama renderizado | Passo manual no app com o Gemini ("Desenhe um diagrama do projeto para mim", `fabricaTransparencia`): a primeira rodada virou abstenção do modelo; depois da tarefa 6, o diagrama apareceu desenhado, com texto e fontes (confirmado pelo humano) | Passou |
| Diagrama com erro aparece como código | `tests/dominio/test_diagramas.py` (11 casos inválidos, bloco sem fechamento) e `AppTest` do chat (`code` com o diagrama, legenda, texto e fontes; sem `code` no válido) | Passou |
| `[n]` no diagrama não vira citação | `tests/aplicacao/test_responder.py::test_colchete_dentro_do_diagrama_nao_vira_citacao` | Passou |
| `uv run lint-imports` passa | `uv run lint-imports` | Passou |
| Testes passam | `uv run pytest` | Passou |

```
================ 797 passed, 1 deselected, 5 warnings in 29.71s ================
Contracts: 6 kept, 0 broken.
```

## Revisão acadêmica

**Data:** 2026-10-21. **Commit revisado:** `80c8595`.

**CBB e objetivo:** B2 (busca e acesso ao conhecimento), RF07 (Could). Avança o objetivo específico 4 (exploração dos ativos em linguagem natural, com citação) na etapa de demonstração da DSR.

**Sem ressalva:** rastreio (#1), RAG e não agente (#3), taxonomia e A3 (#4), mesmo `responder` (#5), objetivo e DSR (#8) e prazo (#10).

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| #7 A nota abrandada aceita estrutura parcial; no teste real o diagrama trouxe setas que nenhum trecho mostra, e a abstenção pode cair nas perguntas de projeto inexistente com termo do gatilho | Registrar como pendência | `pendencias.md`: "Nota do diagrama e fidelidade"; conferir na SPEC-010/011 |
| #2 Gatilho amplo, diagrama sem registro em `consultas` e sem tratamento no juiz | Registrar como pendência | `pendencias.md`: "Diagrama no golden e nas métricas" (SPEC-004, 010, 011 e 012) |
| #9 Pergunta sobre o projeto inteiro não acha a estrutura | Registrar como pendência | `pendencias.md`: "Mapa do repositório" (spec nova, antes da SPEC-010) |
| #11 O RF07 da skill estava defasado em relação ao repositório | Ajustado nesta entrega | `references/requisitos.md` e `references/arquitetura.md` da skill, sem tarefa nova (só documentação) |

**Para o texto (capítulos 4 e 5):**
- **Decisão:** o gatilho é uma regra fixa, e o pedido vai como nota no conteúdo, com as instruções intactas. É o que preserva a comparação entre rodadas e a reprodutibilidade; sem isso, o diagrama alteraria o prompt de toda pergunta.
- **Conferência:** a validação do diagrama no domínio, sem dependência, é conservadora. O Streamlit 1.66 esconde o código quando a sintaxe falha, e a conferência recusa o que pode virar link, porque o contexto é dado e não instrução.
- **Achado para a discussão:** a primeira nota levou a uma abstenção do modelo (consulta 12) porque a recuperação por trechos não alcança a estrutura do projeto inteiro. A correção didática trouxe um segundo achado, as ligações deduzidas e não citadas. Os dois alimentam a seção de limitações e o trabalho futuro (mapa do repositório).
- **Pergunta provável da banca:** como o diagrama entra nas métricas com juiz? A resposta depende da decisão da SPEC-011.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- **Sugestão (SPEC-011):** decidir se o bloco mermaid sai da resposta antes do juiz do RAGAS ou se conta como afirmação. A escolha muda a fidelidade das perguntas de estrutura ou fluxo e precisa ir para o texto.
- **Sugestão (SPEC-012 ou painel):** registrar em `consultas` se o diagrama foi pedido e se veio válido, para medir o gatilho.
- **Tarefa 1:** a conferência também recusa, só no `flowchart`/`graph`, um parêntese ou colchete aberto no meio de um rótulo sem aspas (`A[Login (OAuth)]`), o erro mais comum do modelo, que o balanceamento sozinho deixaria passar. Formas como `A[(Banco)]` e `A([Fila])` seguem aceitas. No `erDiagram`, as chaves da cardinalidade (`||--o{`) ficam fora da contagem.
- **Tarefa 5:** o passo manual (diagrama desenhado numa pergunta de fluxo, com o Gemini) fica para o `/verificar`, que o executa ou o registra em `docs/testes-manuais/019-mermaid.md` se o ambiente não permitir.
- **Tarefa 6 (ajuste do humano, 2026-10-21):** no teste do humano, "Desenhe um diagrama do projeto para mim" (`fabricaTransparencia`) virou abstenção do modelo (consulta 12, origem `modelo`). A busca trouxe PRs, issues, o PDF de reunião, um chunk de autoria e o `package.json`: nenhum chunk descreve o projeto inteiro, e seis formulações da busca, sondadas sem gerar, também não trouxeram os arquivos de código. A primeira nota mandava não fazer diagrama "se os trechos não sustentarem a estrutura", e o modelo leu isso como falta de evidência. O humano pediu uma nota mais branda e didática. A nota nova pede que se expliquem as partes que os trechos mostram e como se ligam, que se desenhe a parte que há e que se diga o que falta, sem `SEM_EVIDENCIA` só por faltar a estrutura completa. Os limites ficam: elementos só dos trechos, citação no texto, nenhum diagrama sem nenhuma parte. Numa chamada real com os mesmos trechos e o perfil v1 (temperatura 0,2), saíram a explicação com citações, um `flowchart` com `subgraph` que passa na conferência e o que falta. As `INSTRUCOES` e o prompt fora do gatilho seguem iguais.
- **Temperatura:** o humano cogitou subir a temperatura. Ela não foi mexida: vem do perfil ativo (RF09), e trocá-la é uma versão nova do perfil em Admin › Perfil, que vale para todas as perguntas e para a avaliação, e não regra no código. A chamada real com 0,2 bastou.
- **Sugestão (fora do escopo):** um chunk "mapa do repositório" na ingestão, com a árvore de pastas e os arquivos principais, para que perguntas sobre o projeto inteiro achem a estrutura. Mexe no worker e no índice avaliado; fica para o `/roadmap`, antes da SPEC-010.
