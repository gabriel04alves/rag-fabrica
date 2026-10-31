# KAM e KM: a diferença e o reflexo no projeto

Consolidado em 31/10/2026. Este arquivo registra por que o TCC trocou a capacidade Knowledge Asset Management (KAM) pela Knowledge Management (KM) do IT-CMF e o que isso muda no repositório, nas specs, na avaliação e no texto. Para o detalhe dos 10 CBBs e a lente de decisão, leia `km-itcmf.md`; para saber que arquivo do repositório fala KM e qual fala KAM, a seção 5 dele.

**Estado em 31/10/2026:** por decisão do Gabriel, o repositório passou ao KM sem esperar o aceite do ADR-0030 (SPEC-049, Parte B). Os documentos vivos e as docstrings usam os códigos do KM; os registros históricos ficam com a KAM. O ADR continua Proposto, e o orientador ainda confere a fonte e os encaixes ⚠️.

## 1. O que são

|               | KAM                                                                                                            | KM                                                                                                                           |
| ------------- | -------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| Nome          | Knowledge Asset Management                                                                                     | Knowledge Management                                                                                                         |
| Onde está     | Livro do IT-CMF (Curley, Kenneally e Carcary, 2016)                                                            | Portal do IVI, da revisão 18.04 (2018) em diante; white paper de Thornley e Carcary (2018)                                   |
| Tipo de fonte | Livro revisado                                                                                                 | Literatura cinzenta; precisa do aval do orientador                                                                           |
| Definição     | Identificar, capturar, perfilar, classificar, armazenar, manter, proteger e explorar os ativos de conhecimento | Identificar, capturar, classificar, analisar, compartilhar e explorar conhecimento para melhorar o desempenho organizacional |
| Ênfase        | O ativo e o repositório onde ele fica                                                                          | O conhecimento em uso pelas pessoas                                                                                          |
| Estrutura     | 11 CBBs em três categorias (A, B, C)                                                                           | 10 CBBs em duas categorias: A, construir a capacidade; B, usar a capacidade                                                  |
| Situação      | Substituída na revisão 18.04                                                                                   | Vigente                                                                                                                      |

**O que mudou na definição:** saíram "perfilar", "armazenar", "manter" e "proteger"; entraram "analisar" e "compartilhar".

**Por que o IVI mudou:** o valor do conhecimento está no uso que as pessoas fazem dele, não no ativo guardado.

## 2. Por que o TCC trocou

- **Versão vigente.** A KAM foi substituída em 2018. A banca pode perguntar por que usar uma versão substituída.
- **A ênfase vai na direção do artefato.** Um RAG que responde na hora da dúvida é conhecimento em uso.
- **O diferencial ganha apoio.** O KM pede acesso ao conhecimento documentado e também ao tácito e contextual:
  - a classe A3 (o porquê das decisões) é conhecimento contextual;
  - a classe A5 (autoria) aponta para o conhecimento tácito.
- **O recorte melhora.** O armazenamento, que ficava fora na KAM (C3), entra no KM pelo A4 (ferramentas e tecnologias). Só a cultura fica de fora.
- **Não há precedente de KAM a preservar.** Moura et al. (2021) avaliou a capacidade BPM. A tese do orientador usa a edição de 2016 como referência do framework, não como avaliação da KAM.

A KAM não está errada. Ela é a origem do KM e aparece no texto como tal.

## 3. Os blocos, lado a lado

| KAM     | Nome na KAM                  | KM    | Nome no KM                          | Escopo no TCC           |
| ------- | ---------------------------- | ----- | ----------------------------------- | ----------------------- |
| A1      | Estratégia de KAM            | B1    | Estratégia, revisão e metas         | Diagnóstico             |
| A2      | Papéis e competências        | A3    | Desenvolvimento de habilidades      | Diagnóstico             |
| A3      | Medição de impacto de valor  | B6 ⚠️ | Governança                          | Diagnóstico             |
| B1      | Cultura de conhecimento      | A1    | Cultura                             | Fora                    |
| B2      | Métodos habilitadores        | B5    | Compartilhamento                    | Implementado            |
| B3      | Repositório de ativos        | B3    | Organização, classificação e acesso | Implementado            |
| B4      | Registro de especialistas    | A2 ⚠️ | Relacionamentos                     | Implementado            |
| C1      | Identificação e captura      | B2    | Descoberta e captura                | Implementado            |
| C2      | Perfilamento e classificação | B3    | Organização, classificação e acesso | Implementado            |
| C3      | Gestão do armazenamento      | A4    | Ferramentas e tecnologias           | Implementado (era fora) |
| C4      | Analytics de uso             | B4 ⚠️ | Análise do conhecimento             | Implementado            |
| Suporte | Sem CBB (plataforma)         | A4    | Ferramentas e tecnologias           | Implementado            |
| Suporte | Sem CBB (só documentação)    | —     | Sem CBB; a entrega cita o objetivo  | —                       |
| Avaliação | Marca das specs do método  | Avaliação | Igual                           | —                       |

⚠️ = encaixe a conferir com o orientador.

**Recorte antes e depois:**

|                | KAM                        | KM                         |
| -------------- | -------------------------- | -------------------------- |
| Implementados  | B2, B3, B4, C1, C2, C4 (6) | A2, A4, B2, B3, B4, B5 (6) |
| Diagnosticados | A1, A2, A3 (3)             | A3, B1, B6 (3)             |
| Fora           | B1, C3 (2)                 | A1 (1)                     |

**Os encaixes a conferir:**

1. **Registro de especialistas → A2 (Relacionamentos).** Também caberia no B5, porque apontar quem sabe é uma forma de compartilhar.
2. **Analytics de uso → B4 (Análise).** O portal descreve o B4 como extrair insights para decidir. Isso cabe no painel de uso e também na síntese dos especialistas e do compositor. Medir uso e impacto aparece nos objetivos do KM e pode pertencer ao B6.
3. **Permissão por projeto → também B3.** O B3 do KM inclui "respeitar confidencialidade e direitos de acesso". O RF11 fica no A4 (login e papéis), e a permissão por projeto (ADR-0016) conta também para o B3.

## 4. Armadilha: códigos iguais com sentidos diferentes

Os dois sistemas reaproveitam letras. Pelo código não dá para saber qual é o sistema.

| Código | Na KAM                         | No KM                             |
| ------ | ------------------------------ | --------------------------------- |
| A1     | Estratégia                     | Cultura                           |
| A2     | Papéis e competências          | Relacionamentos                   |
| A3     | Medição de impacto de valor    | Desenvolvimento de habilidades    |
| B1     | Cultura                        | Estratégia                        |
| B2     | Métodos habilitadores (o chat) | Descoberta e captura (a ingestão) |
| B4     | Registro de especialistas      | Análise do conhecimento           |

A taxonomia de ativos (classes A1–A5) também colide com os dois sistemas.

**Regras:**

- Em toda saída nova, escreva o sistema junto do código: "KM B5". Ao citar o histórico, "KAM C4 (KM B4)". Nunca escreva o código sozinho no texto corrido; em tabela, o cabeçalho "CBB (KM)" basta.
- Para a taxonomia, escreva sempre "classe A3". Nos documentos vivos, um A1–A5 sozinho é classe, nunca CBB.
- Desde 31/10/2026, o arquivo decide o sistema: documentos vivos e código falam KM; specs finalizadas e abandonadas, `docs/contexto/`, ADRs anteriores ao 0030 e migrações aplicadas falam KAM (`km-itcmf.md`, seção 5.2).
- "Suporte" não se usa mais: plataforma é KM A4; entrega só de documentação fica sem CBB.

## 5. Como isso se reflete no projeto

| Onde | Situação em 31/10/2026 | O que fazer daqui em diante |
| --- | --- | --- |
| Código (`src/`, `tests/`) | As docstrings e os comentários usam o KM ("(RF16, KM B4)"). Nenhuma lógica depende do CBB | Docstring nova cita o KM. As migrações SQL já aplicadas mantêm o comentário da KAM |
| Sistema em execução | A interface, os gráficos do painel, os prompts, as respostas, o SQLite e os metadados do Chroma não guardam nem mostram CBB (levantamento de 31/10) | Nada a migrar nem reindexar. Funcionalidade nova que mostre CBB usa o KM |
| `docs/requisitos/` | Coluna "CBB (KM)" | Manter no KM |
| Specs do backlog e ativas, template | Campo "CBBs (KM)" | Specs novas nascem no KM. Nas finalizadas e abandonadas, a KAM fica como registro |
| Roadmap (`docs/specs/README.md`) | Coluna "CBBs (KM)" em todas as linhas, inclusive as concluídas | Manter no KM |
| `pendencias.md`, `estado.md` | Itens novos no KM; itens fechados e registros de sessão ficam como estão | Ao tocar um item aberto antigo com código da KAM, traduza |
| Glossário | Define os dois sistemas, a correspondência e a convenção | Feito na SPEC-045 e ajustado na SPEC-049 |
| ADR-0030 | Proposto, com a seção "Atualização (2026-10-31)" que registra a migração | O Gabriel marca como Aceito depois do aval do orientador |
| `AGENTS.md`, commands, `docs/processo/` | Falam KM | Manter |
| Skill | Fala KM; a KAM só como origem | Depois de mexer em documento vivo, rodar a conferência de `km-itcmf.md`, seção 5.5 |
| Índice, perfil, modelos | Não dependem do CBB | A troca não afeta a rodada de avaliação nem o índice congelado |

**Na avaliação (SPECs 012 e 031):** as métricas não mudam; muda o rótulo de cada uma.

| Métrica                                                      | KAM     | KM                                                                      |
| ------------------------------------------------------------ | ------- | ----------------------------------------------------------------------- |
| Ativos capturados por classe e por repositório               | C1      | B2                                                                      |
| Acurácia da classificação, Cruzado e recall do HNSW          | C2, B3  | B3                                                                      |
| Cobertura de proveniência e acerto nas perguntas de autoria  | B4      | A2                                                                      |
| Classes recuperadas e agentes acionados por categoria; votos | C4      | B4                                                                      |
| Recall@k, MRR, fidelidade, correção factual e abstenção      | B2      | B5                                                                      |
| Custo por pergunta, latência e reprodutibilidade             | Suporte | A4, nova linha na tabela CBB → métrica, sem spec nova (sai da SPEC-031) |

**No RAG agêntico:** o KM dá a leitura teórica do núcleo.

| Peça                               | KM                                  |
| ---------------------------------- | ----------------------------------- |
| Resposta com citação               | B5, compartilhamento                |
| Especialistas por classe           | B3: a divisão instancia a taxonomia |
| Especialista do porquê             | Acesso ao conhecimento contextual   |
| Autoria e "quem trabalhou na área" | A2: conhecimento tácito             |
| Compositor e verificador           | B4 e B5                             |
| Registro de etapas                 | B4                                  |

Esse enquadramento é argumento do autor; a validação fica com o orientador.

## 6. Como isso se reflete no texto

| Parte                     | Mudança                                                                                                                                                  |
| ------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Título                    | "... uma abordagem baseada na capacidade Knowledge Management do IT-CMF"                                                                                 |
| Pergunta e objetivo geral | Trocar "Knowledge Asset Management" por "Knowledge Management do IT-CMF"                                                                                 |
| Objetivos específicos     | 1 ("à luz dos CBBs do KM"), 2 ("derivar os requisitos dos CBBs do KM") e 6 ("lacunas de KM")                                                             |
| Introdução                | Uma frase: "o KM, que substituiu a KAM na revisão 18.04"                                                                                                 |
| §2.5                      | Ver o parágrafo de transição abaixo                                                                                                                      |
| Escopo e limitações       | Usar a crítica de que o KM falha quando vira só ferramenta para justificar a cultura (KM A1) fora e A3, B1 e B6 como diagnóstico                         |
| Cap. 3 ou 4               | Tabela CBB do KM → requisito → funcionalidade → métrica, com uma coluna discreta "na KAM"                                                                |
| Diagnóstico (objetivo 1)  | Molde de Moura et al. (2021): perguntas por CBB e nível com justificativa, com os nomes do KM                                                            |
| `.bib`                    | Cadastrar Curley, Kenneally e Carcary (2016), o portal do IVI (revisão e data de acesso) e Thornley e Carcary (2018), conferindo título e dados na fonte |

**Parágrafo de transição da §2.5:**

1. Apresenta o IT-CMF e a KAM pelo livro de 2016.
2. Mostra a troca pelo KM em 2018 e o motivo: o conhecimento em uso.
3. Fecha ligando ao artefato: um RAG responde na hora da dúvida.

**Resposta para a banca, "por que não a KAM do livro?"** O KM é a versão vigente, a mudança vai na direção do artefato, e a KAM aparece como origem.

## 7. O que não afirmar

- Que a KAM está errada ou obsoleta sem contexto: ela é a origem do KM.
- Que o artefato elevou o nível de maturidade da Fábrica, em qualquer dos dois sistemas.
- Descrições de nível de maturidade do KM sem conferir no portal, na revisão adotada.
- Os encaixes ⚠️ como definitivos.

## 8. Pendências

- [ ] **Com o orientador:** confirmar o KM, a revisão adotada (18.04 ou 18.10) e a aceitação do portal e do white paper como fonte.
- [ ] **Com o orientador:** validar os três encaixes ⚠️ e a permissão por projeto no B3.
- [ ] **Com o Gabriel:** marcar o ADR-0030 como Aceito depois do aval.
- [x] **Troca dos códigos nos documentos vivos** (requisitos, glossário, roadmap, specs do backlog e ativas, template, commands, `AGENTS.md`, docstrings): feita em 31/10/2026, na SPEC-049, por decisão do Gabriel, sem esperar o aceite.
- [ ] **Se o orientador mudar um encaixe ⚠️:** mudar a seção 3 deste arquivo, a seção 4 de `km-itcmf.md` e a coluna "CBB (KM)" dos documentos vivos.
