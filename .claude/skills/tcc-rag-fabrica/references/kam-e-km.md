# KAM e KM: a diferença e o reflexo no projeto

Consolidado em 31/10/2026 e corrigido no mesmo dia pelo guia de conceitos (`docs/memoria/conceitos.md`, seção 2), que prevalece sobre este arquivo. Este arquivo registra por que o TCC trocou a capacidade Knowledge Asset Management (KAM) pela Knowledge Management (KM) do IT-CMF e o que isso muda no repositório, nas specs, na avaliação e no texto. Para o detalhe dos 10 CBBs e a lente de decisão, leia `km-itcmf.md`; para saber que arquivo do repositório fala KM e qual fala KAM, a seção 5 dele.

**Estado em 31/10/2026:** por decisão do Gabriel, o repositório passou ao KM sem esperar o aceite do ADR-0030 (SPEC-049, Parte B). Os documentos vivos e as docstrings usam os códigos do KM; os registros históricos ficam com a KAM. O ADR continua Proposto, e o orientador ainda confere a fonte e a revisão. Ainda em 31/10, o guia de conceitos corrigiu a correspondência que a migração usou (seção 3); os documentos vivos que herdaram os encaixes antigos são conferidos pela SPEC-052.

## 1. O que são

|               | KAM                                                                                                            | KM                                                                                                                           |
| ------------- | -------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| Nome          | Knowledge Asset Management                                                                                     | Knowledge Management                                                                                                         |
| Onde está     | Livro do IT-CMF (Curley, Kenneally e Carcary, 2016)                                                            | Portal do IVI, da revisão 18.04 (2018) em diante; white paper de Thornley e Carcary (2018)                                   |
| Tipo de fonte | Livro revisado                                                                                                 | Literatura cinzenta; precisa do aval do orientador                                                                           |
| Definição     | Identificar, capturar, perfilar, classificar, armazenar, manter, proteger e explorar os ativos de conhecimento | Identificar, capturar, classificar, analisar, compartilhar e explorar conhecimento para melhorar o desempenho organizacional |
| Ênfase        | O ativo e o repositório onde ele fica                                                                          | O conhecimento em uso pelas pessoas                                                                                          |
| Estrutura     | 11 CBBs em três categorias (A, B, C)                                                                           | 10 CBBs em duas categorias: A, construir a capacidade; B, usar a capacidade                                                  |
| Situação      | Descontinuada na revisão 18.04                                                                                   | Vigente                                                                                                                      |

**O que mudou na definição:** saíram "perfilar", "armazenar", "manter" e "proteger"; entraram "analisar" e "compartilhar".

**Por que o IVI mudou:** o valor do conhecimento está no uso que as pessoas fazem dele, não no ativo guardado.

## 2. Por que o TCC trocou

- **Versão vigente.** O IVI descontinuou a KAM na revisão 18.04 (2018) e a substituiu pelo KM. A banca pode perguntar por que usar uma versão descontinuada.
- **Habilitadores separados de processos.** O KM separa a categoria A (construir a capacidade: habilitadores organizacionais) da B (alavancar a capacidade: processos). Isso distingue melhor o que a ferramenta faz do que a organização precisa fazer.
- **A ênfase vai na direção do artefato.** Um RAG que responde na hora da dúvida é conhecimento em uso.
- **O diferencial ganha apoio.** O KM pede acesso ao conhecimento documentado e também ao tácito e contextual:
  - a classe Decisão (A3, o porquê das decisões) é conhecimento contextual;
  - a classe Autoria (A5) aponta para o conhecimento tácito, que continua com as pessoas; o sistema não o captura.
- **O KM A4 conta porque o artefato é uma ferramenta de KM.** Não escreva que "o armazenamento (KAM C3) passa a contar pelo A4": isso amplia o escopo só trocando o rótulo (guia, IC-02).
- **Não há precedente de KAM a preservar.** Pelo levantamento da skill, Moura et al. (2021) avaliou a capacidade BPM; o guia ainda marca a conferência como **[ABERTO]** (seção 4), e a SPEC-052 a confere. A tese do orientador usa a edição de 2016 como referência do framework, não como avaliação da KAM.

A KAM não está errada. Ela é a origem do KM e aparece no texto como tal.

## 3. Os blocos, lado a lado

A troca **não é uma renumeração**. As categorias mudaram de lógica: na KAM, A era governança, B estruturas e recursos e C ciclo de vida; no KM, A é construir a capacidade (habilitadores) e B é alavancá-la (processos), e a categoria C deixou de existir. A analogia certa: **o mapa foi redesenhado; algumas ruas se fundiram, outras sumiram e surgiram ruas novas.** Não use a analogia de "duas edições do mesmo mapa, em que a rua fica e o número muda".

A tabela abaixo compara **definições**, não funcionalidades, e só serve para explicar a troca (guia, seção 2.2). Onde cada funcionalidade do artefato entra é outra tabela: `km-itcmf.md`, seção 4.

| KAM (rev. 16) | KM (rev. 18.x) | Relação |
| --- | --- | --- |
| A1 Estratégia de KAM | B1 Estratégia, revisão e metas | Direta |
| A2 Papéis e competências | A3 Desenvolvimento de habilidades + A2 Relacionamentos (papéis) | Dividida |
| A3 Medição do impacto de valor | B6 Governança + B1 (revisão) | Parcial; o KM não tem CBB de medição de valor |
| B1 Cultura do conhecimento | A1 Cultura | Direta |
| B2 Métodos habilitadores (ferramentas e técnicas) | A4 Ferramentas e tecnologias | Direta |
| B3 Repositório de ativos | B3 Organização, classificação e acesso | Direta (fundida com C2) |
| B4 Registro de especialistas | A2 Relacionamentos (+ B2, pessoas como fonte) | Parcial |
| C1 Identificação e captura | B2 Descoberta e captura | Direta |
| C2 Perfilamento e classificação | B3 Organização, classificação e acesso | Direta (fundida com B3) |
| C3 Gestão do armazenamento (políticas de mídia) | Sem equivalente direto (aproxima-se de B3 e B6) | Absorvida |
| C4 Analytics de uso | Sem equivalente direto (aproxima-se de B6 e B1) | Absorvida |
| — | B4 Análise do conhecimento | Novo no KM |
| — | B5 Compartilhamento | Novo no KM (parte do antigo B2) |

**Erros da versão anterior desta skill, que não podem voltar** (guia, IC-01 e IC-07):

- KAM B2 → KM B5. O certo é A4; o B5 é onde a *funcionalidade* do chat se encaixa, o que é a outra tabela.
- KAM C3 → KM A4.
- KAM C4 → KM B4. O KM B4 analisa o **conteúdo** do conhecimento, não o **uso** dos ativos.
- KAM A2 → só KM A3.
- "Suporte" virou KM A4 por troca de rótulo. O A4 conta porque o artefato é ferramenta de KM.

**Recorte antes e depois.** Na KAM, o recorte de agosto dizia "B2, B3, B4, C1, C2 e C4 implementados; A1, A2 e A3 diagnosticados; B1 e C3 fora" (registro histórico). No KM, pelo guia (seção 2.3): o artefato instrumenta A4, B2, B3, B4 (provisório) e B5, apoia A2 e dá insumo para B6 e B1 (provisório); A3 e B1 são diagnóstico; A1 fica fora. Não compare as contagens: os dois recortes não se correspondem bloco a bloco.

**Encaixes que mudaram com o guia:**

1. **Permissão por projeto → KM B3.** Está na definição do B3 (acesso que respeita confidencialidade e direitos); não é mais "a conferir".
2. **Autoria → KM A2, apoio.** Apontar quem sabe apoia os relacionamentos; não instrumenta o bloco inteiro.
3. **KM B4, provisório.** É a síntese que especialistas e compositor fazem de evidências de várias classes. Log, painel de uso, lacunas e votos saem do B4 e viram insumo para KM B6 e B1. Hoje há três definições de B4 no repositório (ADR-0030: analytics de uso; SPEC-012: acionamento do especialista do porquê; IVI: análise do conhecimento); vale a do guia, e a SPEC-052 aponta as outras.

## 4. Armadilha: códigos iguais com sentidos diferentes

Os dois sistemas reaproveitam letras. Pelo código não dá para saber qual é o sistema.

| Código | Na KAM                         | No KM                             |
| ------ | ------------------------------ | --------------------------------- |
| A1     | Estratégia                     | Cultura                           |
| A2     | Papéis e competências          | Relacionamentos                   |
| A3     | Medição de impacto de valor    | Desenvolvimento de habilidades    |
| B1     | Cultura                        | Estratégia                        |
| B2     | Métodos habilitadores (ferramentas e técnicas) | Descoberta e captura (a ingestão) |
| B4     | Registro de especialistas      | Análise do conhecimento           |

A taxonomia de classes de ativo (A1–A5) também colide com os dois sistemas. Por isso, no texto do TCC, as classes aparecem pelo nome: Código, Documentação, Decisão, Processo, Autoria.

**Regras:**

- Em toda saída nova, escreva o sistema junto do código: "KM B5". Ao citar o histórico, "KAM C2 (KM B3)"; para um bloco sem equivalente, "KAM C4 (sem equivalente no KM)". Nunca escreva o código sozinho no texto corrido; em tabela, o cabeçalho "CBB (KM)" basta.
- Para a taxonomia, escreva "classe A3 (Decisão)" nos documentos técnicos e só o nome da classe no texto do TCC. Nos documentos vivos, um A1–A5 sozinho é classe, nunca CBB.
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

**Na avaliação (SPECs 012 e 031):** as métricas por CBB do guia (seção 6.3) são **[PADRÃO PROVISÓRIO]** e pedem o realinhamento da SPEC-012. A coluna "KAM" só serve para ler as specs finalizadas.

| CBB (KM) | Métrica (guia, 6.3) | Rótulo antigo na KAM |
| --- | --- | --- |
| B2 | Ativos capturados por classe e repositório; ramos | C1 |
| B3 | Acurácia da classificação (amostra manual); abstenção no Cruzado; recall e MRR por ativo | C2, B3 |
| B4 (provisório) | Fidelidade e correção factual, em especial nas perguntas de "por quê" com evidência de mais de uma classe | — (o B4 não é o antigo C4) |
| B5 | Citação válida por resposta; abstenção correta; taxa de votos positivos | B2 |
| A2 (apoio) | Acerto nas perguntas de autoria | B4 |
| A4 | Custo por pergunta, latência, reprodutibilidade, capacidade da ingestão | "Suporte" |
| B6 e B1 (insumo) | Consultas sem resposta por projeto e classe (lacunas) | C4 |

**No RAG agêntico:** o KM dá a leitura teórica do núcleo (argumento do autor, a validar com o orientador).

| Peça | KM |
| --- | --- |
| O sistema inteiro | A4: é uma ferramenta de KM |
| Resposta com citação | B5, compartilhamento |
| Especialistas por classe | B3: a divisão instancia a taxonomia |
| Especialista do porquê | Acesso ao conhecimento contextual (classe Decisão) |
| Autoria e "quem trabalhou na área" | A2, apoio: aponta para o conhecimento tácito |
| Compositor e verificador | B4 (provisório): síntese de evidências de várias classes; B5 |
| Registro de etapas e consultas | Insumo para B6 e B1 |

## 6. Como isso se reflete no texto

| Parte                     | Mudança                                                                                                                                                  |
| ------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Título                    | "... uma abordagem baseada na capacidade Knowledge Management do IT-CMF"                                                                                 |
| Pergunta e objetivo geral | Trocar "Knowledge Asset Management" por "Knowledge Management do IT-CMF"                                                                                 |
| Objetivos específicos     | 1 ("à luz dos CBBs do KM"), 2 ("derivar os requisitos dos CBBs do KM") e 6 ("lacunas de KM")                                                             |
| Introdução                | Uma frase: "o KM, que substituiu a KAM, descontinuada na revisão 18.04"                                                                                 |
| §2.5                      | Ver o parágrafo de transição abaixo                                                                                                                      |
| Escopo e limitações       | Usar a crítica de que o KM falha quando vira só ferramenta para justificar a cultura (KM A1) fora, A3 e B1 como diagnóstico e B6 como destino do insumo |
| Cap. 3 ou 4               | Tabela CBB do KM → requisito → funcionalidade → métrica, com uma coluna discreta "na KAM"                                                                |
| Diagnóstico (objetivo 1)  | Molde de Moura et al. (2021): perguntas por CBB e nível com justificativa, com os nomes do KM                                                            |
| `.bib`                    | Cadastrar Curley, Kenneally e Carcary (2016), o portal do IVI (revisão e data de acesso) e Thornley e Carcary (2018), conferindo título e dados na fonte |

**Parágrafo de transição da §2.5:**

1. Apresenta o IT-CMF e a KAM pelo livro de 2016.
2. Mostra a troca pelo KM em 2018 e os dois motivos: a KAM foi descontinuada pelo IVI na revisão 18.04, e o KM separa habilitadores (A) de processos (B), o que distingue o que a ferramenta faz do que a organização precisa fazer.
3. Fecha ligando ao artefato: um RAG responde na hora da dúvida.

**Resposta para a banca, "por que não a KAM do livro?"** O KM é a versão vigente, a mudança vai na direção do artefato, e a KAM aparece como origem.

## 7. O que não afirmar

- Que a KAM está errada ou obsoleta sem contexto: ela é a origem do KM.
- Que o artefato elevou o nível de maturidade da Fábrica, em qualquer dos dois sistemas.
- Descrições de nível de maturidade do KM sem conferir no portal, na revisão adotada.
- Os encaixes provisórios (KM B4, KM B6 e B1 como insumo) como definitivos.
- Que o artefato "implementa" um CBB, ou "seis CBBs implementados": use instrumenta, apoia ou dá insumo.
- Que o sistema "captura conhecimento tácito": a Autoria aponta para ele.

## 8. Pendências

- [ ] **Com o orientador:** confirmar o KM, a revisão adotada (18.04 ou 18.10; padrão provisório, 18.x) e a aceitação do portal e do white paper como fonte.
- [ ] **Com o Gabriel:** fechar a definição de KM B4 (guia, IC-05) e se log, painel e votos são insumo de KM B6 e B1.
- [ ] **Com o Gabriel:** conferir qual capacidade e revisão Moura et al. (2021) usou (guia, seção 4; esta skill diz BPM).
- [ ] **Com o Gabriel:** marcar o ADR-0030 como Aceito, com a tabela corrigida da seção 3 (guia, IC-01, IC-02, IC-08 e IC-13).
- [x] **Troca dos códigos nos documentos vivos** (requisitos, glossário, roadmap, specs do backlog e ativas, template, commands, `AGENTS.md`, docstrings): feita em 31/10/2026, na SPEC-049, por decisão do Gabriel, sem esperar o aceite. Os encaixes que ela usou (KAM B2 → KM B5, C3 → A4, C4 → B4) foram corrigidos pelo guia; a SPEC-052 confere os documentos.
- [ ] **Se o guia ou o orientador mudar um encaixe:** mudar a seção 3 deste arquivo, a seção 4 de `km-itcmf.md` e a coluna "CBB (KM)" dos documentos vivos.
