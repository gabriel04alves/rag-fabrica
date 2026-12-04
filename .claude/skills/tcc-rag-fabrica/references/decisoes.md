# Decisões

Consolidado em 30/10/2026 e revisto em 22/11/2026 (roadmap, segundo). Este arquivo resume as decisões que mais pesam na tese, para que o agente não as reabra. As fontes vivas são:

- `docs/adr/README.md`, o índice dos ADRs;
- `docs/memoria/pendencias.md`, as decisões abertas;
- `docs/specs/README.md`, com o roadmap, os marcos e a ordem de corte;
- `docs/memoria/estado.md`, a fase atual.

Se divergirem daqui, valem elas; aponte a divergência. Quando uma pendência fechar, registre-a no repositório e depois espelhe aqui, com a data.

## Sumário

1. Fechadas: não reabrir
2. Propostas: valem como padrão até o aceite
3. Pendentes com o Gabriel
4. Pendentes com o orientador
5. Fora do escopo e trabalhos futuros
6. Cronograma e ordem de corte

## 1. Fechadas: não reabrir

| Decisão | Motivo e registro |
|---|---|
| O RAG agêntico é o núcleo e a entrega; o modo simples é só o caminho de queda | O spin-off da SPEC-039 foi considerado um sucesso, e o rumo mudou em 25/10. O roadmap de 30/10 (segundo) o fixou como núcleo. Era a decisão "RAG, não agente", reaberta pelo humano |
| Nenhuma comparação entre o modo simples e o agêntico | SPEC-037 abandonada em 30/10: a justificativa de desempenho vem da literatura (SPEC-047) |
| Nenhuma comparação com agentes de código autônomos, no texto ou no código | Descartada em definitivo |
| O sistema pode vir a ser componente do harness de um agente de código (API, MCP), mas não é um agente de código autônomo | Os agentes internos só leem o índice, num pipeline planejado com teto de 9 chamadas |
| O referencial é a capacidade KM do IT-CMF, no lugar da KAM | Decisão do autor em outubro de 2026. O KM é a versão vigente, e a ênfase no conhecimento em uso vai na direção do artefato. O ADR-0030 (Proposto) registra a tabela de correspondência. Em 31/10, o repositório passou ao KM sem esperar o aceite (SPEC-049). A revisão e a fonte seguem com o orientador |
| Relação com os CBBs do KM: o artefato instrumenta A4, B2, B3, B4 (provisório) e B5, apoia A2 e dá insumo para B6 e B1 (provisório); A3 e B1 são diagnóstico; A1 fica fora | Guia de conceitos de 31/10 (`docs/memoria/conceitos.md`, seção 2.3), que corrigiu o remapeamento de 28/10 ("seis implementados"). O KM B4 e o insumo seguem provisórios (`km-itcmf.md`, seção 4) |
| A classe Decisão (A3) é o diferencial da taxonomia | Registra o porquê das decisões, que agentes de código não acessam |
| Classes com nomes descritivos no código; nos documentos técnicos, "classe A3 (Decisão)"; no texto do TCC, só o nome da classe | ADR-0015; guia de conceitos, seção 3.1 |
| Uma collection do Chroma por repositório | ADR-0003: o filtro por metadado numa collection única, com HNSW grande, estourava a RAM |
| O controle negativo Cruzado é obrigatório | Sem ele, a vantagem do RAG fica confundida com a assimetria de corpus |
| Interface em Streamlit puro, sem Django | ADR-0001. Escolhido em outubro depois de comparar Gradio, Streamlit + Django, Django com templates, DRF + Vue e DRF + Astro |
| Sem nuvem própria; entrega por Docker Compose | ADR-0012. tept e AWS removidos: escopo antes de infraestrutura |
| Python 3.13 com uv, SQLite WAL, camada bruta em disco, token do GitHub somente leitura | ADRs 0007, 0008, 0009 e 0011 |
| Login Google com papéis checados no núcleo; projetos abertos ou restritos | ADR-0002 e ADR-0016. Repositórios privados podem ser ingeridos |
| Ramos: os principais e de integração sempre; dos demais, os 5 mais recentes, com expurgo; commits de todos os ramos | ADR-0027, que alterou em parte o ADR-0017. O ramo fora do índice gera o aviso `fora_do_indice`, aceito como delimitação |
| Embedder local: EmbeddingGemma 2 em CPU, 768 dimensões; Harrier-0.6b como alternativa | ADR-0023, que substituiu o 0020. A cota diária saiu da ingestão. A não regressão contra o Gemini (SPEC-033) foi abandonada: a escolha fica justificada pela literatura |
| Nenhum acoplamento a modelo ou provedor; cadeia de modelos por papel no perfil versionado; fallback só na sobrecarga e nunca na avaliação | ADR-0021, ADR-0018 e ADR-0028 |
| Upload de documentos: o admin escolhe a classe A2 ou A4 | SPEC-016, decisão do humano contra a recomendação. O ADR-0022 ainda é Proposto |
| Rodada de avaliação: quatro configurações, uma rodada única, sem repetições; o congelamento é conferido, não imposto | Roadmap de 22/11 (segundo), decisão do Gabriel, SPEC-057 e 058. Era uma rodada completa mais duas repetições (30/10) |
| O golden é escrito pelo Gabriel fora do repositório, com referências no nível do ativo: 50 perguntas em dois projetos, Painel e Fabroku (`avaliacao/golden.jsonl`, desde a SPEC-057) | Roadmap de 22/11 (segundo). Qualquer versão do mesmo caminho conta como acerto (revisão da SPEC-024); o campo `esperado` prevalece sobre a categoria |
| Sem A3: saem o especialista do porquê, a classe A3, a revalidação e a linha do tempo (a decisão do roadmap de mantê-la mudou no `/plano` da SPEC-057, como diz o guia, seção 6.1). Limiar do perfil atual, sem calibração separada, declarado como limitação. `[geral]`, mermaid e nota de ramo saem antes do juiz da fidelidade; o juiz fica fora do mapa de papéis, com temperatura 0 e prompt congelado | Roadmap de 22/11 (segundo) e `/plano` da SPEC-057, decisões do Gabriel |
| Juiz do RAGAS: `groq:openai/gpt-oss-120b`, com o `gemini:gemini-3.1-flash-lite` de plano B; a versão do perfil da rodada não pode usar o juiz em nenhum papel. A Base gera com o primário do compositor | `/plano` e `/implementar` da SPEC-057 (22/11), decisões do Gabriel; o Llama 3.3 70B, escolhido antes, saiu da Groq (ADR-0035, Proposto) |
| Comparação de embeddings e de chunkings fora do escopo | Respondem outra pergunta de pesquisa e dobrariam a indexação |
| Os objetivos específicos são revisados antes do Cap. 4 | Resultado sem objetivo correspondente é penalizado na rubrica (item VI) |
| Harness engineering só como seção de apoio, de 2 a 3 páginas | Decidido em 07/09; falta o orientador confirmar que é delimitação, não comparação |

## 2. Propostas: valem como padrão até o aceite

Só o humano marca um ADR como Aceito. Enquanto for Proposto, siga a decisão e não a reescreva.

| ADR | Decisão |
|---|---|
| 0013 | Desenvolvimento só com Claude Code, guiado por specs (substitui o 0006, que citava o Codex) |
| 0014 | Entregas por commands, GitFlow, status da spec por pasta e revisão acadêmica; commits em inglês |
| 0019 | Embedder trocável por perfil de indexação. A escolha por `RAG_EMBEDDER` existe (SPEC-032), e a troca pelo admin (SPEC-027) foi abandonada |
| 0022 | Classe A4 só pelo upload do admin |
| 0025 | Modo multiagente com implementação própria, teto de 9 chamadas, adaptador compatível com a OpenAI (Groq, Ollama) |
| 0026 | Resposta aberta com atribuição de origem: `[n]` e `[geral]`; a abstenção segue marcada no registro |
| 0029 | Conexões com provedores de geração no SQLite, com a chave cifrada; muda o RNF05 |
| 0030 | KM do IT-CMF no lugar da KAM, com a tabela de correspondência; os documentos vivos e o código passaram ao KM em 31/10, por decisão do Gabriel |

## 3. Pendentes com o Gabriel

Resumo das que mexem na avaliação ou no texto. A lista completa, com o histórico, está em `docs/memoria/pendencias.md`.

- [ ] **Juiz do RAGAS:** escolher o modelo, fora do mapa de papéis da rodada (temperatura 0 e prompt congelado já decididos), no `/plano` da SPEC-057.
- [ ] **Mapa de modelos da rodada:** a análise da SPEC-042 recomenda o mapa G, com o compositor na Groq. A SPEC-057 fixa a versão do perfil e grava o mapa.
- [ ] **Gerador final da Base:** a Base usa o modelo do perfil, e o agêntico compõe com outro modelo. A Base passa a usar o papel `resposta`, ou o texto declara a diferença como delimitação? Decidir no `/plano` da SPEC-057.
- [ ] **RF19 sem repetição:** a rodada é única; mudar o texto do aceite ou manter a limitação.
- [ ] **RF08:** confirmar a leitura "tipos de pergunta da taxonomia".
- [ ] **RF05:** confirmar que os livros saem do escopo.
- [ ] **RAM do embedder local:** app e worker carregam o modelo cada um. A SPEC-049 traz a medida para decidir antes da demonstração.
- [ ] **Diretivas do ADR-0029:** antes ou depois da rodada.
- [ ] **Escrita da tese:** seguir no Overleaf ou migrar para VSCode com Git.
- [ ] **Aceitar os ADRs propostos** da seção 2.

Enquanto uma pendência estiver aberta, siga a recomendação registrada, marque `PENDENTE:` e cite a pendência no resumo da entrega.

## 4. Pendentes com o orientador

- [ ] **KM no lugar da KAM:** confirmar a revisão do IT-CMF, a aceitação do portal do IVI e do white paper (Thornley e Carcary, 2018) como fonte, e os três encaixes a conferir (ADR-0030).
- [ ] **Enquadramento do RAG agêntico:** como entra nos objetivos específicos e que termo o texto usa. O ADR-0025 e o ADR-0026 passam a Aceitos?
- [ ] **Objetivos específicos revisados:** com o KM, a taxonomia e a avaliação atual.
- [ ] **Avaliação com bolsistas:** entra? É dispensada de CEP? Define o objetivo 5, o RNF10 e o termo de consentimento (versão 2, provisório). Proposta: avaliação técnica agora e a com bolsistas como trabalho futuro.
- [ ] **Classe A3 fraca:** o resultado central sai separado por tipo de fonte (discussões e commits)?
- [ ] **Classe A4 pelo upload:** o Cap. 3 reescreve a delimitação? O golden tem perguntas de A4?
- [ ] **Lacunas sem o texto da pergunta (objetivo 6):** análise só por projeto e classe, ou uma leitura anonimizada fora do app?
- [ ] **Calendário:** defesa antes da parada de dezembro, nas férias ou no 2027.1; marco Avaliação por volta de 05/12 (era 08/11; roadmap de 22/11, segundo).
- [ ] **Estrutura:** Cap. 4 separado ou fundido ao Cap. 3.
- [ ] **Fontes:** aceitação de preprints e literatura cinzenta (harness engineering e o KM).
- [ ] **Harness:** confirmar que a seção é de delimitação, não comparativa.
- [ ] **Uso de IA no desenvolvimento:** onde e como declarar (seção do Cap. 3, nota ou apêndice) e se o repositório entra como trilha de auditoria.
- [ ] **Precedente:** o laboratório de Moura et al. (2021) é a própria Fábrica?

Quando uma tarefa depender de uma destas, avise o Gabriel em vez de presumir a resposta.

## 5. Fora do escopo e trabalhos futuros

Cada item fica escrito como delimitação justificada, não como omissão.

| Item | Por quê |
|---|---|
| Base técnica externa, livros (RF05) | Não é memória organizacional, competiria com a classe A3 na recuperação e levanta questão de direito autoral |
| Ingestão por webhook a cada commit | Exige endpoint público; a sincronização agendada (SPEC-015) cobre o pedido |
| Comparação de embeddings ou de chunkings | Responde outra pergunta de pesquisa e dobraria a indexação |
| Coleta automática da classe A4 em outras ferramentas | Fora do repositório e cara de capturar; só o upload deliberado entra |
| CBB A1 do KM, Cultura | Fora do alcance de um artefato técnico |
| Ajuste fino de modelos | Fora do método e do prazo |
| Infraestrutura de nuvem própria (tept, AWS) | Removida. O Fabroku, plataforma de deploy da própria Fábrica, não é nuvem própria: é o endereço público do artefato (SPEC-054, ADR-0033 Proposto), com o Compose na máquina local |
| Comparação com agentes autônomos e entre os modos do sistema | Descartadas; a justificativa de desempenho vem da literatura |
| OCR de PDF escaneado | Custo sem ganho para a avaliação |
| Ramos em andamento além dos 5 mais recentes | Parâmetro fixo do ADR-0027, declarado no Cap. 4 pela precisão, não pelo custo |

**Trabalhos futuros**, abandonados no roadmap de 30/10 (segundo) ou antes; a SPEC-047 os reúne para o texto:

- busca híbrida (SPEC-020);
- exposição via MCP (021);
- chunking configurável (023);
- embedder trocável pelo admin (027);
- não regressão do embedder (033);
- roteamento por tipo de fonte (036);
- comparação entre os modos e ablação por etapa do modo agêntico (037);
- persona do usuário (040);
- chave de modelo por usuário (BYOK);
- avaliação com bolsistas, se sair.

**Bônus** (só com sobra depois do núcleo, nesta ordem): a API FastAPI com a CLI dos alunos (SPEC-035) e a busca na web, desligada na avaliação (SPEC-041).

## 6. Cronograma e ordem de corte

Roadmap de 22/11/2026 (segundo). A fonte viva é `docs/specs/README.md`.

| Marco | Data | Fecha com |
|---|---|---|
| Avaliação | Por volta de 05/12/2026, a confirmar com o orientador | Dois resultados. Naturalístico: o estudo com os membros da Fábrica na versão de teste em 12 projetos, pelo questionário e pelos registros de uso. Técnico: o golden nas quatro configurações (SPEC-057, que implementa contra saídas falsas, e 058, que roda e coleta), com o resultado central do agêntico contra o sem A3 nas perguntas de A3 |
| Texto | Depois da avaliação; data com o orientador (era meados de novembro) | Skill alinhada (SPEC-045), explicabilidade do RAG agêntico (047) e os Caps. 4 e 5 com os números |
| Complementos | Depois da avaliação, salvo antecipação | SPEC-034, 054 e 056, antecipadas |
| Bônus | Sem data | SPEC-035 e 041 |

As SPEC-004, 010, 031 e 011 foram absorvidas pelas 057 e 058; a SPEC-048 foi abandonada, porque o Gabriel não congela as implementações (a rodada registra o SHA do commit avaliado, sem tag).

**Ordem recomendada (22/11):**

1. SPEC-057, já, contra saídas falsas, com a 052 em sessões com pouca máquina;
2. SPEC-058, a partir do fechamento do formulário (cerca de 01/12): primeiro a cópia do Chroma e do `catalogo.db` do Fabroku, antes de qualquer reingestão;
3. SPEC-012, se sobrar prazo.

**Se atrasar, corte nesta ordem:**

1. a SPEC-012 (decisão do Gabriel);
2. o Bônus (SPEC-035 e 041).

Não se cortam a SPEC-047 (Parte B da 049, já concluída) nem as SPEC-057 e 058: o RAGAS carrega o resultado central.

**Riscos principais:**

- o 401 na ingestão do `Fabroku_BackEnd` bloqueia a SPEC-058, se continuar;
- a rodada leva de 2 a 3 dias nas cotas gratuitas;
- nenhum deploy no Fabroku durante a semana de teste;
- o juiz e o gerador da Base se decidem no `/plano` da SPEC-057;
- o resultado central fica com 14 perguntas de A3;
- os passos manuais adiados (SPEC-008, 015, 017, 029 e 043) somam cerca de 1 h, e o da 008 bloqueia a SPEC-012.
