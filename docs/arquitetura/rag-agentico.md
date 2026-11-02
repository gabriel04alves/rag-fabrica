# RAG agêntico

Como o modo agêntico responde, papel por papel, como está no código, e por que cada peça existe. É a base do Cap. 4 do TCC e o ponto de entrada de quem chega ao projeto: orientador, banca e a próxima equipe da Fábrica.

- **O que é:** o modo multiagente do `responder` (`MODO_MULTIAGENTE=on`, padrão desde a SPEC-039). Um orquestrador planeja, especialistas por classe da taxonomia leem o índice, um compositor escreve a resposta e um verificador a confere. O modo simples, com uma busca e uma chamada, é só a queda (roadmap de 2026-10-30, segundo).
- **Decisões:** [ADR-0025](../adr/0025-modo-multiagente-implementacao-propria.md) (implementação própria, teto de 9 chamadas) e [ADR-0026](../adr/0026-resposta-aberta-com-atribuicao-de-origem.md) (`[n]` e `[geral]`), os dois Propostos; [ADR-0018](../adr/0018-geracao-com-fallback-entre-provedores.md) e [ADR-0028](../adr/0028-cadeia-de-modelos-por-papel.md) (cadeia de modelos por papel), aceitos.
- **Documentos vizinhos:** que modelo atende cada papel e o fluxograma com os modelos em uso estão em [`modelos.md`](modelos.md); a análise que escolheu o mapa, em [`analise-modelos.md`](analise-modelos.md); a arquitetura geral, em [`visao-geral.md`](visao-geral.md).
- **CBBs:** os códigos são do KM do IT-CMF ([ADR-0030](../adr/0030-km-no-lugar-da-kam.md)). Nas specs finalizadas citadas aqui, os códigos são da KAM; a tradução está em `.claude/skills/tcc-rag-fabrica/references/kam-e-km.md`, seção 3.
- **Caminhos de arquivo:** relativos a `src/rag_fabrica/`. Conferidos no commit da SPEC-049; a SPEC-034 (revisão da arquitetura) pode movê-los.

## 1. Em uma página

| Pergunta | Resposta curta |
| --- | --- |
| Quantas chamadas ao LLM? | De 2 a 9 por pergunta. Uma típica, sem histórico, faz 5: orquestrador, dois especialistas, compositor e verificador |
| Quem decide o caminho? | O orquestrador escolhe os especialistas e as subperguntas num JSON. O resto é fluxo fixo no núcleo, sem laço decidido pelo modelo |
| Quem escolhe o repositório? | O usuário, pelo escopo da conversa. Nenhum agente escolhe repositório nem ferramenta fora do plano |
| O que os agentes leem? | Só o índice: a busca por classe, o mapa do repositório e a linha do tempo. Nenhum agente escreve no Chroma nem chama o GitHub |
| E se algo falhar? | Plano inválido ou todos os especialistas com evidência em falha: modo simples. Um especialista em falha: a parte dele sai. Compositor em falha: as partes prontas. Verificador em falha: a resposta sai sem verificação. Tudo fica no registro |
| Onde fica o que aconteceu? | `consultas` (modo, plano, veredito, chamadas, hash das instruções, marcas `[geral]`) e `consultas_etapas` (papel, nível, modelo, tokens, latência e situação de cada chamada) |

## 2. Os papéis

Cada papel tem um nível de esforço fixo no código (`ESFORCO_POR_PAPEL`, em `dominio/resposta/agentes/papeis.py`). O perfil versionado liga o papel a uma cadeia `provedor:modelo` (ADR-0028), e o núcleo não conhece nome de modelo (ADR-0021). Os modelos em uso estão na tabela de [`modelos.md`](modelos.md#modo-multiagente-modo_multiagenteon).

| Papel | Função | Entrada | Saída | Nível; temperatura | Chamadas | Código |
| --- | --- | --- | --- | --- | --- | --- |
| Reescrita | Torna a pergunta autônoma quando há histórico, para a busca | Histórico da conversa e a pergunta | Texto da busca | Leve; 0 | 0 ou 1 | `aplicacao/resposta/responder.py` (`Responder.__call__`), `aplicacao/resposta/prompt.py` (`INSTRUCOES_REESCRITA`) |
| Orquestrador | Escolhe de 1 a 4 especialistas, a subpergunta de cada um, se o compositor recebe o mapa, se a pergunta é de histórico e o risco (`versao`, `estrutura`) | A pergunta (ou a reescrita) e o resumo do escopo: repositórios e chunks por classe | `Plano` em JSON | Leve; 0 (fixa, `TEMPERATURA_PLANO`) | 1 | `aplicacao/resposta/multiagente/orquestrador.py` (`planejar`), `dominio/resposta/agentes/plano.py` (`Plano.de_json`) |
| Ferramentas de leitura | Buscam a evidência de cada especialista, o mapa e a linha do tempo, e numeram as fontes de 1 a N | Subpergunta, escopo, documentos do projeto, perfil (k e limiar) e ramo nomeado | Trechos numerados | Sem LLM | 0 | `aplicacao/resposta/multiagente/ferramentas.py` (`Ferramentas`, `Fontes`), `aplicacao/resposta/simples.py` (`buscar_nos_repositorios`) |
| Especialista de código | Diz onde e como algo está implementado, com o ramo quando não é o padrão | Trechos de `codigo` e `mapa` (classe A1), o mapa como contexto, a nota de risco e o ramo | Parte em tópicos, com `[n]` | Médio; a do perfil | 0 ou 1 | `aplicacao/resposta/multiagente/especialistas.py` (`analisar`), `prompts/especialistas.py` (`_REGRAS_ESPECIALISTA`) |
| Especialista de documentação | Diz o que README, docs e documentos enviados afirmam | Trechos de `doc` e `documento` (classes A2 e A4) | Parte com `[n]` | Médio; a do perfil | 0 ou 1 | Idem |
| Especialista do porquê | Explica decisões e motivos em ordem de data; em pergunta de histórico, resume por período | Trechos de `issue`, `pr`, `commit` e `linha_do_tempo` (classe A3), a linha do tempo inteira como contexto | Parte com `[n]` | Médio; a do perfil | 0 ou 1 | Idem; `fluxo.py` (`_com_historico`) |
| Especialista de autoria | Diz quem trabalhou na área, só pelo handle | Trechos de `autoria` (classe A5) e os handles dos trechos dos outros especialistas | Parte com `[n]` | Médio; a do perfil | 0 ou 1 | Idem; `fluxo.py` (`_autores_de_outros`) |
| Compositor | Junta as partes numa resposta didática, com `[n]` no que é do projeto e `[geral]` no que é do modelo; decide se um diagrama ajuda. Sem evidência, diz que não achou e ensina o geral | A pergunta, as partes prontas, as fontes numeradas, o mapa (se o plano pediu), a política do perfil | Resposta em markdown | Forte; a do perfil | 1 | `aplicacao/resposta/multiagente/compositor.py` (`compor`, `compor_sem_evidencia`), `prompts/compositor.py` (`instrucoes_compositor`) |
| Verificador | Confere cada afirmação contra o trecho citado; corrige, ressalva ou remove; pode pedir uma revalidação | A resposta e só os trechos que ela cita | `Veredito` em JSON: situação, resposta, problemas, revalidar | Médio; 0 (fixa, `TEMPERATURA_VERIFICACAO`) | 0 ou 1 | `aplicacao/resposta/multiagente/verificador.py` (`verificar`), `dominio/resposta/agentes/veredito.py` (`Veredito`) |
| Revalidação | O especialista da classe em dúvida, com uma busca dirigida, ajusta a resposta | A resposta, a dúvida, os trechos novos e os já citados | Resposta ajustada | Médio; 0 | 0 ou 1 | `verificador.py` (`_revalidar`) |
| Núcleo, depois da resposta | Renumera as citações contra o que foi recuperado, acrescenta a nota de ramo em andamento, o aviso do ramo nomeado e a sugestão de quem trabalhou perto na abstenção; mascara segredos e registra | A resposta e o registro | `Resposta` e linhas em `consultas` e `consultas_etapas` | Sem LLM | 0 | `aplicacao/resposta/simples.py` (`com_fontes`), `aplicacao/resposta/responder.py` (`_com_sugestao`, `_registrar`) |

O teto é a soma das vagas: reescrita (1), orquestrador (1), quatro especialistas (4), compositor (1), verificador (1) e revalidação (1), igual a 9 (`TETO_CHAMADAS`, em `fluxo.py`). A reserva da vaga é atômica, mesmo com os especialistas em paralelo, e cada tentativa de uma cadeia de modelos gasta uma vaga (`aplicacao/resposta/chamadas.py`, `Chamadas`).

### Por que cada papel existe

- **Orquestrador.** Uma busca única traz o top-k de todas as classes juntas, e uma classe abundante (código) toma as vagas das outras: na consulta 54, "Qual o histórico do projeto?" ficou sem a linha do tempo (ADR-0025, contexto). O plano decompõe a pergunta em subperguntas por classe. A temperatura 0 e o JSON tornam o plano uma escolha, não uma criação.
- **Especialistas.** Cada um lê só a sua classe, com as suas k vagas, e tem uma regra própria: o de código separa versões de ramos, o do porquê ordena por data, o de autoria não inventa autor. A instrução curta e focada é mais fácil de seguir do que uma instrução única com todas as regras.
- **Compositor.** Escreve o que o usuário lê, com um só tom (didático, para o bolsista que chega) e a origem de cada afirmação (ADR-0026). É o único papel de nível forte, porque é o único que escreve texto longo para pessoas.
- **Verificador.** As respostas do modo simples misturavam versões de ramos, repetiam estrutura e desenhavam setas sem apoio no diagrama (revisão da SPEC-038, no contexto do ADR-0025). O verificador confere antes da entrega, contra os trechos que a resposta cita, e trata afirmação sobre o projeto sem `[n]` como erro.
- **Revalidação.** Algumas dúvidas se resolvem com uma busca dirigida, como a versão de uma biblioteca no ramo padrão. A revalidação dá ao verificador uma única chance de buscar, sem abrir um laço.
- **Núcleo depois da resposta.** As regras fixas (RF12, RF13, RF14, RF18) ficam no código, não no modelo: o número citado só vira link se apontar para um trecho recuperado, e a autoria sai pelo handle.

## 3. Por que a divisão é por classe da taxonomia

A taxonomia de ativos (classes A1 a A5) é o constructo do TCC: cada classe guarda um tipo de conhecimento e responde a um tipo de pergunta. O modo agêntico a instancia: cada classe tem um especialista que a lê, e o plano diz qual pergunta vai a qual classe. A divisão não foi escolhida por conveniência técnica; ela segue o constructo, e por isso a avaliação por categoria do golden (classes A1, A2, A3 e A5) mede também a divisão dos agentes.

| Classe | Pergunta que responde | Tipos de fonte (`TipoFonte`) | Especialista | CBB do KM |
| --- | --- | --- | --- | --- |
| A1 executável | Onde está, como está feito | `codigo`, `mapa` | Código | B5 compartilhamento; B3 pela classificação |
| A2 documentação deliberada | Como fazer | `doc`, `documento` | Documentação | B5; B2 pela captura (upload, RF04) |
| A3 registro de decisão | Por que foi assim, o que mudou | `issue`, `pr`, `commit`, `linha_do_tempo` | Porquê | B5, com o conhecimento contextual que o KM pede para tornar acessível |
| A4 processo | Atas e planos, só pelo upload (ADR-0022) | `documento` | Documentação | B5; B2 |
| A5 proveniência | Quem trabalhou | `autoria` | Autoria | A2 relacionamentos (a conferir): aponta quem detém o conhecimento tácito |

O mapa `ESPECIALIDADES` (`dominio/resposta/agentes/papeis.py`) liga cada especialista aos tipos de fonte, e juntos eles cobrem todos. A classe A4 não tem especialista próprio: só entra por upload, com o mesmo tipo `documento` da A2, e o especialista de documentação a lê.

A classe A3 é o diferencial da tese: guarda o porquê, que é o que mais se perde com a rotatividade e o que um agente de código com checkout local não lê. Por isso o especialista do porquê é o único que recebe a linha do tempo inteira e é acrescentado ao plano sempre que a pergunta é de histórico, mesmo que o orquestrador o esqueça (`_com_historico`).

Relação com os CBBs do KM (o artefato instrumenta, apoia ou dá insumo; não implementa CBB):

| CBB do KM | Relação e o que o modo agêntico faz por ele |
| --- | --- |
| B5 Compartilhamento | Instrumenta: a resposta em linguagem natural, com citação, é o mecanismo de compartilhamento |
| B3 Organização, classificação e acesso | Instrumenta: a busca filtra pela classe e pelo projeto; os especialistas existem porque o índice é classificado |
| A2 Relacionamentos | Apoia: o especialista de autoria e a sugestão de quem trabalhou perto, na abstenção |
| B4 Análise do conhecimento (padrão provisório) | Instrumenta: o plano, as etapas, os agentes acionados e as marcas `[geral]` ficam registrados para analisar o uso |

## 4. As escolhas finas

| Escolha | Como está | Motivo | Origem |
| --- | --- | --- | --- |
| Teto de 9 chamadas | Constante `TETO_CHAMADAS`; a reserva é atômica e cada tentativa da cadeia gasta uma vaga. Ao estourar, a resposta sai com as partes prontas ou se abstém | Custo e latência previsíveis em planos gratuitos; a avaliação compara rodadas com o mesmo teto. A soma é uma vaga por papel | ADR-0025; SPEC-039, 042 |
| k vagas por especialista | Cada especialista busca o top-k do perfil só nos seus tipos (`Ferramentas.buscar`), com o mesmo limiar do modo simples | Uma classe não disputa vaga com as outras: na consulta 54, a linha do tempo ficava fora do top-k único | ADR-0025; SPEC-039; consulta 54 |
| Escalada única do verificador | O verificador roda uma vez e pede no máximo uma revalidação; sem vaga, não pede | Corrige a dúvida que uma busca resolve, sem laço decidido pelo modelo e dentro do teto | ADR-0025; SPEC-039 |
| `[n]` e `[geral]` | `[n]` aponta o material da Fábrica e vira link; `[geral]` marca o conhecimento do modelo, aparece como selo e nunca vira fonte. Afirmação sobre o projeto sem `[n]` é erro do verificador | O bolsista aprende o conceito em volta sem confundir o que é do projeto com o que é do modelo; `marcas_gerais` mede quanto veio de fora | ADR-0026; SPEC-039 |
| Duas vias de abstenção | `limiar`: nenhum trecho abaixo do limiar em nenhum especialista. `modelo`: havia trechos, mas nenhum especialista achou o que responder. Nas duas, o compositor diz que não achou e pode ensinar o geral, e o registro marca abstenção. A recusa pela política tem a origem `politica` | Distingue "o índice não tem" de "o que veio não responde"; a abstenção correta é métrica da SPEC-031 | ADR-0026; SPEC-007, 017, 039 (`consultas.origem_abstencao`) |
| Mapa como contexto fixo | O mapa do repositório vai ao especialista de código sempre que ele é acionado, e ao compositor quando o plano pede (`mapa: true`). Lido inteiro depois da checagem de evidência, é contexto: sozinho não evita a abstenção. Um trecho do mapa também pode chegar pela busca do especialista de código, como evidência comum | Perguntas de estrutura precisavam do mapa e o perdiam no top-k; o diagrama só liga o que o mapa mostra | SPEC-038 |
| Linha do tempo | Ativo da classe A3 gerado por regras na ingestão. Com `historico: true`, a linha do tempo inteira, em ordem de data, vai ao especialista do porquê como contexto | Perguntas de histórico pedem o período inteiro, que nenhuma busca por similaridade devolve | SPEC-025; consulta 54 |
| Busca em duas etapas dos ramos | Sem ramo nomeado, a primeira busca fica nos ramos principais e de integração; os ramos em andamento só entram numa segunda busca, com o mesmo vetor, quando a primeira não traz arquivo abaixo do limiar. Fonte de ramo em andamento ganha uma nota fixa | O principal é a referência; o em andamento ajuda quando o principal não tem o conteúdo, sem misturar versões | SPEC-043; ADR-0027 |
| Ramo nomeado | Um ramo citado na pergunta e presente no catálogo restringe a busca de arquivos a ele, e a citação aponta a ponta dele. O mapa, que é do ramo padrão, sai | Quem pergunta pela `dev` quer a `dev`, não o principal | SPEC-044 |
| Fallback só na sobrecarga | Cada papel tem uma cadeia `provedor:modelo`; a sobrecarga do provedor passa ao próximo, e cada tentativa vira etapa `sobrecarga`. Outros erros não trocam de modelo | Mantém o chat de pé nos planos gratuitos sem esconder um erro de verdade | ADR-0018, ADR-0028; SPEC-042 |
| Sem fallback na avaliação | Com `fallback=False`, só o primeiro modelo da cadeia responde, e a sobrecarga derruba a pergunta em vez de degradar a resposta (`propagar_sobrecarga`) | A rodada precisa do mesmo modelo em toda pergunta; uma resposta degradada mudaria o resultado sem aparecer | RF19; ADR-0028; SPEC-042 |
| Queda para o modo simples | Plano inválido, vazio ou chamada do orquestrador em falha; ou todos os especialistas com evidência em falha. O registro marca `simples-por-falha` | Uma resposta com uma busca e uma chamada é melhor que nenhuma; a queda fica visível na métrica de falhas | ADR-0025; SPEC-039 |
| Temperatura 0 no plano e na verificação | Fixas no código, fora do perfil | Planejar e conferir são escolhas, não criação; reduzem a variação entre rodadas | SPEC-039 |
| Contexto como dado | Toda instrução diz que pergunta, trechos, partes e notas são dados; os blocos vêm escapados em tags | Os repositórios são escritos por terceiros e podem trazer texto que parece instrução | Regras fixas do `AGENTS.md`; SPEC-039 |
| Paralelismo dos especialistas | `ThreadPoolExecutor`, só para os acionados com evidência; quem não tem evidência não chama o LLM | Latência de uma chamada em vez de quatro, e nenhuma vaga gasta sem material | SPEC-039 |

## 5. O caminho de uma pergunta

Do chat ao registro, no modo agêntico. Os losangos são decisões do núcleo, sem LLM; as caixas com "LLM" gastam uma vaga do teto. A versão com os modelos em uso está em [`modelos.md`](modelos.md#fluxograma-do-chat-à-resposta).

```mermaid
flowchart TB
    p(["Pergunta no chat"]) --> pg["Perguntar<br/>dono da conversa, permissão do projeto, escopo<br/>aplicacao/chat/conversas.py"]
    pg --> r["Responder<br/>lê a versão do perfil uma vez<br/>aplicacao/resposta/responder.py"]
    r --> h{"Há histórico?"}
    h -- sim --> rw["Reescrita · LLM"]
    h -- não --> o
    rw --> o["Orquestrador · LLM<br/>plano em JSON"]
    o --> pv{"Plano válido?"}
    pv -- não --> ms["Modo simples por falha<br/>uma busca e uma resposta · LLM"]
    pv -- sim --> f["Ferramentas, sem LLM<br/>busca por classe, k vagas cada"]
    f --> ev{"Algum trecho abaixo do limiar?"}
    ev -- não --> se["Compositor sem evidência · LLM<br/>não achou; ensina o geral"]
    ev -- sim --> ctx["Mapa e linha do tempo<br/>como contexto, sem LLM"]
    ctx --> es["Especialistas em paralelo · LLM<br/>código, documentação, porquê, autoria"]
    es --> pa{"Alguma parte com análise?"}
    pa -- "todos falharam" --> ms
    pa -- "nenhum achou" --> se
    pa -- sim --> co["Compositor · LLM<br/>citação e geral"]
    co --> ve["Verificador · LLM"]
    ve --> rv{"Pediu revalidação?"}
    rv -- "sim, uma vez" --> re["Revalidação · LLM<br/>busca dirigida"]
    rv -- não --> fx
    re --> fx["Regras fixas no núcleo<br/>renumera citações, autoria pelo handle,<br/>sugestão de quem trabalhou perto, segredos"]
    ms --> fx
    se --> fx
    fx --> rg[("SQLite: consultas e consultas_etapas")]
    rg --> c(["Resposta no chat, com fontes clicáveis"])
```

O que fica registrado (RF16, RNF03, RNF09; KM B4):

| Tabela | Campos | Para quê |
| --- | --- | --- |
| `consultas` | Pergunta e resposta com segredos mascarados, usuário pseudônimo, projeto, repositórios, trechos, versão do perfil, embedder, `modo` (`multiagente` ou `simples-por-falha`), `plano` (com a revalidação e os problemas do verificador), `veredito`, `chamadas`, `instrucoes_hash`, `marcas_gerais`, abstenção e origem, ramo, latência, tokens e erro | Reproduzir a resposta, analisar o uso e medir abstenção, custo e latência (SPEC-031) |
| `consultas_etapas` | Papel, nível, modelo, situação (`ok`, `falha`, `sem-evidencia`, `orcamento`, `invalida`, `sobrecarga`), tokens e latência de cada chamada | Custo e latência por papel; os agentes acionados por categoria de pergunta (SPEC-012) |

O modo desenvolvedor do admin mostra os mesmos passos ao vivo, sem mudar a resposta nem o registro (SPEC-039, SPEC-050).

## 6. O que a literatura sustenta

O TCC não compara o modo agêntico com o simples (a SPEC-037 foi abandonada no roadmap de 2026-10-30, segundo). A justificativa de desempenho vem de trabalhos que já mostraram o ganho, e o texto a transpõe para a Fábrica. **Todas as referências abaixo são candidatas e estão marcadas "a conferir"**: antes de citar, confira autores, ano, veículo e se o resultado diz o que a linha afirma, e cadastre a chave no `.bib`. Onde não há fonte conhecida, a linha diz "procurar referência". Só Lewis et al. (2020) e Li et al. (2025) já têm chave no `.bib`; Gao et al. (2024) e Es et al. (2024) já são usadas pelo TCC, mas ainda sem chave (skill, `references/escrita.md`).

| Afirmação do Cap. 4 | Peça do artefato | Referência candidata | Situação |
| --- | --- | --- | --- |
| Recuperar antes de gerar reduz a alucinação e dá fonte verificável | Todo o RAG | Lewis et al. (2020), *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks* | No `.bib` (`lewis2020retrieval`) |
| O RAG agêntico (planejamento, agentes e verificação sobre a recuperação) é uma família reconhecida de RAG | O modo como um todo | Gao et al. (2024), panorama de RAG; Singh et al. (2025), *Agentic Retrieval-Augmented Generation: A Survey on Agentic RAG* (arXiv) | Gao já usada no TCC, sem chave no `.bib`; Singh a conferir (preprint) |
| Raciocínio e agentes sobre o RAG mitigam a alucinação | Especialistas, compositor, verificador | Li et al. (2025) | No `.bib` (`li2025mitigating`) |
| Decompor a pergunta em subperguntas melhora as perguntas compostas | Orquestrador e subperguntas | Press et al. (2023), *Measuring and Narrowing the Compositionality Gap in Language Models* (self-ask); Khot et al. (2023), *Decomposed Prompting* | A conferir |
| Planejar as ferramentas de uma vez, sem laço de observação, gasta menos chamadas com qualidade parecida | Plano único, ferramentas executadas pelo núcleo | Xu et al. (2023), *ReWOO: Decoupling Reasoning from Observations for Efficient Augmented Language Models* (arXiv); Wang et al. (2023), *Plan-and-Solve Prompting* | A conferir |
| Verificar a resposta contra as fontes antes da entrega reduz a alucinação | Verificador | Dhuliawala et al. (2024), *Chain-of-Verification Reduces Hallucination in Large Language Models* | A conferir |
| Buscar de novo quando a evidência é fraca corrige a resposta | Revalidação única | Yan et al. (2024), *Corrective Retrieval Augmented Generation*; Asai et al. (2024), *Self-RAG* | A conferir |
| Contexto longo com o relevante no meio piora a resposta; contextos menores e focados ajudam | k vagas por especialista, instrução curta por classe | Liu et al. (2024), *Lost in the Middle: How Language Models Use Long Contexts* | A conferir |
| Citar a fonte de cada afirmação torna a resposta verificável, e há como medir a atribuição | `[n]`, renumeração, verificador | Gao et al. (2023), *Enabling Large Language Models to Generate Text with Citations*; Rashkin et al. (2023), *Measuring Attribution in Natural Language Generation Models* | A conferir |
| Abster-se sem evidência é melhor que responder errado | Duas vias de abstenção | Kamath, Jia e Liang (2020), *Selective Question Answering under Domain Shift*; Feng et al. (2024), *Don't Hallucinate, Abstain* | A conferir |
| Separar o conhecimento do material do conhecimento paramétrico do modelo | `[geral]` | Procurar referência (a literatura de atribuição cobre só a parte com fonte) | Procurar referência |
| Encadear modelos e passar ao próximo reduz custo sem perder qualidade | Cadeia por papel e níveis leve, médio e forte | Chen, Zaharia e Zou (2023), *FrugalGPT* (arXiv) | A conferir; o nosso fallback é por sobrecarga, não por qualidade: citar só para os níveis |
| Texto de terceiros no contexto pode virar instrução (injeção indireta) | Contexto como dado | Greshake et al. (2023), *Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection* | A conferir |
| Dividir os agentes pelo tipo de conhecimento melhora a recuperação em memória organizacional | Especialistas por classe | Procurar referência. O argumento do texto é o constructo (classes A1 a A5) e o KM B3, não um ganho medido | Procurar referência |
| Avaliar RAG com fidelidade e correção sem rótulo humano em toda resposta | Avaliação (SPEC-011) | Es et al. (2024), RAGAS | Já usada no TCC, sem chave no `.bib` |

## 7. Rastreio CBB do KM → requisito → funcionalidade → métrica

É o método do TCC (objetivo 2): todo CBB que o artefato instrumenta, apoia ou para o qual dá insumo chega a uma métrica medida na avaliação. A coluna "Origem na KAM" serve para ler as specs finalizadas e compara definições, não funcionalidades (guia de conceitos, seção 2.2). Os encaixes marcados "a conferir" estão com o orientador ([ADR-0030](../adr/0030-km-no-lugar-da-kam.md)).

| CBB (KM) | Origem na KAM | Requisitos | Funcionalidade | Métrica | Spec que mede |
| --- | --- | --- | --- | --- | --- |
| B2 Descoberta e captura | C1 (direta) | RF01, RF02, RF03, RF04 | Inventário da organização; ingestão de código, docs, issues, PRs e commits dos ramos do índice; sincronização incremental e agendada; upload de documentos | Ativos capturados por classe e por repositório, arquivos separados de versões, e ramos | [SPEC-012](../specs/backlog/012-metricas-cbb.md) |
| B3 Organização, classificação e acesso | B3 e C2 (fundidos) | RF15, RF01; RF11 na permissão por projeto (a conferir) | Classe da taxonomia em todo ativo; metadados (classe, ramo, SHA, autoria); uma collection por repositório; segregação e permissão por projeto | Acurácia da classificação numa amostra; abstenção na configuração Cruzado; recall do HNSW (opcional) | [SPEC-012](../specs/backlog/012-metricas-cbb.md), [SPEC-010](../specs/backlog/010-modo-avaliacao.md) |
| B5 Compartilhamento | Novo no KM (parte do antigo B2) | RF06, RF07, RF08, RF12, RF14 | O chat agêntico com citação, `[geral]`, abstenção, diagramas, ramo nomeado e histórico | Recall@k e MRR; abstenção correta; fidelidade e correção factual | [SPEC-031](../specs/backlog/031-metricas-recuperacao.md), [SPEC-011](../specs/backlog/011-metricas-juiz.md) |
| A2 Relacionamentos (a conferir) | B4 (parcial) e A2, papéis (dividida) | RF13 | Autoria pelo handle; "quem sabe sobre X"; especialista de autoria; sugestão de quem trabalhou perto na abstenção | Cobertura de proveniência; acerto nas perguntas de autoria do golden | [SPEC-012](../specs/backlog/012-metricas-cbb.md) |
| B4 Análise do conhecimento (a conferir) | Novo no KM; o C4 não tem equivalente direto | RF16, RF17 | Registro de toda consulta e de cada etapa; painel de uso; votos; consultas sem resposta | Classes recuperadas e agentes acionados por categoria do golden; taxa de votos positivos | [SPEC-012](../specs/backlog/012-metricas-cbb.md) |
| A4 Ferramentas e tecnologias | B2, Métodos habilitadores (direta) | RF09, RF10, RF11, RF18; RNF02, RNF07 | Login e papéis; perfis versionados; política de resposta; mapa de modelos por papel; embedder local; filtro de segredos; Docker Compose com travas de recursos | Custo por pergunta, latência e reprodutibilidade da rodada; capacidade medida da ingestão | [SPEC-031](../specs/backlog/031-metricas-recuperacao.md); [`capacidade.md`](capacidade.md) (SPEC-049) |

Os CBBs para os quais o artefato dá só insumo, ou que não viram código, entram no texto como diagnóstico ou delimitação. O KAM C3 (armazenamento) e o C4 (análise de uso) não têm equivalente direto no KM; o log de consultas e o painel de uso são insumo do KM B6 e do B1, não instrumento do KM B4:

| CBB (KM) | Origem na KAM | Escopo | Onde aparece |
| --- | --- | --- | --- |
| A3 Desenvolvimento de habilidades | A2 (dividida) | Diagnóstico | Recomendação: o papel de curador da ingestão |
| B1 Estratégia, revisão e metas | A1 (direta) | Diagnóstico | Recomendação, com o inventário como estado atual (objetivos 1 e 6) |
| B6 Governança (a conferir) | A3 (parcial) | Insumo e diagnóstico | Recomendação apoiada nas regras fixas e nos números da avaliação |
| A1 Cultura | B1 (direta) | Fora | Delimitação: um artefato técnico não muda cultura |

## 8. Delimitações a declarar no texto

Cada item vem de uma pendência que manda declará-lo no texto. Os detalhes e a decisão, quando houver, estão em [`pendencias.md`](../memoria/pendencias.md). Os itens de lá são listas sem título próprio, então cada link abre a seção que traz a pendência; procure o título em negrito.

| Delimitação | O que o texto declara | Pendência |
| --- | --- | --- |
| Gerador final diferente entre as configurações | A Base e o modo simples geram com outro modelo que o compositor do agêntico; a comparação mistura arquitetura e modelo, se o mapa da rodada não igualar | [Gerador final igual entre as configurações](../memoria/pendencias.md#bloqueiam-a-avaliação) |
| Classes presentes em cada configuração | A classe A5 e o mapa disputam vaga e entram no contexto; o relatório diz quais classes cada configuração tem | [Classes presentes em cada configuração](../memoria/pendencias.md#bloqueiam-a-avaliação) |
| Conhecimento geral fora da fidelidade | As frases com `[geral]` não têm fonte por desenho; a SPEC-011 decide se saem antes do juiz | [Conhecimento geral na avaliação](../memoria/pendencias.md#escopo) |
| Nota fixa de ramo em andamento | A nota do núcleo não tem fonte e pode pesar na fidelidade | [Nota fixa de ramo em andamento e a fidelidade](../memoria/pendencias.md#escopo) |
| Linha do tempo conta todos os ramos | O texto conta os commits de todos os ramos, e o link abre o ramo padrão | [Contagem de commits e link da linha do tempo](../memoria/pendencias.md#bloqueiam-a-avaliação) |
| Limite de 5 ramos em andamento | Parâmetro fixo, justificado pela precisão, com a tabela de poupança | [Limite de 5 ramos e relatório da rodada](../memoria/pendencias.md#escopo) |
| Política de resposta | Barreira que reduz, não garante; sem taxa de recusa medida, se o mini-conjunto não sair. A rodada usa política vazia ou declarada | [Obediência à política sem número](../memoria/pendencias.md#bloqueiam-a-avaliação); [Política não vazia na rodada](../memoria/pendencias.md#bloqueiam-a-avaliação) |
| Classe A4 só pelo upload | Sem coleta de atas e planos em outras ferramentas | [Com o Fábio, classe A4 pelo upload](../memoria/pendencias.md#escopo) |
| Lacunas sem o texto da pergunta | O painel mostra onde faltou resposta, não sobre o quê (objetivo 6) | [Com o Fábio, lacunas sem o texto da pergunta](../memoria/pendencias.md#escopo) |
| Usabilidade sem medida própria | Só a taxa de votos positivos, indireta | [Medida de usabilidade da interface](../memoria/pendencias.md#cronograma) |
| RAM mínima | O app e o worker carregam o embedder cada um; a máquina mínima vem de [`capacidade.md`](capacidade.md) | [RAM do embedder local](../memoria/pendencias.md#ambiente-e-verificação-adiada) |
| Ingestão pela CLI fora da fila | `rag-worker ingerir` direto não conta no limite de execuções nem tem o teto de memória | SPEC-049, "Desvios e notas" |
| Enquadramento do modo agêntico | Como o modo entra nos objetivos específicos fica com o orientador | [Modo multiagente com o orientador](../memoria/pendencias.md#escopo) |
| Referencial KM | Revisão do IT-CMF, portal do IVI e white paper como fonte, e os três encaixes a conferir | [Com o Fábio, KM no lugar da KAM](../memoria/pendencias.md#escopo) |

## 9. Trabalhos futuros

Specs abandonadas (roadmap de 2026-10-30, segundo, ou antes), com o motivo no arquivo de cada uma:

| Spec | Tema |
| --- | --- |
| [020](../specs/abandonadas/020-busca-hibrida.md) | Busca híbrida, BM25 com vetorial |
| [021](../specs/abandonadas/021-mcp.md) | Exposição via MCP |
| [023](../specs/abandonadas/023-chunking-configuravel.md) | Chunking configurável pelo admin |
| [027](../specs/abandonadas/027-provedor-embeddings.md) | Embedder trocável pelo admin |
| [033](../specs/abandonadas/033-nao-regressao-embedder.md) | Não regressão do embedder local |
| [036](../specs/abandonadas/036-roteamento-consultas.md) | Roteamento de consultas por tipo de fonte, superado pelo modo agêntico |
| [037](../specs/abandonadas/037-ablacao-multiagente.md) | Comparação entre o modo simples e o agêntico, e ablação por etapa |
| [040](../specs/abandonadas/040-persona-usuario.md) | Persona do usuário: didática para o aluno, técnica para o professor |

Bônus sem data: a API FastAPI com a CLI dos alunos ([SPEC-035](../specs/backlog/035-api-fastapi.md)) e o agente de referência externa com busca na web ([SPEC-041](../specs/backlog/041-busca-web.md)).

Outras sugestões registradas:

- chave de modelo por usuário (BYOK) e chaves de provedor cifradas no banco (ADR-0029, Proposto);
- avaliação com bolsistas, se não sair no prazo;
- ingestão por webhook a cada commit, no lugar da agenda;
- embedder servido num processo só (pendência "RAM do embedder local");
- batimento por worker, para mais de um worker com `RAG_INGESTOES_SIMULTANEAS` maior que 1, e as sugestões R4, R6 e R7 de [`capacidade.md`](capacidade.md) (SPEC-049);
- as sugestões em "Desvios e notas" das specs finalizadas, que o `/roadmap` reúne.
