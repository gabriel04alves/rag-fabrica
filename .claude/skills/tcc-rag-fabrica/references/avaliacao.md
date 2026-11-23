# Avaliação

Consolidado em 30/10/2026 e revisto em 22/11/2026, a partir do roadmap de 22/11 (segundo) e das SPEC-057 (implementa a avaliação contra saídas falsas), 058 (rodada e resultados) e 012, no backlog. As SPEC-004, 010, 031 e 011 foram absorvidas pelas 057 e 058. Os detalhes de implementação estão nas specs; aqui fica o porquê.

Avaliação completa, aqui, não é comparar muitas técnicas. É a tabela CBB do KM → métrica preenchida com números medidos, mais o resultado central e os controles de validade.

## Sumário

1. O que a avaliação precisa mostrar
2. Configurações e repetições
3. Métricas
4. Golden dataset
5. Juiz, congelamento e reprodutibilidade
6. O que sai da resposta antes do juiz
7. Avaliação com bolsistas
8. O que fica de fora

## 1. O que a avaliação precisa mostrar

1. O que um LLM genérico não sabe sobre a Fábrica, e o que o RAG agêntico acrescenta: correção factual contra a configuração Base, que é piso de referência, não concorrente a superar (KM B5).
2. Sem a classe Decisão (A3) e o seu caminho, as perguntas de "por quê" pioram. Esse é o resultado central da tese; o texto declara que a ablação mistura conteúdo e caminho.
3. O sistema não vaza contexto entre projetos e se abstém quando não há evidência: configuração Cruzado (controle negativo, não prova de segurança) e perguntas sobre projeto inexistente (KM B3 e B5).
4. Cada CBB que o artefato instrumenta ou apoia (KM A2, A4, B2, B3, B4, B5) tem um número medido, e o insumo de KM B6 e B1 (lacunas) aparece descrito.

O RAG agêntico é o artefato avaliado. O modo simples não entra em nenhuma configuração: fica no código como queda. Não existe comparação entre os modos (SPEC-037 abandonada). A justificativa de desempenho do modo agêntico vem da literatura (SPEC-047).

## 2. Configurações e repetições

| Configuração | Índice consultado | O que demonstra |
|---|---|---|
| Base | Nenhum: LLM puro | Piso de referência: o que um LLM genérico não sabe sobre a Fábrica |
| RAG agêntico | Collections do projeto certo, todas as classes | O artefato avaliado (ferramenta de KM, KM A4, que instrumenta KM B2 a B5) |
| Agêntico sem A3 | Projeto certo, sem a classe Decisão e o seu caminho (conteúdo, especialista do porquê, linha do tempo, revalidação) | O resultado central: ablação da classe Decisão, com conteúdo e caminho confundidos |
| Cruzado | Collections de outro projeto, com os documentos dele | Controle negativo: segregação (KM B3), abstenção e assimetria de corpus |

- **O controle Cruzado não é opcional:** sem ele, qualquer vantagem do RAG fica confundida com a assimetria entre os corpora. Na configuração Cruzado, a resposta certa é a abstenção.
- **Todas passam pelo mesmo `responder`,** com histórico vazio, a versão do perfil fixada e sem fallback entre modelos (RF19, ADR-0028).
- **"Sem A3" no modo agêntico (decidido em 22/11, revisto no `/plano` da SPEC-057):** saem o especialista do porquê, a classe A3, a revalidação e a linha do tempo, que é classe A3 e só o porquê lia. O orquestrador recebe instruções com três agentes e sem a marca de histórico, e a queda para o modo simples busca sem os tipos A3; o hash das instruções muda e fica registrado.
- **Cruzado (decidido em 22/11):** as perguntas do Painel vão ao escopo do Fabroku, e as do Fabroku ao do Painel.
- **Repetições (decidido em 22/11):** nenhuma. As quatro configurações rodam uma vez; a falta da dispersão que o aceite do RF19 pede é limitação declarada.
- **Classes presentes:** o relatório declara as classes de cada configuração. O mapa do repositório (classe A1) vai como contexto fixo, fora do top-k e fora do Recall@k, mas o juiz o vê. A classe A5 (autoria) fica em todas as configurações com índice.
- **Gerador final:** a Base usa o modelo do perfil, e o agêntico compõe com o modelo do papel. Usar o mesmo modelo ou declarar a diferença é pendência.
- **Custo:** a rodada é retomável, porque uma pergunta que falha por cota ou sobrecarga é refeita com os mesmos modelos. `--estimar` mostra as chamadas previstas por modelo. A CLI carrega o embedder, então a rodada roda com o app parado.

## 3. Métricas

| Grupo | Métrica | Juiz? | Spec | CBB do KM (na KAM), pela SPEC-012 atual |
|---|---|---|---|---|
| Recuperação | Recall@k e MRR no nível do ativo, sobre a união dos trechos dos especialistas, com o tamanho efetivo desse conjunto ao lado | Não | 031 | B5 (B2) |
| Abstenção | Taxa de abstenção correta, separada por origem: `limiar` e `modelo` contam; `politica` não conta como acerto nem como erro | Não, regra | 031 | B5, B3 (B2, B3) |
| Custo | Latência média e p95, chamadas e tokens por configuração e por papel; falhas do modo agêntico (queda para o simples, resposta sem verificação, revalidações, parte com `[geral]`) | Não | 031 | A4 (Suporte) |
| Geração | Fidelidade nas configurações com contexto | Sim | 011 | B5 (B2) |
| Correção | Correção factual nas quatro configurações, no total e por categoria do golden | Sim | 011 | B5 (B2) |
| Captura | Ativos capturados por classe e por repositório, separando arquivos de versões, mais os ramos | Não | 012 | B2 (C1) |
| Classificação | Acurácia numa amostra estratificada por classe, conferida à mão | Não | 012 | B3 (C2) |
| Proveniência | Cobertura de proveniência e acerto nas perguntas de autoria | Não | 012 | A2 (B4) |
| Uso | Classes recuperadas e agentes acionados por categoria de pergunta; taxa de votos positivos | Não | 012 | B4 (C4) |
| Índice | Recall do HNSW contra o top-k exato por busca exaustiva, meta acima de 0,95 | Não | 012, opcional | B3 (B3) |

Desde 31/10/2026, as SPEC-012 e 031 nomeiam os CBBs pelo KM (`km-itcmf.md`, seção 5). A métrica do KM A4 já sai da SPEC-057 (antes 031); não precisa de spec nova.

**Realinhamento pendente (guia, seção 6.3, padrão provisório):** a coluna de CBB acima segue a SPEC-012 e a migração de 31/10, que usaram encaixes corrigidos depois. Pelo guia: KM B4 é fidelidade e correção factual nas perguntas de "por quê" com evidência de mais de uma classe; o uso (classes recuperadas, agentes acionados, votos, lacunas) é insumo para KM B6 e B1; a citação válida por resposta, a abstenção correta e os votos vão para KM B5; a capacidade da ingestão entra no KM A4. Hoje há três definições de KM B4 (ADR-0030, SPEC-012 e IVI); vale a do guia. A SPEC-052 aponta, e a SPEC-012 realinha.

**Ameaças à validade que o texto declara (guia, seção 6.2):** a ablação sem a classe Decisão mistura conteúdo e caminho; o golden foi preparado pelo autor com apoio de IA (validar uma amostra é **[ABERTO]**); o limiar é o do perfil atual, sem calibração separada (decisão do Gabriel em 22/11; o guia ainda marca **[ABERTO]**); as frases `[geral]` saem antes do juiz da fidelidade (22/11); a rodada é única, sem a dispersão do RF19 (22/11); a amostra é pequena (50 perguntas, 2 projetos), então os resultados são descritivos; a unidade do recall é o ativo, não o chunk, e o tamanho do conjunto recuperado varia.

**Cuidados de interpretação:**

- A relevância da resposta favorece o modelo genérico, que responde no tema mesmo quando inventa. Por isso ela saiu da SPEC-011, e a comparação com a Base usa a correção factual.
- Context precision e context recall também saíram: o Recall@k e o MRR já medem a recuperação.
- Recall do índice e recall da recuperação são coisas diferentes. O primeiro diz se o HNSW achou os vizinhos certos; o segundo, se os vizinhos certos respondem a pergunta. Reporte os dois separados.
- No modo agêntico, cada especialista tem as próprias k vagas. O conjunto recuperado é maior que o top-k de uma busca, por isso o tamanho efetivo vai ao lado do Recall@k.

## 4. Golden dataset

- **Quem escreve:** o Gabriel, fora do repositório, no formato da antiga SPEC-004. A SPEC-057 lê, valida contra o catálogo e importa; a SPEC-058 valida contra o índice real. Nenhuma escreve perguntas.
- **50 perguntas:**
  - 12 de A1 (onde está);
  - 12 de A2 (como fazer);
  - 16 de A3 (por que foi assim, incluindo 2 ou 3 de histórico com a linha do tempo como referência);
  - 5 de A5 (quem trabalhou);
  - 5 de abstenção (projeto ou assunto inexistente).

  A divisão pode mudar com o teste da classe A3 (`contexto-academico.md`, seção 8).
- **Perguntas de ramo:** 1 ou 2 que nomeiam o `dev`, 1 com conteúdo só num ramo em andamento e 1 que nomeia um ramo fora do índice. Assim o rótulo e o aviso dos ramos ganham número.
- **Dois projetos, Painel e Fabroku** (22/11; eram três), não repositórios. O golden guarda os repositórios do escopo de cada pergunta, para que uma edição do projeto não mude o escopo sem rastro.
- **Referências no nível do ativo:** caminho e intervalo de linhas, número da issue ou do PR, SHA do commit, período da linha do tempo, nome e página (PDF) ou seção (DOCX, Markdown) do documento. Nunca o id do chunk: qualquer mudança de chunking quebraria o gabarito. Qualquer versão do mesmo caminho, de qualquer ramo, conta como acerto.
- **Formato:** JSONL em `avaliacao/golden.jsonl` (SPEC-057), com o formato em `avaliacao/README.md` e `rag-avaliacao validar` contra o catálogo do índice. O formato da antiga SPEC-004 vale, com `diretorio` opcional na autoria, SHA curto por prefixo, e o campo `esperado` (`fora_do_indice`, `em_andamento`) prevalecendo sobre a categoria na pontuação.
- **Regras do recall (22/11):** a linha do tempo conta pela presença no contexto fixo; a autoria conta com algum ativo A5 do repositório ou do diretório.
- **Limiar (decidido em 22/11):** o do perfil atual, sem calibração separada, declarado como limitação.

## 5. Juiz, congelamento e reprodutibilidade

- **Juiz diferente de todos os modelos dos papéis da rodada,** não só do gerador: o `groq:openai/gpt-oss-120b` (ADR-0035, revisto em 22/11, quando o Llama 3.3 70B saiu da Groq), e o julgamento recusa o juiz que está no mapa da versão do perfil da rodada. Fica congelado em modelo, prompts do RAGAS 0.4.3 (em inglês) e temperatura 0, registrados no cache e no relatório. Custa 2 chamadas por fidelidade e 4 por correção factual; `rag-avaliacao julgar --estimar` mostra o total antes.
- **RAGAS com versão fixada no lock** (ADR-0004): as métricas mudam entre versões. Trocar depois da primeira rodada exige ADR.
- **Congelamento conferido, não imposto:** a rodada não começa com job pendente. Ela grava no início e confere no fim os SHAs, o escopo de documentos (id, versão e hash) e a versão do perfil. Uma divergência marca a rodada como inválida.
- **O registro da rodada lista:**
  - os SHAs e os ramos indexados, com a classe;
  - a data de coleta das issues e dos PRs;
  - os repositórios do escopo de cada pergunta;
  - a versão do perfil e o mapa papel → modelo;
  - o texto da política, se não for vazia;
  - o hash das instruções;
  - as versões das bibliotecas.
- **Origem da consulta:** chat ou avaliação. As da avaliação ficam fora do painel de uso, para não distorcer o KM B4.
- **Guarde tudo:**
  - respostas brutas;
  - trechos por agente, plano e etapas;
  - mapa e linha do tempo como contexto fixo, separados dos trechos.

  Assim dá para recalcular as métricas sem chamar o LLM de novo. O cache dos julgamentos por pergunta, resposta, contexto e versão do juiz evita pagar duas vezes.
- **HNSW congelado:** os mesmos parâmetros em todas as configurações, registrados.
- **Commit avaliado:** a rodada registra o SHA do commit do código (RNF03). A tag depois da SPEC-048 saiu: a 048 foi abandonada em 22/11.

## 6. O que sai da resposta antes do juiz

O juiz da fidelidade veria como afirmação sem fonte três coisas que existem por desenho. Decidido em 22/11: as três saem antes do juiz da fidelidade (SPEC-057); o relatório declara a regra e quanto de cada resposta saiu. O juiz fica fora do mapa de papéis, com temperatura 0 e prompt congelado.

| Elemento | Origem | Proposta |
|---|---|---|
| Frases com `[geral]` | ADR-0026: conhecimento do modelo, sem fonte por desenho | Sair antes do juiz; `consultas.marcas_gerais` mostra o volume |
| Bloco mermaid | RF07: o modelo decide quando desenhar | Sair antes do juiz ou contar como afirmação; conferir nas perguntas de estrutura |
| Nota fixa de ramo em andamento | SPEC-043 | Sair antes do juiz |

A taxa de abstenção continua medida pela marca `abstencao`, que vale nos dois modos.

## 7. Avaliação com bolsistas

**Atualização de 2026-11-22 (roadmap, segundo):** o estudo com os membros da Fábrica está em andamento, na versão de teste em 12 projetos, e é o resultado naturalístico da avaliação. Ele é medido pelo questionário (formulário enviado na semana de 22/11) e pelos registros de uso (`consultas` e `feedback`), num relatório de uso da SPEC-057 rodado sobre a cópia dos dados da SPEC-058. Antes de qualquer reingestão, o Chroma e o `catalogo.db` são copiados, para permitir medir depois a fidelidade sobre as consultas reais.

**Atualização de 2026-11-04 (release v0.6.0):** segundo o Gabriel, combinada com o orientador uma avaliação qualitativa por entrevistas com membros da Fábrica, sobre a v0.6.0 no endereço público (Fabroku). O termo validado, a dispensa de CEP e o roteiro seguem em `docs/memoria/pendencias.md`. O texto abaixo é o plano anterior.

Pendente com o orientador. Depende de o comitê de ética dispensar a submissão, porque uma submissão leva de 30 a 90 dias e não cabe no prazo. A Resolução CNS 510/2016 prevê hipóteses de dispensa. O login com HTTPS já existe (SPEC-014), e o termo de consentimento está na versão 2, provisório.

- **Se entrar:**
  - instrumento curto, de 5 a 8 itens em escala Likert (completude, confiança, esforço economizado e facilidade de uso);
  - o voto do RF17 vira dado de pesquisa;
  - consentimento e id pseudônimo (RNF04);
  - hospedagem com HTTPS (RNF10).
- **Se sair:** reescrever o objetivo 5 antes do Cap. 4, e a avaliação com usuários vira trabalho futuro.

## 8. O que fica de fora

- **Comparação entre os modos simples e agêntico:** abandonada (SPEC-037). Custo e falhas do modo agêntico aparecem como descrição do artefato, não como comparação.
- **Comparação com agentes autônomos:** descartada em definitivo.
- **Comparação de embeddings e não regressão do embedder:** responde outra pergunta de pesquisa (SPEC-033 abandonada). O EmbeddingGemma 2 fica justificado pela literatura (ADR-0023).
- **Chunking AST contra janela:** a escolha se justifica pela literatura, sem experimento próprio.
- **Busca híbrida (BM25 com vetorial):** trabalho futuro (SPEC-020 abandonada).
- **Ablação por etapa do modo agêntico:** trabalho futuro.
- **Testes estatísticos:** os resultados são descritivos; a amostra é pequena e o objetivo é caracterizar, não provar causalidade.
