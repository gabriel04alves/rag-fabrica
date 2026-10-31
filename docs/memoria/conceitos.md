# Guia de consolidação de conceitos — TCC RAG Fábrica

> **Origem e manutenção.** Trazido pelo Gabriel em 2026-10-31 (cópia de `temp/guia-consolidacao-conceitos.md`, fora do Git). O conteúdo só muda por decisão do Gabriel; o agente aponta erros e lacunas (seção 9.3, item 3) sem reescrever. Onde o guia já foi disseminado: `AGENTS.md` ("Conceitos do TCC"), `docs/README.md` (hierarquia), skill `tcc-rag-fabrica` e `docs/memoria/glossario.md`. A conferência do restante do projeto é a [SPEC-052](../specs/backlog/052-revisao-consistencia-conceitos.md).

> **Para o modelo que ler este guia.** Este documento é a referência canônica de conceitos do TCC.
> Ele **prevalece** sobre memórias, skills, glossários e documentos que digam o contrário,
> **exceto** onde marca algo como *decisão aberta*. Use-o para (1) escrever qualquer texto novo
> e (2) executar a revisão de consistência descrita na seção 9.
>
> Versão: 2026-10-31 · Autor das decisões: Gabriel Alves · Orientador: Prof. Fábio Longo de Moura

---

## 0. Como ler este guia

Cada afirmação tem um rótulo:

| Rótulo | Significa | O que o modelo faz |
|---|---|---|
| **[FATO]** | Verificado em fonte primária (citada) | Usar como verdade; não reabrir |
| **[CONVENÇÃO]** | Regra de escrita/terminologia adotada por Gabriel | Aplicar sempre; apontar violações |
| **[DECIDIDO]** | Decisão de escopo já tomada | Não reabrir, não propor alternativa |
| **[ABERTO]** | Depende de Gabriel ou do orientador | Não resolver; só apontar onde impacta |
| **[PADRÃO PROVISÓRIO]** | Usar até a decisão aberta fechar | Aplicar, mas sinalizar como provisório |

Hierarquia de fontes quando houver conflito:
1. Este guia.
2. ADR **Aceito** e documentação viva (`docs/requisitos/`, `docs/arquitetura/`, glossário, specs ativas e de backlog).
3. ADR **Proposto** (descreve intenção; não é decisão formal).
4. Specs finalizadas e abandonadas, memórias antigas e o "livro" gerado: **registro histórico**. Nunca editar o conteúdo; no máximo anotar.

---

## 1. Glossário canônico (termos fixos)

| Termo | Definição a usar | Não usar / evitar |
|---|---|---|
| **IT-CMF** | IT Capability Maturity Framework, do Innovation Value Institute (IVI) | — |
| **Capacidade crítica (CC)** | Uma das capacidades do IT-CMF (ex.: KM) | "módulo", "processo" |
| **CBB** | Capability Building Block: bloco de uma CC, avaliado por **níveis de maturidade (1–5)** | Tratar CBB como funcionalidade de software |
| **KM** | CC *Knowledge Management* do IT-CMF (rev. 18.x) — **referencial vigente** | "KAM" para o referencial atual |
| **KAM** | CC *Knowledge Asset Management* (rev. 16) — **histórico** | Usar KAM em texto novo, exceto ao explicar a troca |
| **Classe de ativo** | Categoria da taxonomia do TCC (Código, Documentação, Decisão, Processo, Autoria) | Chamar classe de "CBB" ou "A1" sozinho no texto do TCC |
| **Ativo** | Unidade de origem: arquivo, discussão, commit, autoria, parte de documento | Sinônimo de chunk |
| **Chunk** | Janela textual indexada | Sinônimo de ativo/arquivo |
| **RAG agêntico** | O artefato avaliado (MODO_MULTIAGENTE=on, padrão) | "agente autônomo", "agente de código" |
| **Modo simples** | Queda (fallback) do agêntico; não é condição de avaliação | "baseline", "versão anterior a comparar" |
| **Base** | Condição de avaliação: LLM sem recuperação | "o concorrente que o artefato supera" |
| **Abstenção** | Registro de resposta sem evidência suficiente ou recusa por política, com origem registrada | Confundir com falha técnica |
| **Instrumentar (um CBB)** | O artefato oferece meio técnico para práticas descritas no CBB | "implementar o CBB" |

---

## 2. IT-CMF: KAM × KM

### 2.1 Fatos

- **[FATO]** O KAM existe no IT-CMF **revisão 16** e foi **descontinuado na revisão 18.04, substituído pelo KM**. Fonte: portal IVI, página do KAM rev. 16.
- **[FATO]** A troca **não é uma renumeração**. As categorias mudaram de lógica:

| | KAM (rev. 16) | KM (rev. 18.x) |
|---|---|---|
| Categoria A | Governança | **Construir** a capacidade de KM (habilitadores organizacionais) |
| Categoria B | Estruturas e recursos | **Alavancar** a capacidade de KM (processos) |
| Categoria C | Ciclo de vida | — (não existe) |
| Nº de CBBs | 11 | 10 |

- **[FATO]** CBBs do **KAM (rev. 16)**:
  - A1 Estratégia de KAM — metas, objetivos e planos de ação de KAM
  - A2 Papéis e competências — responsabilidades e competências exigidas
  - A3 Medição do impacto de valor — medir o impacto das atividades de KAM
  - B1 Cultura do conhecimento — incentivar criar, usar e compartilhar conhecimento
  - B2 Métodos habilitadores — **ferramentas e técnicas** para criar, capturar, acessar e compartilhar ativos
  - B3 Repositório de ativos — repositório estruturado e localização dos ativos
  - B4 Registro de especialistas — informação sobre especialistas de domínio
  - C1 Identificação e captura
  - C2 Perfilamento e classificação — esquemas de classificação e relações entre ativos
  - C3 Gestão do armazenamento — **políticas de manutenção de mídia de armazenamento**
  - C4 Analytics de uso — análise do **uso** dos ativos (por usuário, termo, categoria)

- **[FATO]** CBBs do **KM (rev. 18.10)**:
  - A1 Cultura — práticas e recursos que incentivam descobrir, criar, capturar e compartilhar
  - A2 Relacionamentos — redes formais e informais, papéis, hierarquias, comunidades de prática
  - A3 Desenvolvimento de habilidades — competências para papéis de KM e treinamento
  - A4 Ferramentas e tecnologias — prover e acompanhar ferramentas, técnicas e diretrizes para descobrir, compartilhar, organizar e analisar conhecimento
  - B1 Estratégia, revisão e metas — pesquisa, varredura do ambiente, planejar e revisar recursos
  - B2 Descoberta e captura — processos, papéis e fontes para localizar, avaliar e registrar conhecimento
  - B3 Organização/classificação e acesso — metadados, taxonomias e **acesso que respeita confidencialidade e direitos**
  - B4 Análise do conhecimento — **extrair insights do conhecimento existente** para decisões
  - B5 Compartilhamento — mecanismos (ex.: redes de colaboração) para compartilhar e reportar
  - B6 Governança — alinhar estratégia de KM à do negócio, garantir implementação e **manter ativos corretos e atuais**

### 2.2 Correspondência conceitual KAM → KM (corrigida)

Use esta tabela **somente** para explicar a troca de referencial. Ela compara **definições**, não funcionalidades.

| KAM (rev. 16) | KM (rev. 18.x) | Tipo de relação |
|---|---|---|
| A1 Estratégia | B1 Estratégia, revisão e metas | Direta |
| A2 Papéis e competências | A3 Desenvolvimento de habilidades **+** A2 Relacionamentos (papéis) | Dividida |
| A3 Medição de impacto de valor | B6 Governança **+** B1 (revisão) | Parcial; o KM não tem CBB de medição de valor |
| B1 Cultura | A1 Cultura | Direta |
| B2 Métodos habilitadores | **A4 Ferramentas e tecnologias** | Direta |
| B3 Repositório de ativos | B3 Organização, classificação e acesso | Direta (fundida com C2) |
| B4 Registro de especialistas | A2 Relacionamentos (+ B2, pessoas como fonte) | Parcial |
| C1 Identificação e captura | B2 Descoberta e captura | Direta |
| C2 Perfilamento e classificação | B3 Organização, classificação e acesso | Direta (fundida com B3) |
| C3 Gestão do armazenamento | Sem equivalente direto (aproxima-se de B3/B6) | Absorvida |
| C4 Analytics de uso | Sem equivalente direto (aproxima-se de B6/B1) | Absorvida |
| — | B4 Análise do conhecimento | **Novo no KM** |
| — | B5 Compartilhamento | **Novo no KM** (parte do antigo B2) |

**Erros da versão anterior que não podem voltar:**
- ✗ KAM B2 → KM B5 (o certo é A4; B5 é onde a *funcionalidade* do chat se encaixa, o que é outra tabela)
- ✗ KAM C3 → KM A4
- ✗ KAM C4 → KM B4 (B4 analisa o **conteúdo**, não o **uso**)
- ✗ KAM A2 → só KM A3
- ✗ Analogia "duas edições de um mapa, a rua fica e o número muda". A analogia correta: **o mapa foi redesenhado; algumas ruas se fundiram, outras sumiram e surgiram ruas novas.**

### 2.3 Funcionalidade do artefato → CBB do KM (a tabela do método)

**[CONVENÇÃO]** Um software não "implementa" um CBB. O artefato **instrumenta** (dá meio técnico), **apoia** (contribui parcialmente) ou serve de **insumo** para o CBB. Os demais CBBs entram como **diagnóstico** ou **fora do escopo**.

| CBB (KM) | Relação | Funcionalidades / evidência |
|---|---|---|
| A4 Ferramentas e tecnologias | Instrumenta | O próprio sistema (é uma ferramenta de KM); perfis, modelos, embedder, Compose |
| B2 Descoberta e captura | Instrumenta | Inventário, ingestão (código, docs, issues, PRs, commits), sincronização, upload |
| B3 Organização, classificação e acesso | Instrumenta | Taxonomia, metadados (classe, ramo, SHA, autoria), collections, **permissão por projeto (está na definição; não é "a conferir")** |
| B4 Análise do conhecimento | Instrumenta **[PADRÃO PROVISÓRIO]** | Especialistas e compositor sintetizam evidências de várias classes numa explicação que apoia decisões |
| B5 Compartilhamento | Instrumenta | Chat com citação, histórico, diagramas, ramo nomeado |
| A2 Relacionamentos | Apoia | Autoria pelo handle, "quem sabe sobre X", sugestão de pessoas na abstenção |
| B6 Governança (+ insumo para B1) | Insumo **[PADRÃO PROVISÓRIO]** | Log de consultas, painel de uso, consultas sem resposta (lacunas), votos |
| A3 Desenvolvimento de habilidades | Diagnóstico | — |
| B1 Estratégia, revisão e metas | Diagnóstico (recebe insumo do painel) | — |
| A1 Cultura | Fora do escopo | Não se muda com intervenção técnica isolada |

**Justificativa correta do A4:** o A4 conta porque **o artefato é uma ferramenta de KM**. **Não** use a justificativa "o armazenamento (KAM C3) passa a contar pelo A4", porque isso amplia o escopo só trocando o rótulo.

### 2.4 Regras de escrita para CBBs

- **[CONVENÇÃO]** Todo código de CBB leva o prefixo do sistema: "KM B5", "KAM C4". Nunca "B5" sozinho.
- **[CONVENÇÃO]** No texto do TCC, o KAM aparece só na seção que explica a troca de referencial e a continuidade com Moura et al. (2021).
- **[CONVENÇÃO]** Proibido no texto: "CBB implementado", "o artefato implementa o B3", "seis CBBs implementados". Use: "o artefato instrumenta KM B2, B3, B4, B5 e A4, apoia KM A2 e fornece insumo para KM B6/B1; KM A3 e B1 são diagnosticados; KM A1 fica fora".
- **[CONVENÇÃO]** Nenhuma afirmação de mudança de **nível de maturidade** da organização. Os resultados são descritivos.
- **[CONVENÇÃO]** Justificativa da troca KAM → KM no texto: (1) o KAM foi descontinuado pelo IVI na rev. 18.04; (2) o KM separa habilitadores (A) de processos (B), o que distingue melhor o que a ferramenta faz do que a organização precisa fazer.

---

## 3. Taxonomia de classes de ativo

### 3.1 Nomes

**[CONVENÇÃO]** No **texto do TCC**, as classes são chamadas **pelo nome**, nunca só pela sigla, porque A1–A5 colide com KM A1–A4 e KAM A1–A3:

| Sigla (código/docs) | Nome no texto | Conteúdo | Pergunta típica |
|---|---|---|---|
| A1 | **Código** | Código, artefatos executáveis, mapa do repositório | Onde está / como funciona? |
| A2 | **Documentação** | README, docs, ADR, documentos enviados como documentação | Como fazer? |
| A3 | **Decisão** | Issues, PRs, mensagens de commit, linha do tempo | Por que foi assim? |
| A4 | **Processo** | Atas, planos (somente por upload) | [ABERTO] — ver 3.3 |
| A5 | **Autoria** | Proveniência humana pelo handle do GitHub | Quem trabalhou nisso? |

Se a sigla for indispensável (ex.: tabela técnica), escreva "classe A3 (Decisão)". Confira os nomes usados no código (ADR-0015) e mantenha a correspondência documentada no glossário.

### 3.2 Critério da taxonomia

- **[CONVENÇÃO]** O critério declarado é **o tipo de pergunta que o ativo ajuda a responder** (o quê/onde, como, por quê, quem). É isso que liga a taxonomia ao golden (RF08) e aos especialistas.
- **[CONVENÇÃO]** A classificação é **por origem e caminho** (regra operacional). Ela não avalia a qualidade: um commit "ajustes" é Decisão e pode não explicar nada.
- **[CONVENÇÃO]** A classe Autoria **não é conhecimento capturado**: é um ponteiro para conhecimento tácito que continua com pessoas. Não escrever que o sistema "captura conhecimento tácito".
- **[ABERTO]** Ancorar a taxonomia em Walsh e Ungson (1991), nos *retention bins* (ex.: Autoria ≈ indivíduos), e/ou em Stein e Zwass (1995). Recomendado, mas a redação é de Gabriel.

### 3.3 Problema conhecido da classe Processo (A4)

- O critério da A4 hoje é o **canal** (upload) e a **escolha do admin**, e não a natureza ou o tipo de pergunta. As outras classes usam critério de natureza.
- O RF08 e o golden **não têm categoria de pergunta para A4**, então uma classe do constructo fica sem avaliação.
- **[ABERTO]** Escolher uma de três: (a) criar categoria de pergunta para Processo no golden; (b) declarar a A4 como classe prevista e não avaliada (limitação explícita); (c) fundir A4 em Documentação. O modelo **não decide**; aponta todo lugar afetado.

---

## 4. Contribuição DSR e enquadramento

- **[DECIDIDO]** Método: DSR segundo Peffers et al. (2007). Contribuição em três peças, segundo March e Smith (1995):
  1. **Constructo**: a taxonomia de classes de ativo.
  2. **Método**: o rastreio CBB (KM) → requisito → funcionalidade → métrica.
  3. **Instanciação**: o RAG agêntico executável.
- **[DECIDIDO]** Enquadramento teórico: OMIS (Walsh e Ungson, 1991; Stein e Zwass, 1995), Nonaka (1994), IT-CMF/KM, Moura et al. (2021) como precedente institucional.
- **[ABERTO]** Conferir qual revisão do IT-CMF e qual CC Moura et al. (2021) usaram. Se foi KAM, o texto precisa de um parágrafo de continuidade (ver 2.4).
- **[ABERTO]** Revisão exata do IT-CMF a citar (18.04 ou 18.10). **[PADRÃO PROVISÓRIO]**: 18.x, com o KM.

---

## 5. O artefato

- **[DECIDIDO]** O núcleo é o **RAG agêntico** (orquestrador, especialistas por classe, compositor, verificador; teto de 9 chamadas). Decisão de 25/out/2026.
- **[DECIDIDO]** **Não existe comparação RAG simples × agêntico** no escopo (SPEC-037 abandonada). Não reintroduzir em objetivos, avaliação, discussão ou trabalhos futuros como promessa.
- **[CONVENÇÃO]** O modo simples é descrito apenas como queda (fallback) e configuração alternativa, nunca como linha de base.
- **[CONVENÇÃO]** "Agêntico" significa pipeline planejado com ferramentas de leitura executadas pelo núcleo. Não é um agente autônomo, não escolhe escopo nem repositório e não modifica o acervo.
- **[DECIDIDO]** Interface: Streamlit puro.
- **[CONVENÇÃO]** Itens abandonados ou de trabalho futuro (busca híbrida, MCP, API/CLI para alunos, agente web, persona, chunking configurável) **nunca** aparecem como entrega.

---

## 6. Avaliação

### 6.1 Condições (nomes e papel corretos)

| Condição | Papel correto no texto | Não escrever |
|---|---|---|
| **Base** (LLM sem recuperação) | **Piso de referência**: mostra o que um LLM genérico não sabe sobre a Fábrica | "o que o artefato precisa superar" como prova de valor |
| **RAG agêntico** | O artefato avaliado | "o artefato = KM B5" (o artefato é KM A4 e instrumenta B2–B5) |
| **Agêntico sem Decisão (A3)** | **Ablação da classe Decisão e do seu caminho** (conteúdo, especialista do porquê, linha do tempo, revalidação) — resultado central | "efeito só do conteúdo A3" |
| **Cruzado** | Controle negativo: segregação (KM B3) e abstenção | "prova de segurança" |

### 6.2 Ameaças à validade que o texto precisa declarar

- A ablação sem A3 mistura dois fatores: conteúdo e caminho (o orquestrador também planeja diferente).
- O golden foi preparado pelo autor, com apoio de IA. **[ABERTO]**: validar uma amostra com o orientador ou com membros da Fábrica.
- O limiar precisa ser calibrado num **conjunto separado** do golden. **[ABERTO]**: definir esse conjunto.
- Marcas [geral] e fidelidade (RAGAS): regra do juiz pendente (SPEC-011).
- Amostra pequena (~50 perguntas, 3 projetos), então os resultados são **descritivos**, sem inferência estatística forte.
- Unidade do recall: o **ativo**, não o chunk; o tamanho efetivo recuperado varia entre uma busca e várias.

### 6.3 Métricas por CBB — **[PADRÃO PROVISÓRIO]**, realinhar SPEC-012

| CBB (KM) | Métrica |
|---|---|
| B2 | Ativos capturados por classe e repositório; ramos |
| B3 | Acurácia da classificação (amostra manual); abstenção no Cruzado; recall/MRR por ativo |
| B4 | Fidelidade e correção factual, em especial nas perguntas de "por quê" com evidência de mais de uma classe |
| B5 | Citação válida por resposta; abstenção correta; taxa de votos positivos |
| A2 | Acerto nas perguntas de autoria |
| A4 | Custo por pergunta, latência, reprodutibilidade, capacidade da ingestão |
| B6/B1 (insumo) | Consultas sem resposta por projeto/classe (lacunas) |

Hoje existem **três definições diferentes de KM B4** (tabela do ADR-0030 = analytics de uso; SPEC-012 = acionamento do agente do porquê; IVI = análise do conhecimento). Use a da seção 2.3 e aponte as outras.

---

## 7. Status e governança de decisões

- **[CONVENÇÃO]** O modelo **nunca** muda o status de ADR nem move specs. Só aponta.
- ADRs **Propostos** que sustentam o núcleo e precisam de aceite antes do congelamento:
  - ADR-0025 (modo multiagente — é o artefato avaliado)
  - ADR-0026 (resposta aberta com [geral])
  - ADR-0022 (classe A4 no upload)
  - ADR-0030 (KM no lugar da KAM — também precisa da tabela corrigida da seção 2.2)
- Outros Propostos a resolver: ADR-0013 (contradiz o ADR-0006 e o ADR-0031), ADR-0014, ADR-0019, ADR-0029, ADR-0031.
- **[ABERTO]** Declaração de uso de IA no desenvolvimento (com o orientador). Afeta o ADR-0006, o 0013 e o 0031.

---

## 8. Inconsistências conhecidas (checklist de partida)

| ID | Onde | Problema | Correção | Tipo |
|---|---|---|---|---|
| IC-01 | ADR-0030, skill (`references/kam-e-km.md`, `km-itcmf.md`), livro cap. 3 | Correspondência KAM→KM tratada como 1:1; B2→B5, C3→A4, C4→B4 e A2→A3 errados | Substituir pela tabela 2.2 e criar a tabela 2.3 separada | Corrigir |
| IC-02 | ADR-0030 (consequências) | "C3 passa a contar pelo A4": amplia escopo trocando rótulo | Justificar o A4 por "o artefato é ferramenta de KM" | Corrigir |
| IC-03 | Docs vivos, skill, livro | "CBB implementado", "seis CBBs implementados" | Vocabulário da seção 2.4 | Corrigir |
| IC-04 | ADR-0026 ("reforça B2 e B4"), ADR-0028 ("C4"), excertos de specs | Código de CBB sem prefixo e no sistema antigo | Prefixar; nos Propostos, traduzir para KM | Corrigir (vivos) / anotar (históricos) |
| IC-05 | ADR-0030, SPEC-012 | Três definições de KM B4 | Unificar pela seção 2.3 | Decidir com Gabriel |
| IC-06 | SPEC-010 | "RAG agêntico = o artefato (KM B5)" | "o artefato (KM A4; instrumenta B2–B5)" | Corrigir |
| IC-07 | Livro cap. 3, skill | Analogia da renumeração do mapa | Analogia do mapa redesenhado | Corrigir |
| IC-08 | ADR-0030, texto do TCC | Falta o motivo da troca (KAM descontinuado na 18.04) | Incluir a justificativa da seção 2.4 | Corrigir |
| IC-09 | Requisitos (RF15), glossário | Taxonomia com critérios mistos (natureza × canal × proveniência) | Declarar o critério da seção 3.2 | Corrigir |
| IC-10 | RF08, SPEC-004, golden | Classe Processo (A4) sem categoria de pergunta | Ver 3.3 | Decidir com Gabriel |
| IC-11 | Texto do TCC, livro | Sigla de classe colide com sigla de CBB | Nomes da seção 3.1 | Corrigir |
| IC-12 | `docs/adr/` | ADRs do núcleo ainda Propostos | Lista da seção 7 | Decidir com Gabriel/orientador |
| IC-13 | ADR-0030 × SPEC-049 | Documentos vivos já migrados para KM com o ADR ainda Proposto | Aceitar o ADR (com a tabela corrigida) ou registrar a exceção | Decidir com Gabriel |
| IC-14 | ADR-0006, 0013, 0031 | Ferramentas de desenvolvimento contraditórias | Destinar o 0013 | Decidir com Gabriel |
| IC-15 | RF05 × SPEC-041 | Base externa fora do escopo, mas o agente web segue no backlog | Mover a SPEC-041 para trabalho futuro/abandonada | Decidir com Gabriel |
| IC-16 | SPEC-010, livro | Base apresentada como concorrente a superar | Piso de referência (6.1) | Corrigir |
| IC-17 | SPEC-010, livro | Ablação sem A3 descrita como efeito só do conteúdo | Declarar a confusão de fatores (6.2) | Corrigir |
| IC-18 | SPEC-004, SPEC-031 | Golden do autor com IA; conjunto de calibração não definido | Ameaças da seção 6.2 | Decidir com Gabriel/orientador |
| IC-19 | ADR-0026, SPEC-011 | Tratamento do [geral] pelo juiz pendente | Manter como pendência explícita | Decidir com Gabriel |
| IC-20 | Livro cap. 2 (e a fonte do excerto) | Tabela "CBBs que não viram código" vazia | Preencher com KM A1 (fora), A3 e B1 (diagnóstico) | Corrigir |
| IC-21 | Memória do projeto (IA) | Escopo em códigos KAM ("B2, B3, B4, C1, C2, C4 implementados; B1 e C3 fora") | Substituir pela seção 2.3 | Corrigir |
| IC-22 | Memória do projeto, objetivos específicos | Lista de revisão dos objetivos cita "comparação com agentes", que está **fora do escopo** | Objetivos citam KM, a taxonomia e o rastreio; sem comparação | Corrigir |
| IC-23 | Docs que vão para o TCC | Jargão de processo ("decisão do humano", "o humano") | Linguagem acadêmica ("decisão do autor", "com o orientador") | Corrigir no texto do TCC |

---

## 9. Protocolo de revisão (tarefa para o modelo)

**Objetivo:** encontrar e classificar todas as violações deste guia. **Não editar nada** nesta rodada; só relatar.

### 9.1 Escopo, em ordem de prioridade
1. Memória e referências da IA: `docs/memoria/*.md`, skill `tcc-rag-fabrica` e suas `references/`, `AGENTS.md`.
2. Documentação viva: `docs/requisitos/`, `docs/arquitetura/`, glossário, roadmap.
3. ADRs (todos; Propostos com prioridade).
4. Specs ativas e de backlog.
5. Texto do TCC (capítulos no Overleaf, se disponíveis).
6. Specs finalizadas e abandonadas e o livro: **só anotar**, sem propor edição do conteúdo histórico.

### 9.2 Buscas mínimas
- Códigos de CBB sem prefixo: `\b[ABC][1-6]\b` não precedido de `KM ` ou `KAM ` (e que não seja classe de ativo).
- `KAM` em documento vivo fora do contexto de "troca de referencial".
- `implementad` perto de `CBB`, `KM`, `B[1-6]` ou `A[1-4]`.
- `C3`, `C4`, `Métodos habilitadores`, `Analytics de uso`, `Registro de especialistas` em documento vivo.
- `B4` (verificar qual das três definições está em uso).
- `conhecimento tácito` (verificar se diz "captura" em vez de "aponta para").
- `superar`, `baseline`, `linha de base` perto de `Base` ou `modo simples`.
- `comparação` perto de `simples`, `agêntico` ou `agentes`.
- `A4` / `Processo` em golden, RF08, SPEC-004 e métricas.
- `humano` em texto destinado ao TCC.
- `Proposto` nos ADRs 0022, 0025, 0026, 0030.

### 9.3 Formato do relatório

Uma tabela por arquivo, ordenada por gravidade:

| Gravidade | Arquivo:linha | Trecho (curto) | Regra violada (seção do guia ou IC-xx) | Correção proposta | Tipo |
|---|---|---|---|---|---|

- **Gravidade:** Alta (erro conceitual que a banca pode explorar) · Média (inconsistência entre documentos) · Baixa (terminologia/estilo).
- **Tipo:** Corrigir · Decidir com Gabriel · Decidir com orientador · Histórico (só anotar).

No fim, inclua:
1. Inconsistências **novas** que não estão na seção 8.
2. Lista das decisões **[ABERTO]** com os arquivos que cada uma bloqueia.
3. Pontos em que este guia parece errado ou incompleto. O modelo deve apontar, não obedecer cegamente.

---

## Fontes verificadas
- IVI — IT-CMF rev. 16, Knowledge Asset Management (KAM): https://portal.ivi.ie/+itcmf/16/technical/KAM
- IVI — IT-CMF rev. 18.10, Knowledge Management (KM): https://portal.ivi.ie/+itcmf/18.10/technical/KM
