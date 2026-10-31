# KM do IT-CMF: a lente teórica do TCC

Consolidado em 31/10/2026 e corrigido no mesmo dia pelo guia de conceitos (`docs/memoria/conceitos.md`), que prevalece sobre este arquivo exceto no que marca como **[ABERTO]**. O agente de código não vê o texto da tese, só o repositório. Este arquivo dá a ele a lente de gestão que justifica cada requisito. Leia sempre que a tarefa tocar escopo, CBB, métrica, avaliação ou texto.

**Situação em uma frase:** o TCC trocou a capacidade Knowledge Asset Management (KAM) pela Knowledge Management (KM) do IT-CMF em outubro de 2026. Em 31/10/2026, por decisão do Gabriel, o repositório passou a falar KM nos documentos vivos e no código; os registros históricos continuam com a KAM. A troca está no [ADR-0030](../../../../docs/adr/0030-km-no-lugar-da-kam.md), ainda Proposto, porque a revisão do IT-CMF, a fonte e três encaixes seguem com o orientador. A seção 5 diz o que fala KM, o que fala KAM e como ler cada um.

## Sumário

1. O IT-CMF em uma página
2. Da KAM ao KM: o que mudou e por quê
3. Os 10 CBBs do KM
4. O recorte do TCC: o que o artefato instrumenta, apoia ou alimenta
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
| CBB (*capability building block*) | Bloco que compõe a capacidade. Cada um tem uma descrição por nível de maturidade | Cada CBB que o artefato instrumenta vira requisito, funcionalidade e métrica. CBB não é funcionalidade de software |
| Categorias | Agrupam os CBBs. No KM são duas: A, construir a capacidade; B, usar a capacidade | — |
| Níveis de maturidade | De 1 (inicial) a 5 (otimizado). O nível da capacidade sai do nível dos blocos | O TCC não mede ganho de nível (seção 8) |
| Práticas, resultados e métricas | O IT-CMF associa práticas de melhoria aos CBBs | Conferir no livro antes de citar |

**O precedente institucional:** Moura et al. (2021), artigo do orientador, avaliou a capacidade BPM (não a KAM) no laboratório de desenvolvimento de software de uma IES. Usou entrevistas semiestruturadas ligadas aos CBBs e atribuiu um nível a cada bloco, com justificativa. A Tabela 2 (p. 329) liga as perguntas aos CBBs, e a Tabela 3 (p. 329–330) dá o nível de cada um. Esse é o molde do diagnóstico do objetivo 1. A tese de doutorado do orientador usa a edição de 2016, que ainda traz a KAM. Não há precedente de KAM a preservar, o que facilita a troca.

## 2. Da KAM ao KM: o que mudou e por quê

Na revisão 18.04 do IT-CMF (2018), o IVI descontinuou a KAM e a substituiu pelo Knowledge Management. Não é renomeação nem renumeração: o mapa foi redesenhado, com blocos fundidos, absorvidos e novos (`kam-e-km.md`, seção 3). O valor do conhecimento passou a estar no uso que as pessoas fazem dele, não no ativo armazenado.

| | KAM (livro de 2016) | KM (revisão 18.04 em diante) |
|---|---|---|
| Definição | Identificar, capturar, perfilar, classificar, armazenar, manter, proteger e explorar os ativos de conhecimento | "The ability to identify, capture, classify, analyse, share, and exploit knowledge to improve organizational performance" |
| Estrutura | 11 CBBs em três categorias (A governança, B estruturas e recursos, C ciclo de vida) | 10 CBBs em duas categorias (A construir a capacidade: habilitadores; B alavancar a capacidade: processos) |
| Ênfase | O ativo e o repositório | O conhecimento em uso |

Saíram "armazenar, manter e proteger"; entraram "analisar e compartilhar". Os objetivos do KM no portal incluem entregar o conhecimento certo à pessoa certa na hora certa, dar acesso ao conhecimento documentado e também ao tácito e contextual, organizar e indexar os ativos e medir como o conhecimento é usado e com que impacto.

**Por que a troca ajuda a tese:**

- Um RAG que responde na hora da dúvida é conhecimento em uso.
- A classe Decisão (A3, o porquê das decisões) é conhecimento contextual, que o KM pede para tornar acessível.
- A classe Autoria (A5) aponta para o conhecimento tácito, que continua com as pessoas; o sistema não o captura.
- O KM separa habilitadores (A) de processos (B), o que distingue o que a ferramenta faz do que a organização precisa fazer.
- O KM A4 conta porque o artefato é uma ferramenta de KM. Não justifique o A4 pelo armazenamento da KAM (C3): isso amplia o escopo trocando o rótulo.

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
| B4 | Knowledge Analysis | Extrair insights do conhecimento existente, inclusive do tácito, para decidir melhor | A síntese que explica uma decisão a partir de evidências de várias classes. Analisa o conteúdo, não o uso |
| B5 | Knowledge Sharing | Mecanismos, como redes de colaboração, para compartilhar conhecimento e reportar insights | O chat com citação |
| B6 | Governance | Alinhar a estratégia de KM à do negócio, garantir a implementação e manter os ativos corretos e atuais | Quem decide e revisa o que se registra; recebe do painel as lacunas |

O nome do B3 é o único que guarda a palavra "ativo". A taxonomia de classes de ativo, constructo do TCC, mora nele, e o acesso que respeita a confidencialidade (permissão por projeto) está na definição dele.

## 4. O recorte do TCC: o que o artefato instrumenta, apoia ou alimenta

Fonte: guia de conceitos, seção 2.3. Um software não implementa CBB. O artefato **instrumenta** (dá meio técnico), **apoia** (contribui em parte) ou serve de **insumo**; os demais CBBs entram como **diagnóstico** ou ficam **fora**.

| CBB (KM) | Relação | O que o artefato faz | Requisitos | Métrica (guia, 6.3, provisória) |
|---|---|---|---|---|
| A4 Ferramentas e tecnologias | Instrumenta | O próprio sistema, que é uma ferramenta de KM: perfis versionados, modelos por papel, embedder local, filtro de segredos, login e papéis, Docker Compose | RF09, RF10, RF11, RF18 | Custo por pergunta, latência, reprodutibilidade, capacidade da ingestão |
| B2 Descoberta e captura | Instrumenta | Inventário, ingestão de código, docs, issues, PRs e commits, sincronização incremental, upload | RF01, RF02, RF03, RF04 | Ativos capturados por classe e repositório; ramos |
| B3 Organização, classificação e acesso | Instrumenta | Taxonomia, metadados (classe, ramo, SHA, autoria), collections, permissão por projeto (está na definição do B3) | RF15, RF01, RF11 | Acurácia da classificação; abstenção no Cruzado; recall e MRR por ativo |
| B4 Análise do conhecimento | Instrumenta **[PADRÃO PROVISÓRIO]** | Especialistas e compositor sintetizam evidências de várias classes numa explicação que apoia decisões | RF07, RF08 | Fidelidade e correção factual nas perguntas de "por quê" com evidência de mais de uma classe |
| B5 Compartilhamento | Instrumenta | Chat com citação, histórico, diagramas, ramo nomeado, abstenção | RF06, RF12, RF14 | Citação válida por resposta; abstenção correta; votos positivos |
| A2 Relacionamentos | Apoia | Autoria pelo handle, "quem sabe sobre X", sugestão de pessoas na abstenção | RF13 | Acerto nas perguntas de autoria |
| B6 Governança (e B1) | Insumo **[PADRÃO PROVISÓRIO]** | Log de consultas, painel de uso, consultas sem resposta (lacunas), votos | RF16, RF17 | Consultas sem resposta por projeto e classe |
| A3 Desenvolvimento de habilidades | Diagnóstico | — | — | Recomendação no texto |
| B1 Estratégia, revisão e metas | Diagnóstico (recebe insumo do painel) | — | — | Recomendação no texto |
| A1 Cultura | Fora | Não se muda com intervenção técnica isolada | — | — |

Os requisitos ao lado do B4, do B6 e da permissão no B3 são a leitura do guia; a coluna "CBB (KM)" de `docs/requisitos/` ainda segue a migração de 31/10 (RF16 e RF17 no B4) e é conferida pela SPEC-052. Até lá, aponte a divergência em vez de escolher.

A divisão entre instrumentado e diagnosticado é, ela mesma, um resultado. Mostra o que um artefato técnico faz por uma capacidade de gestão e o que fica com a organização. A própria literatura do IT-CMF diz que o KM falha quando vira só ferramenta. Esse é o argumento para deixar a cultura de fora e tratar A3 e B1 como diagnóstico.

**Como escrever:** "o artefato instrumenta KM B2, B3, B4, B5 e A4, apoia KM A2 e fornece insumo para KM B6 e B1; KM A3 e B1 são diagnosticados; KM A1 fica fora". Nunca "CBB implementado" nem "seis CBBs implementados".

## 5. A transição no repositório: o que fala KM, o que fala KAM

### 5.1 Linha do tempo

| Data | O que aconteceu | Onde está |
|---|---|---|
| Agosto de 2026 | Enquadramento na KAM (livro de 2016), com o recorte B2, B3, B4, C1, C2, C4 implementados | `docs/contexto/` |
| 28/10/2026 | Correspondência KAM → KM proposta no fichário "Ahead no TCC" | Seção 4 |
| 30/10/2026 | ADR-0030 (Proposto) e skill no KM; o repositório mantinha a KAM até o aceite | SPEC-045 |
| 31/10/2026 | O Gabriel decidiu migrar sem esperar o aceite: documentos vivos e código passam ao KM | SPEC-049, Parte B; "Atualização" do ADR-0030 |
| 31/10/2026 | Guia de consolidação de conceitos: correspondência KAM → KM corrigida, "instrumenta" no lugar de "implementa", classes pelo nome | `docs/memoria/conceitos.md`; conferência na SPEC-052 |

O ADR-0030 continua Proposto: só o Gabriel o marca como Aceito, e o orientador ainda confere a revisão do IT-CMF e a fonte. A tabela de correspondência do ADR precisa ser trocada pela do guia antes do aceite (guia, IC-01). Isso não bloqueia a troca. Se o guia ou o orientador mudar um encaixe, muda a seção 3 de `kam-e-km.md`, a seção 4 deste arquivo e a coluna "CBB (KM)" dos documentos vivos, não a convenção.

### 5.2 Que sistema cada arquivo fala

| Arquivo | Fala | Como ler ou escrever |
|---|---|---|
| `docs/requisitos/`, `docs/memoria/glossario.md`, o roadmap (`docs/specs/README.md`), as specs em `backlog/` e `ativas/`, `docs/specs/template.md`, `AGENTS.md`, `.claude/commands/`, `docs/processo/`, `docs/arquitetura/` | KM | Código com "KM" no texto corrido ("KM B4"); em tabela, cabeçalho "CBB (KM)" e o código sozinho |
| Itens abertos de `docs/memoria/pendencias.md` e `estado.md` | KM | Itens novos escrevem "KM B4". Um item aberto antigo que ainda diga "C4" é KAM: traduza ao tocá-lo |
| Docstrings e comentários de `src/` e `tests/` | KM | "(RF16, KM B4)" |
| Specs em `finalizadas/` e `abandonadas/` | KAM | Registro histórico; não edite. Leia pela tabela de `kam-e-km.md`, seção 3 |
| `docs/contexto/` | KAM | Material de origem; não se edita |
| ADRs anteriores ao 0030 (por exemplo, "análise de uso (C4)" nos ADR-0018, 0026 e 0028) | KAM | Registro de decisão; não edite. Leia pela tabela de `kam-e-km.md`, seção 3 |
| Migrações SQL já aplicadas (`adaptadores/sqlite/migracoes/`) | KAM | Arquivo aplicado; não edite o comentário |
| Itens fechados (`[x]`) das pendências, "Verificação", "Revisão acadêmica" e "Desvios e notas" de entregas passadas, mensagens de commit | KAM | Registro; não reescreva |
| Esta skill | KM | Sempre com o prefixo; a KAM aparece só como origem e em `kam-e-km.md` |

O sistema em execução não fala nenhum dos dois. Levantamento de 31/10/2026: a interface, os gráficos do Admin › Painel, os prompts, as respostas, as tabelas do SQLite e os metadados do Chroma não guardam nem mostram código de CBB. O painel agrupa por classe da taxonomia (`codigo`, `documentacao`, `raciocinio`, `reunioes`, `autoria`), por projeto e por dia. Por isso a troca não pede migração de dados nem reindexação. Uma funcionalidade nova que mostre CBB na tela usa o KM.

### 5.3 Tradução dos códigos da KAM

A tabela lado a lado (KAM → KM, com o escopo no TCC), o recorte antes e depois e a armadilha dos códigos iguais com sentidos diferentes estão em `kam-e-km.md`, seções 3 e 4. Pelo código não dá para saber o sistema: o arquivo decide (tabela 5.2).

### 5.4 Regras de escrita

1. **CBB sempre com o sistema.** No texto corrido, "KM B5". Em tabela, o cabeçalho diz "CBB (KM)" e a célula traz só "B5". Ao citar o histórico, "KAM C2 (KM B3)"; para bloco sem equivalente, "KAM C4 (sem equivalente no KM)".
2. **Classe da taxonomia sempre como classe.** Escreva "classe A3 (Decisão)" nos documentos técnicos e só o nome (Decisão) no texto do TCC (ADR-0015; guia, seção 3.1). Nos documentos vivos, um A1–A5 sozinho é classe da taxonomia, nunca CBB, porque o CBB sempre tem "KM" ao lado ou um cabeçalho que o diga. O golden mantém as categorias `A1`, `A2`, `A3` e `A5`, que são classes.
3. **"Suporte" não se usa mais.** O KM A4 conta porque o artefato inteiro é uma ferramenta de KM; documentação pura fica sem CBB.
4. **Verbo certo.** Instrumenta, apoia, insumo; nunca "implementa".
5. **Não reescreva o histórico.** Para corrigir uma spec finalizada, acrescente uma nota em "Desvios e notas"; o código da KAM fica.
6. **Na tese**, use só o KM. A KAM aparece só na seção que explica a troca de referencial e a continuidade com Moura et al. (2021).

### 5.5 Conferência

Os documentos vivos não têm código da KAM. O comando abaixo só pode achar as linhas que guardam o histórico de propósito: a linha "CBB, códigos da KAM" do glossário e a nota "Até 2026-10-31 a spec usava a KAM" no cabeçalho de uma spec ativa. Qualquer outro acerto é um documento vivo a traduzir:

```sh
grep -rnE '\b(C[1-4])\b|\bSuporte\b|\bKAM (B[1-4]|C[1-4])\b' \
  AGENTS.md docs/requisitos docs/specs/README.md docs/specs/template.md \
  docs/specs/backlog docs/specs/ativas docs/processo docs/arquitetura \
  docs/memoria/glossario.md .claude/commands src/rag_fabrica tests \
  --include='*.md' --include='*.py' | grep -vE 'KAM (C[1-4]|B[1-4]|A[1-3])[^|]*\(KM'
```

O filtro final deixa passar "KAM C2 (KM B3)", a forma de citar o histórico. As pendências e o `estado.md` ficam fora do comando, porque misturam itens abertos e registro.

## 6. Como o RAG agêntico instancia o KM

Esta é a argumentação que liga o rumo do artefato (o RAG agêntico como núcleo, desde 25/10) à lente teórica. Use-a no Cap. 4 e nas revisões. É argumento do autor, ainda não validado pelo orientador.

| Peça do modo agêntico | Lente KM | Por quê |
|---|---|---|
| O sistema inteiro | KM A4 | É uma ferramenta de KM |
| A resposta em linguagem natural, com citação | KM B5 | É o mecanismo de compartilhamento |
| Especialistas por classe da taxonomia (código, documentação, porquê, autoria) | KM B3 e o constructo (classes de ativo) | A divisão dos agentes instancia a taxonomia: cada classe tem quem a leia |
| Especialista do porquê, com a linha do tempo | KM B5, conhecimento contextual | Dá acesso ao porquê das decisões, o diferencial da tese |
| Especialista de autoria e "quem trabalhou na área" | KM A2, apoio | O sistema não captura o tácito; aponta quem o detém |
| Compositor e verificador | KM B4 (provisório) e B5 | Sintetiza evidências de várias classes numa explicação e confere cada afirmação contra os trechos |
| `[n]` contra `[geral]` (ADR-0026) | KM B5, confiabilidade | Separa o conhecimento da Fábrica do conhecimento do modelo |
| Registro de etapas, agentes acionados e consultas | Insumo para KM B6 e B1 (provisório) | Mostra como o conhecimento é usado e onde faltam respostas; não é o KM B4, que analisa o conteúdo |

O enquadramento exato do modo agêntico nos objetivos específicos, e o termo usado no texto, seguem com o orientador.

## 7. A lente de decisão para código e specs

Antes de planejar, implementar ou revisar algo, responda nesta ordem:

1. **Que CBB do KM isto serve?** Ache o RF ou RNF em `docs/requisitos/`, que já traz o KM. Se o código vier de um registro histórico, traduza pela tabela de `kam-e-km.md`, seção 3.
2. **O artefato instrumenta o CBB (A4, B2, B3, B4 provisório, B5) ou o apoia (A2)?** Se for, a entrega precisa de uma métrica que a meça na avaliação, ou de um motivo registrado para não ter.
3. **É insumo (B6 e B1)?** O painel e o log entram como insumo; não construa governança na ferramenta sem pedido do Gabriel.
4. **O CBB é diagnóstico (A3, B1)?** Então o lugar é o texto: diagnóstico e recomendação. Não construa funcionalidade para ele sem pedido do Gabriel. Exemplo: um painel de governança.
5. **O CBB é a cultura (A1)?** Fica fora; vira limitação.
6. **Não serve a nenhum CBB?** Fica fora do escopo até o Gabriel dizer o contrário. Funcionalidade sem CBB não entra na avaliação e consome o prazo.
7. **Serve só ao A4 (plataforma)?** É legítimo, mas não é o centro da tese. Na fase de finalização, perde para o que mede o B5 e a classe Decisão (A3).

## 8. O que afirmar e o que não afirmar

| Pode afirmar | Não afirme |
|---|---|
| O artefato instrumenta KM B2, B3, B4, B5 e A4, apoia KM A2 e fornece insumo para KM B6 e B1 | Que o artefato elevou o nível de maturidade da Fábrica, ou que "implementa" CBBs |
| A caracterização do estado atual, no molde de Moura et al. (2021) | Um nível de maturidade sem o instrumento de diagnóstico aplicado |
| Resultados descritivos da avaliação técnica | Causalidade ou significância estatística: a amostra é pequena |
| Que a captura automatizada tende a pesar a favor do B2 nos níveis altos | Isso, sem antes conferir a descrição dos níveis na revisão adotada |
| Que o IVI descontinuou a KAM na revisão 18.04 e a substituiu pelo KM | Que a KAM "está errada", ou que a troca foi uma renumeração |
| Que a Autoria aponta para quem detém o conhecimento tácito | Que o sistema captura conhecimento tácito |

O diagnóstico dos CBBs KM A3 e B1 (e a recomendação para o B6) ainda não tem instrumento de coleta. O Cap. 3 precisa dizer como ele é feito, seguindo o molde de Moura et al. (2021): perguntas por CBB e nível com justificativa, com os nomes do KM.

## 9. Fontes e pendências

| Fonte | Status |
|---|---|
| Curley, Kenneally e Carcary (2016), *IT Capability Maturity Framework (IT-CMF)*, Van Haren | Livro revisado. Traz a KAM. Sem chave no `.bib`: cadastrar antes de citar |
| Portal do IVI, KM na revisão 18.04 e 18.10 | Literatura cinzenta. Cite a revisão e a data de acesso |
| Thornley e Carcary (2018), white paper do IVI sobre a capacidade KM | Literatura cinzenta. Conferir título e dados no repositório institucional da Maynooth antes de citar |
| Moura et al. (2021), Procedia Computer Science, v. 181 | Chave `moura2021`. Pelo levantamento desta skill, é de BPM, não de KAM; o guia marca a conferência como **[ABERTO]** |

**Pendências com o orientador** (espelhadas em `docs/memoria/pendencias.md`):

- confirmar o KM no lugar da KAM, a revisão do IT-CMF adotada e a aceitação do portal e do white paper como fonte;
- validar os encaixes provisórios da seção 4 (KM B4; KM B6 e B1 como insumo);
- dizer se o laboratório de Moura et al. (2021) é a própria Fábrica (se for, há um diagnóstico publicado);
- definir como o modo agêntico entra nos objetivos específicos.

Enquanto estiverem abertas, siga este arquivo e marque `PENDENTE:` no que depender delas. Elas não bloqueiam o uso do KM no repositório (seção 5.1).
