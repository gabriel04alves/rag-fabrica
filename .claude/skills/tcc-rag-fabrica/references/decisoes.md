# Decisões

Consolidado em 21/10/2026. Quando uma pendência for resolvida, mova-a para a seção certa, registre a data e espelhe no `DECISOES.md` do repositório.

## Sumário

1. Fechadas: não reabrir
2. Assumidas: valem até Gabriel dizer o contrário
3. Pendentes com Gabriel
4. Pendentes com o orientador
5. Fora do escopo
6. Bônus
7. Cronograma e ordem de corte

## 1. Fechadas: não reabrir

| Decisão | Motivo |
|---|---|
| O sistema é RAG, não agente autônomo: nenhum tool calling nativo, nenhum laço decidido pelo modelo, nenhuma ferramenta que escreve ou acessa a rede | Enquadrá-lo como agente exporia o trabalho a perguntas da banca sem resposta, invalidaria o desenho da avaliação com RAGAS e desmontaria a âncora no KAM e no IT-CMF. **Reaberta em 2026-10-25 pelo humano:** o modo multiagente (SPEC-039, ADR-0025) acrescenta orquestrador, especialistas por classe, compositor e verificador, num pipeline planejado com teto de 9 chamadas, atrás da flag `MODO_MULTIAGENTE`. O modo simples, de duas chamadas, continua disponível. O enquadramento segue com o orientador |
| Nenhuma comparação entre RAG e agentes autônomos, em nenhuma parte do texto ou do código | Descartada explicitamente. **Ajuste de 2026-10-25:** comparar o modo simples com o multiagente do mesmo sistema (ablação, SPEC-037) é permitido; a comparação com agentes autônomos continua descartada |
| O sistema pode vir a ser componente do harness de um agente, mas não é um agente | A distinção está fechada |
| CBBs implementados: B2, B3, B4, C1, C2, C4; diagnosticados: A1, A2, A3; fora: B1, C3 | Recorte fechado em agosto de 2026 |
| A classe A3 é o diferencial da taxonomia | Registra o porquê das decisões, que agentes de código não acessam |
| Uma collection do Chroma por repositório | O filtro por metadado numa collection única, com HNSW grande, estourava a RAM |
| O controle negativo cruzado é obrigatório | Sem ele, a vantagem do RAG fica confundida com a assimetria de corpus |
| Interface em Streamlit puro, sem Django | Escolhido em outubro de 2026 após comparar Gradio, Streamlit + Django, Django com templates, DRF + Vue e DRF + Astro |
| tept e infraestrutura AWS removidos | Escopo antes de infraestrutura; não são objeto de pesquisa |
| Os objetivos específicos são revisados antes do Cap. 4 | Resultado sem objetivo correspondente é penalizado na rubrica (item VI) |

## 2. Assumidas: valem até Gabriel dizer o contrário

Foram propostas na especificação e aceitas sem objeção. Siga-as; se uma tarefa depender de mudá-las, pergunte.

- Python 3.13 com uv; Streamlit 1.59 ou superior.
- SQLite em modo WAL para catálogo, conversas e log; disco para a camada bruta.
- EmbeddingGemma 2 local em CPU, só o núcleo de texto, a 768 dimensões, com o Harrier-0.6b como alternativa configurada (ADR-0023, aceito em 2026-10-24; substituiu o `gemini-embedding-2` do ADR-0020 para tirar a cota diária da ingestão). A revisão dos pesos fica fixada e entra no nome da collection. O embedder do índice avaliado é congelado antes da avaliação.
- Docker Compose como forma de entrega, rodando localmente.
- Núcleo novo, usando a POC antiga (`gabriel04alves/poc_tcc`) só como referência de conhecimento, não como base de código.
- O projeto é a unidade de escopo da conversa; projetos nunca se misturam.
- Sincronização agendada e sob demanda no lugar de ingestão a cada commit.
- "Pesos do modelo" viram parâmetros de geração em perfis versionados; a chave de API fica no `.env`.
- Guardrails em duas camadas: política editável pelo admin e regras fixas no código.
- Login pelo Google (`st.login`) e só dois papéis, admin e usuário.
- Autoria exibida pelo handle do GitHub, nunca pelo e-mail.

## 3. Pendentes com Gabriel

- [ ] **Gerador:** escolher e congelar a versão do Gemini Flash (a POC usa o 2.5 Flash; a API já anuncia o 3.8 Flash).
- [ ] **Juiz do RAGAS:** escolher o modelo, diferente do gerador.
- [ ] **RF08:** confirmar a leitura "tipos de pergunta da taxonomia".
- [ ] **RF05:** confirmar que os livros saem do escopo.
- [ ] **RF04:** upload só de documentação deliberada (A2) ou também de atas e planos (A4). Recomendação: só A2, porque abrir o A4 mexe numa delimitação já escrita e cria perguntas novas no golden.
- [ ] **Repositórios privados:** ingerir só o que todos os membros da Fábrica já veem no GitHub, em vez de construir permissão por projeto. Só importa se houver outros usuários.
- [ ] **Nome das classes da taxonomia:** as letras A1–A5 colidem com os CBBs A1–A3. Decidir antes da primeira indexação.
- [ ] **Golden:** trocar "50 perguntas em 3 repositórios" por "50 perguntas em 3 projetos".

Enquanto uma pendência estiver aberta, siga a recomendação registrada, marque `PENDENTE:` no código e cite a pendência no resumo da entrega.

## 4. Pendentes com o orientador

- [ ] **Avaliação com bolsistas:** entra? É dispensada de CEP? Define o RNF10, o objetivo específico 5 e o texto do termo de consentimento. O RF11 já não depende dela: o login entra de qualquer forma (decisão de 2026-10-20, SPEC-014).
- [ ] **Precedente:** o laboratório de Moura et al. (2021) é a própria Fábrica? Se for, o trabalho tem baseline institucional publicada.
- [ ] **IT-CMF:** qual revisão adotar.
- [ ] **Estrutura:** Cap. 4 separado ou fundido ao Cap. 3.
- [ ] **Fontes:** aceitação de preprints e literatura cinzenta (afeta a seção de harness engineering).
- [ ] **Harness:** confirmar que a seção é de delimitação, não comparativa.
- [ ] **Uso de IA:** como declarar o uso de IA no desenvolvimento.

Quando uma tarefa depender de uma destas, avise o Gabriel em vez de presumir a resposta.

## 5. Fora do escopo

Cada item fica escrito como delimitação justificada, não como omissão.

| Item | Por quê |
|---|---|
| Base técnica externa, livros (RF05) | Não é memória organizacional, compete com A3 na recuperação e levanta questão de direito autoral |
| Ingestão por webhook a cada commit | Exige endpoint público; a sincronização agendada cobre o pedido |
| Comparação de embeddings ou de chunkings | Responde outra pergunta de pesquisa e dobraria a indexação |
| Classe A4 (atas, backlog, planos de sprint) | Fica fora do repositório e tem custo de ingestão alto |
| CBBs B1 (cultura) e C3 (gestão de armazenamento) | Fora do alcance de um artefato técnico |
| OCR de PDF escaneado | Custo sem ganho para a avaliação |
| Permissão por projeto | Desnecessária enquanto valer a regra de ingerir só o que todos veem |
| Ajuste fino de modelos | Fora do método e do prazo |
| Infraestrutura de nuvem própria (tept, AWS) | Removida |
| Comparação com agentes autônomos | Descartada em definitivo (a ablação entre o modo simples e o multiagente do próprio sistema é outra coisa e fica na SPEC-037) |

## 6. Bônus

Só entram com folga, e nesta ordem:

1. **Busca híbrida (BM25 + vetorial):** se o núcleo fechar até 25/10. Usa FTS5 no mesmo SQLite, sem refazer os embeddings; é a única variação com retorno claro em código, por causa dos identificadores.
2. **Exposição via MCP:** cenário de demonstração opcional. Vira só mais uma entrada do núcleo e pode reenquadrar a seção de harness como justificativa de projeto.

## 7. Cronograma e ordem de corte

Planejado em 04/10/2026. O plano não tem folga.

| Semana | Foco | Pronto quando |
|---|---|---|
| 05–11/10 | Fundação, levantamento e pergunta ao orientador | 3 projetos escolhidos e teste do A3 respondido |
| 12–18/10 | Fatia vertical, depois ingestão completa | Uma pergunta de "por quê" respondida com citação; catálogo com contagem por classe |
| 19–25/10 | Interface, log de consultas, autoria na resposta | Consulta feita no chat aparece em `consultas` |
| 26/10–01/11 | Harness de avaliação | Tabela de resultados das quatro configurações |
| 02–15/11 | Caps. 4 e 5 com os números | Texto entregue ao orientador |

Se atrasar, corte nesta ordem: primeiro a busca híbrida, depois a classe A5 (RF13), que dói mas não invalida a tese.
