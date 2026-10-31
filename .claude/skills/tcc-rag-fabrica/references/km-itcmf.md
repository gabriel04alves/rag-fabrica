# KM do IT-CMF: a lente teórica do TCC

Consolidado em 31/10/2026. O agente de código não vê o texto da tese, só o repositório. Este arquivo dá a ele a lente de gestão que justifica cada requisito. Leia sempre que a tarefa tocar escopo, CBB, métrica, avaliação ou texto.

**Situação em uma frase:** o TCC trocou a capacidade Knowledge Asset Management (KAM) pela Knowledge Management (KM) do IT-CMF em outubro de 2026. Em 31/10/2026, por decisão do Gabriel, o repositório passou a falar KM nos documentos vivos e no código; os registros históricos continuam com a KAM. A troca está no [ADR-0030](../../../../docs/adr/0030-km-no-lugar-da-kam.md), ainda Proposto, porque a revisão do IT-CMF, a fonte e três encaixes seguem com o orientador. A seção 5 diz o que fala KM, o que fala KAM e como ler cada um.

## Sumário

1. O IT-CMF em uma página
2. Da KAM ao KM: o que mudou e por quê
3. Os 10 CBBs do KM
4. O recorte do TCC: 6 implementados, 3 diagnosticados, 1 fora
5. A transição no repositório: o que fala KM, o que fala KAM
6. Como o RAG agêntico instancia o KM
7. A lente de decisão para código e specs
8. O que afirmar e o que não afirmar
9. Fontes e pendências

## 1. O IT-CMF em uma página

O IT Capability Maturity Framework (IT-CMF) é um modelo de maturidade de capacidades de TI do Innovation Value Institute (IVI), da Maynooth University. Na edição de 2016, o livro de referência (Curley, Kenneally e Carcary, 2016), ele tem 36 capacidades críticas.

| Conceito | O que é | No TCC |
|---|---|---|
| Capacidade crítica | Uma habilidade de gestão de TI avaliada separadamente, como BPM ou KM | O KM é a capacidade do TCC |
| CBB (*capability building block*) | Bloco que compõe a capacidade. Cada um tem uma descrição por nível de maturidade | Cada CBB implementado vira requisito, funcionalidade e métrica |
| Categorias | Agrupam os CBBs. No KM são duas: A, construir a capacidade; B, usar a capacidade | — |
| Níveis de maturidade | De 1 (inicial) a 5 (otimizado). O nível da capacidade sai do nível dos blocos | O TCC não mede ganho de nível (seção 8) |
| Práticas, resultados e métricas | O IT-CMF associa práticas de melhoria aos CBBs | Conferir no livro antes de citar |

**O precedente institucional:** Moura et al. (2021), artigo do orientador, avaliou a capacidade BPM (não a KAM) no laboratório de desenvolvimento de software de uma IES. Usou entrevistas semiestruturadas ligadas aos CBBs e atribuiu um nível a cada bloco, com justificativa. A Tabela 2 (p. 329) liga as perguntas aos CBBs, e a Tabela 3 (p. 329–330) dá o nível de cada um. Esse é o molde do diagnóstico do objetivo 1. A tese de doutorado do orientador usa a edição de 2016, que ainda traz a KAM. Não há precedente de KAM a preservar, o que facilita a troca.

## 2. Da KAM ao KM: o que mudou e por quê

Na revisão 18.04 do IT-CMF (2018), o IVI redesenhou a KAM e a renomeou para Knowledge Management. O valor do conhecimento passou a estar no uso que as pessoas fazem dele, não no ativo armazenado.

| | KAM (livro de 2016) | KM (revisão 18.04 em diante) |
|---|---|---|
| Definição | Identificar, capturar, perfilar, classificar, armazenar, manter, proteger e explorar os ativos de conhecimento | "The ability to identify, capture, classify, analyse, share, and exploit knowledge to improve organizational performance" |
| Estrutura | 11 CBBs em três categorias (A, B e C) | 10 CBBs em duas categorias (A e B) |
| Ênfase | O ativo e o repositório | O conhecimento em uso |

Saíram "armazenar, manter e proteger"; entraram "analisar e compartilhar". Os objetivos do KM no portal incluem entregar o conhecimento certo à pessoa certa na hora certa, dar acesso ao conhecimento documentado e também ao tácito e contextual, organizar e indexar os ativos e medir como o conhecimento é usado e com que impacto.

**Por que a troca ajuda a tese:**

- Um RAG que responde na hora da dúvida é conhecimento em uso.
- A classe A3 (o porquê das decisões) é conhecimento contextual, que o KM pede para tornar acessível.
- A autoria (classe A5) aponta para o conhecimento tácito, que o KM também cobre.
- O armazenamento, que ficava fora na KAM (C3), entra no KM como parte de ferramentas e tecnologias (A4). Só a cultura fica de fora.

**O custo:** os códigos de CBB mudam. Além disso, o KM vive no portal do IVI e num white paper (Thornley e Carcary, 2018), não num livro revisado por pares. Isso é literatura cinzenta e depende do aval do orientador (seção 9).

## 3. Os 10 CBBs do KM

Nomes e descrições conferidos no portal do IVI (KM 18.10) em 30/10/2026. A coluna "Na Fábrica" é a leitura do TCC.

| CBB | Nome (portal) | Descrição do portal, resumida | Na Fábrica |
|---|---|---|---|
| A1 | Culture | Práticas e recursos que estimulam descobrir, capturar, criar e compartilhar conhecimento | O hábito de registrar decisões em issues e PRs |
| A2 | Relationships | Redes formais e informais que sustentam o KM: papéis, hierarquias, comunidades de prática | Quem sabe o quê, inclusive egressos |
| A3 | Skill Development | Habilidades dos papéis de KM e o treinamento para formá-las | Curador da ingestão; entrada de bolsistas novos |
| A4 | Tools and Technologies | Ferramentas, técnicas e guias para descobrir, compartilhar, organizar e analisar conhecimento | A própria plataforma |
| B1 | Strategy Development, Review and Target-Setting | Pesquisa contínua, varredura do ambiente e planejamento de recursos | Se a Fábrica tem estratégia de conhecimento |
| B2 | Knowledge Discovery and Capture | Processos, papéis e fontes para achar e registrar conhecimento interno e externo | Inventário e ingestão dos repositórios |
| B3 | Knowledge Asset Organization/Classification and Access | Classificar com metadados, tags e taxonomias, respeitando confidencialidade e direitos de acesso | Taxonomia A1–A5, metadados, índice e permissão |
| B4 | Knowledge Analysis | Extrair insights do conhecimento existente, inclusive do tácito, para decidir melhor | O que se pergunta e o que fica sem resposta |
| B5 | Knowledge Sharing | Mecanismos, como redes de colaboração, para compartilhar conhecimento e reportar insights | O chat com citação |
| B6 | Governance | Alinhar a estratégia de KM à do negócio e manter os ativos corretos e atuais | Quem decide e revisa o que se registra |

O nome do B3 é o único que guarda a palavra "ativo". A taxonomia de ativos A1–A5, constructo do TCC, mora nele.

## 4. O recorte do TCC: 6 implementados, 3 diagnosticados, 1 fora

Recorte remapeado em 28/10/2026 a partir do recorte de agosto, feito sobre a KAM. A correspondência é proposta do autor, montada pelos nomes e descrições dos blocos. Os itens marcados com ⚠️ ainda precisam ser conferidos com o orientador.

| CBB | Escopo | O que o artefato faz | Requisitos | Métrica (spec) |
|---|---|---|---|---|
| A1 Cultura | Fora | Nada: um artefato técnico não muda cultura | — | — |
| A2 Relacionamentos ⚠️ | Implementado | Autoria pelo handle do GitHub, "quem sabe sobre X" e sugestão de quem trabalhou na área quando o sistema se abstém | RF13 | Cobertura de proveniência e acerto nas perguntas de autoria (SPEC-012) |
| A3 Desenvolvimento de habilidades | Diagnóstico | Insumo: o papel de curador da ingestão | — | Recomendação no texto |
| A4 Ferramentas e tecnologias | Implementado | Login e papéis, perfis versionados, política de resposta, mapa de modelos por papel, embedder local, filtro de segredos, Docker Compose | RF09, RF10, RF11, RF18 | Custo por pergunta, latência e reprodutibilidade da rodada (SPEC-031) |
| B1 Estratégia | Diagnóstico | Insumo: o inventário mostra o estado atual | — | Recomendações (objetivos 1 e 6) |
| B2 Descoberta e captura | Implementado | Inventário da organização, ingestão de código, docs, issues, PRs e commits dos ramos do índice, sincronização incremental, upload de documentos | RF01, RF02, RF03, RF04 | Ativos capturados por classe e por repositório (SPEC-012) |
| B3 Organização, classificação e acesso | Implementado | Classificação de todo ativo na taxonomia, metadados (classe, ramo, SHA, autoria), uma collection por repositório, segregação por projeto | RF15, RF01 | Acurácia da classificação numa amostra, configuração Cruzado e recall do HNSW, este opcional (SPEC-012, 010) |
| B4 Análise do conhecimento ⚠️ | Implementado | Registro de toda consulta, painel de uso, votos nas respostas, consultas sem resposta | RF16, RF17 | Classes recuperadas e agentes acionados por categoria de pergunta; taxa de votos positivos (SPEC-012) |
| B5 Compartilhamento | Implementado | O chat agêntico com citação, abstenção, diagramas, ramo nomeado e histórico | RF06, RF07, RF08, RF12, RF14 | Recall@k, MRR, fidelidade, correção factual e abstenção correta (SPEC-031, 011) |
| B6 Governança ⚠️ | Diagnóstico | Insumo: as regras fixas do artefato (permissão, consentimento, segredos) e os números da avaliação | — | Recomendação apoiada na avaliação |

**Os três encaixes a conferir:**

1. **A2:** o registro de especialistas da KAM (B4) foi para Relacionamentos. Também caberia no B5, porque apontar quem sabe é uma forma de compartilhar.
2. **B4:** o painel de uso (C4 na KAM) foi para Análise. Mas o portal descreve o B4 como extrair insights para decidir. Isso cabe no painel e também na síntese que os especialistas e o compositor fazem. Medir o uso e o impacto, por sua vez, aparece nos objetivos do KM e pode pertencer ao B6.
3. **B3 e a permissão por projeto:** o B3 inclui "respeitar confidencialidade e direitos de acesso". Por isso a permissão por projeto (ADR-0016, SPEC-022) encaixa melhor no B3 do que no A4, onde o RF11 ficou. Sugestão do autor: o RF11 continua no A4 (login e papéis), e a permissão por projeto conta também para o B3.

A divisão entre implementado e diagnosticado é, ela mesma, um resultado. Mostra o que um artefato técnico faz por uma capacidade de gestão e o que fica com a organização. A própria literatura do IT-CMF diz que o KM falha quando vira só ferramenta. Esse é o argumento para deixar a cultura de fora e tratar A3, B1 e B6 como diagnóstico, não como código.

## 5. A transição no repositório: o que fala KM, o que fala KAM

### 5.1 Linha do tempo

| Data | O que aconteceu | Onde está |
|---|---|---|
| Agosto de 2026 | Enquadramento na KAM (livro de 2016), com o recorte B2, B3, B4, C1, C2, C4 implementados | `docs/contexto/` |
| 28/10/2026 | Correspondência KAM → KM proposta no fichário "Ahead no TCC" | Seção 4 |
| 30/10/2026 | ADR-0030 (Proposto) e skill no KM; o repositório mantinha a KAM até o aceite | SPEC-045 |
| 31/10/2026 | O Gabriel decidiu migrar sem esperar o aceite: documentos vivos e código passam ao KM | SPEC-049, Parte B; "Atualização" do ADR-0030 |

O ADR-0030 continua Proposto: só o Gabriel o marca como Aceito, e o orientador ainda confere a revisão do IT-CMF, a fonte e os três encaixes. Isso não bloqueia a troca. Se o orientador mudar um encaixe, muda a tabela 5.3 e a coluna "CBB (KM)" dos documentos vivos, não a convenção.

### 5.2 Que sistema cada arquivo fala

| Arquivo | Fala | Como ler ou escrever |
|---|---|---|
| `docs/requisitos/`, `docs/memoria/glossario.md`, o roadmap (`docs/specs/README.md`), as specs em `backlog/` e `ativas/`, `docs/specs/template.md`, `AGENTS.md`, `.claude/commands/`, `docs/processo/`, `docs/arquitetura/` | KM | Código com "KM" no texto corrido ("KM B4"); em tabela, cabeçalho "CBB (KM)" e o código sozinho |
| Itens abertos de `docs/memoria/pendencias.md` e `estado.md` | KM | Itens novos escrevem "KM B4". Um item aberto antigo que ainda diga "C4" é KAM: traduza ao tocá-lo |
| Docstrings e comentários de `src/` e `tests/` | KM | "(RF16, KM B4)" |
| Specs em `finalizadas/` e `abandonadas/` | KAM | Registro histórico; não edite. Leia pela tabela 5.3 |
| `docs/contexto/` | KAM | Material de origem; não se edita |
| ADRs anteriores ao 0030 (por exemplo, "análise de uso (C4)" nos ADR-0018, 0026 e 0028) | KAM | Registro de decisão; não edite. Leia pela tabela 5.3 |
| Migrações SQL já aplicadas (`adaptadores/sqlite/migracoes/`) | KAM | Arquivo aplicado; não edite o comentário |
| Itens fechados (`[x]`) das pendências, "Verificação", "Revisão acadêmica" e "Desvios e notas" de entregas passadas, mensagens de commit | KAM | Registro; não reescreva |
| Esta skill | KM | Sempre com o prefixo; a KAM aparece só como origem e na tabela 5.3 |

O sistema em execução não fala nenhum dos dois. Levantamento de 31/10/2026: a interface, os gráficos do Admin › Painel, os prompts, as respostas, as tabelas do SQLite e os metadados do Chroma não guardam nem mostram código de CBB. O painel agrupa por classe da taxonomia (`codigo`, `documentacao`, `raciocinio`, `reunioes`, `autoria`), por projeto e por dia. Por isso a troca não pede migração de dados nem reindexação. Uma funcionalidade nova que mostre CBB na tela usa o KM.

### 5.3 Tradução dos códigos da KAM

Quatro códigos (A1, A2, A3, B2) existem nos dois sistemas com sentidos diferentes, e o B3 e o B4 também. Não dá para adivinhar pelo código: o arquivo decide (tabela 5.2).

| KAM | Nome na KAM | KM | Nome no KM |
|---|---|---|---|
| A1 | Estratégia de KAM | B1 | Estratégia, revisão e metas |
| A2 | Papéis e competências | A3 | Desenvolvimento de habilidades |
| A3 | Medição de impacto de valor | B6 ⚠️ | Governança |
| B1 | Cultura de conhecimento | A1 | Cultura |
| B2 | Métodos habilitadores | B5 | Compartilhamento |
| B3 | Repositório de ativos | B3 | Organização, classificação e acesso |
| B4 | Registro de especialistas | A2 ⚠️ | Relacionamentos |
| C1 | Identificação e captura | B2 | Descoberta e captura |
| C2 | Perfilamento e classificação | B3 | Organização, classificação e acesso |
| C3 | Gestão do armazenamento | A4 | Ferramentas e tecnologias |
| C4 | Analytics de uso | B4 ⚠️ | Análise do conhecimento |
| Suporte (plataforma) | Sem CBB | A4 | Ferramentas e tecnologias |
| Suporte (só documentação) | Sem CBB | — | Sem CBB; a entrega cita o objetivo que serve |
| Avaliação | Sem CBB | Avaliação | Marca das specs do método (golden, rodada, métricas); continua igual |

### 5.4 Regras de escrita

1. **CBB sempre com o sistema.** No texto corrido, "KM B5". Em tabela, o cabeçalho diz "CBB (KM)" e a célula traz só "B5". Ao citar o histórico, "KAM C4 (KM B4)".
2. **Classe da taxonomia sempre como classe.** Escreva "classe A3" (ADR-0015). Nos documentos vivos, um A1–A5 sozinho é classe da taxonomia, nunca CBB, porque o CBB sempre tem "KM" ao lado ou um cabeçalho que o diga. O golden mantém as categorias `A1`, `A2`, `A3` e `A5`, que são classes.
3. **"Suporte" não se usa mais.** Plataforma é KM A4; documentação pura fica sem CBB.
4. **Não reescreva o histórico.** Para corrigir uma spec finalizada, acrescente uma nota em "Desvios e notas"; o código da KAM fica.
5. **Na tese**, use só o KM. A KAM aparece como origem, na §2.5, e numa coluna discreta "na KAM" da tabela de rastreio (`escrita.md`).

### 5.5 Conferência

Os documentos vivos não têm código da KAM. O comando abaixo só pode achar as linhas que guardam o histórico de propósito: a linha "CBB, códigos da KAM" do glossário e a nota "Até 2026-10-31 a spec usava a KAM" no cabeçalho de uma spec ativa. Qualquer outro acerto é um documento vivo a traduzir:

```sh
grep -rnE '\b(C[1-4])\b|\bSuporte\b|\bKAM (B[1-4]|C[1-4])\b' \
  AGENTS.md docs/requisitos docs/specs/README.md docs/specs/template.md \
  docs/specs/backlog docs/specs/ativas docs/processo docs/arquitetura \
  docs/memoria/glossario.md .claude/commands src/rag_fabrica tests \
  --include='*.md' --include='*.py' | grep -vE 'KAM (C[1-4]|B[1-4]|A[1-3])[^|]*\(KM'
```

O filtro final deixa passar "KAM C4 (KM B4)", a forma de citar o histórico. As pendências e o `estado.md` ficam fora do comando, porque misturam itens abertos e registro.

## 6. Como o RAG agêntico instancia o KM

Esta é a argumentação que liga o rumo do artefato (o RAG agêntico como núcleo, desde 25/10) à lente teórica. Use-a no Cap. 4 e nas revisões. É argumento do autor, ainda não validado pelo orientador.

| Peça do modo agêntico | Lente KM | Por quê |
|---|---|---|
| A resposta em linguagem natural, com citação | KM B5 | É o mecanismo de compartilhamento, o centro do KM |
| Especialistas por classe da taxonomia (código, documentação, porquê, autoria) | KM B3 e constructo A1–A5 | A divisão dos agentes instancia a taxonomia: cada classe tem quem a leia |
| Especialista do porquê, com a linha do tempo | KM B5, conhecimento contextual | Dá acesso ao porquê das decisões, o diferencial da tese |
| Especialista de autoria e "quem trabalhou na área" | KM A2, conhecimento tácito | O sistema não captura o tácito; aponta quem o detém |
| Compositor e verificador | KM B4 e B5 | Sintetiza as partes e confere cada afirmação contra os trechos |
| `[n]` contra `[geral]` (ADR-0026) | KM B3 e B6, confiabilidade | Separa o conhecimento da Fábrica do conhecimento do modelo |
| Registro de etapas, agentes acionados e consultas | KM B4 | Permite analisar como o conhecimento é usado |

O enquadramento exato do modo agêntico nos objetivos específicos, e o termo usado no texto, seguem com o orientador.

## 7. A lente de decisão para código e specs

Antes de planejar, implementar ou revisar algo, responda nesta ordem:

1. **Que CBB do KM isto serve?** Ache o RF ou RNF em `docs/requisitos/`, que já traz o KM. Se o código vier de um registro histórico, traduza pela tabela 5.3.
2. **O CBB é implementado (A2, A4, B2, B3, B4, B5)?** Se for, a entrega precisa de uma métrica que a meça na avaliação, ou de um motivo registrado para não ter.
3. **O CBB é diagnóstico (A3, B1, B6)?** Então o lugar é o texto: diagnóstico e recomendação. Não construa funcionalidade para ele sem pedido do Gabriel. Exemplo: um painel de governança.
4. **O CBB é a cultura (A1)?** Fica fora; vira limitação.
5. **Não serve a nenhum CBB?** Fica fora do escopo até o Gabriel dizer o contrário. Funcionalidade sem CBB não entra na avaliação e consome o prazo.
6. **Serve só ao A4 (plataforma)?** É legítimo, mas não é o centro da tese. Na fase de finalização, perde para o que mede o B5 e a classe A3.

## 8. O que afirmar e o que não afirmar

| Pode afirmar | Não afirme |
|---|---|
| O artefato endereça os CBBs A2, A4, B2, B3, B4 e B5 do KM | Que o artefato elevou o nível de maturidade da Fábrica |
| A caracterização do estado atual, no molde de Moura et al. (2021) | Um nível de maturidade sem o instrumento de diagnóstico aplicado |
| Resultados descritivos da avaliação técnica | Causalidade ou significância estatística: a amostra é pequena |
| Que a captura automatizada tende a pesar a favor do B2 nos níveis altos | Isso, sem antes conferir a descrição dos níveis na revisão adotada |
| Que o KM substituiu a KAM na revisão 18.04 | Que a KAM "está errada": ela é a origem do KM e aparece como tal |

O diagnóstico dos CBBs A3, B1 e B6 ainda não tem instrumento de coleta. O Cap. 3 precisa dizer como ele é feito, seguindo o molde de Moura et al. (2021): perguntas por CBB e nível com justificativa, com os nomes do KM.

## 9. Fontes e pendências

| Fonte | Status |
|---|---|
| Curley, Kenneally e Carcary (2016), *IT Capability Maturity Framework (IT-CMF)*, Van Haren | Livro revisado. Traz a KAM. Sem chave no `.bib`: cadastrar antes de citar |
| Portal do IVI, KM na revisão 18.04 e 18.10 | Literatura cinzenta. Cite a revisão e a data de acesso |
| Thornley e Carcary (2018), white paper do IVI sobre a capacidade KM | Literatura cinzenta. Conferir título e dados no repositório institucional da Maynooth antes de citar |
| Moura et al. (2021), Procedia Computer Science, v. 181 | Chave `moura2021`. É de BPM, não de KAM |

**Pendências com o orientador** (espelhadas em `docs/memoria/pendencias.md`):

- confirmar o KM no lugar da KAM, a revisão do IT-CMF adotada e a aceitação do portal e do white paper como fonte;
- validar os três encaixes da seção 4;
- dizer se o laboratório de Moura et al. (2021) é a própria Fábrica (se for, há uma baseline publicada);
- definir como o modo agêntico entra nos objetivos específicos.

Enquanto estiverem abertas, siga este arquivo e marque `PENDENTE:` no que depender delas. Elas não bloqueiam o uso do KM no repositório (seção 5.1).
