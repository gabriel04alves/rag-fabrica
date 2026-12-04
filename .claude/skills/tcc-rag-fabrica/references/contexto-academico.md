# Contexto acadêmico

Consolidado em 30/10/2026. O enquadramento vem da orientação de agosto de 2026 (KAM, taxonomia, objetivos), atualizado em outubro com dois ajustes:

- o KM no lugar da KAM;
- o RAG agêntico como núcleo do artefato.

A proposta submetida em junho de 2026 ("Sistema de Recuperação Semântica para Suporte à Memória Organizacional da Fábrica de Software do IFC Araquari") usa o enquadramento anterior, sem IT-CMF nem taxonomia, e com Django REST. Não a use como fonte de requisitos.

## Sumário

1. Identificação e prazos
2. Título, pergunta e objetivos
3. Método: DSR
4. Fundamentação
5. A lente da memória organizacional
6. KM e os CBBs
7. Taxonomia de ativos A1–A5
8. Levantamento dos repositórios
9. Como falar dos resultados

## 1. Identificação e prazos

| Item | Valor |
|---|---|
| Autor | Gabriel Alves |
| Curso | Bacharelado em Sistemas de Informação, IFC Campus Araquari |
| Orientador | Prof. Fábio Longo de Moura, primeiro autor de Moura et al. (2021) |
| Objeto empírico | Fábrica de Software do IFC Araquari, com equipes de bolsistas que se renovam |
| Marco Avaliação | Por volta de 05/12/2026 (era 08/11), a confirmar com o orientador |
| Texto final | Com o orientador em meados de novembro: o regimento exige a versão final 15 dias antes da apresentação |
| Defesa | Dezembro de 2026. Gabriel aceita concluir até fevereiro de 2027, e o orientador ofereceu apoio nas férias. O calendário (antes da parada de dezembro, nas férias ou no 2027.1) está pendente com o orientador |
| Metas do autor | Nota de 90% ou mais; um trabalho relevante e bem elaborado, que sintetize conceitos sem precisar ser inovador |

## 2. Título, pergunta e objetivos

Textos da orientação de agosto com a troca da KAM pelo KM. A troca é decisão do autor; a redação final é validada com o orientador.

**Título de trabalho:** Gestão de ativos de conhecimento técnico em projetos de software por meio de RAG: uma abordagem baseada na capacidade Knowledge Management do IT-CMF.

**Pergunta de pesquisa:** Como uma solução baseada em RAG, orientada pelas práticas de Knowledge Management do IT-CMF, pode apoiar a gestão e a recuperação dos ativos de conhecimento técnico dos projetos da Fábrica de Software do IFC e contribuir para a continuidade desses projetos diante da rotatividade de seus membros?

**Objetivo geral:** Desenvolver e avaliar uma solução baseada em RAG, orientada pela capacidade Knowledge Management do IT-CMF, para apoiar a gestão, a recuperação e o uso dos ativos de conhecimento técnico dos projetos da Fábrica de Software do IFC, contribuindo para a inserção de novos membros e para a continuidade do desenvolvimento.

**Objetivos específicos** (esboço de 29/08/2026 com o KM; a validar com o orientador):

1. Caracterizar o estado atual da gestão de ativos de conhecimento técnico da Fábrica de Software do IFC Araquari à luz dos *capability building blocks* da capacidade crítica Knowledge Management do IT-CMF;
2. Derivar, a partir dos CBBs selecionados do KM, os requisitos de projeto do artefato, estabelecendo rastreabilidade entre cada requisito e o bloco correspondente;
3. Implementar o fluxo de identificação, captura, perfilamento e classificação dos ativos de conhecimento técnico, com segregação de contextos por projeto;
4. Desenvolver o mecanismo de recuperação e exploração dos ativos em linguagem natural, com citação de fontes, indicação de proveniência e registro analítico de uso;
5. Avaliar o artefato em duas dimensões: fidelidade técnica da recuperação, via RAGAS, e utilidade percebida junto aos membros da Fábrica quanto aos CBBs endereçados;
6. Sistematizar as lacunas de KM não cobertas pelo artefato como recomendações de evolução da capacidade para a organização.

Os objetivos precisam estar fechados antes do Cap. 4: resultado sem objetivo correspondente é penalizado na rubrica (item VI). Três pontos dependem do orientador:

- **Objetivo 5:** depende da avaliação com bolsistas (CEP). Se ela sair, uma versão possível é "Avaliar tecnicamente o artefato quanto à recuperação, à fidelidade e à correção das respostas, por meio de um golden dataset e do RAGAS, e descrever as métricas por CBB". É uma proposta, não um texto validado.
- **Objetivo 4:** pode mencionar o modo agêntico ou não. O enquadramento segue com o orientador.
- **Objetivo 6:** o painel não guarda o texto das perguntas sem resposta, e a forma de analisar as lacunas está pendente.

| Objetivo | Onde se realiza | Estado em 30/10 |
|---|---|---|
| 1 | Inventário da organização (KM B2) e diagnóstico dos CBBs A3, B1 e B6 do KM | Inventário pronto; o diagnóstico ainda não tem instrumento |
| 2 | Rastreabilidade em `docs/requisitos/` e `references/requisitos.md` | Feito no repositório; falta a tabela no texto |
| 3 | Ingestão, classificação, segredos, upload e permissão por projeto (KM B2, B3) | Feito |
| 4 | Chat agêntico, citação, autoria, abstenção, registro e painel (KM B5, A2, B4) | Feito; passos manuais adiados |
| 5 | `references/avaliacao.md` | Não iniciado; o golden está no caminho crítico |
| 6 | Texto, alimentado pelo painel e pelas consultas sem resposta | Não iniciado |

## 3. Método: DSR

O ciclo segue as seis etapas de Peffers et al. (2007):

| Etapa | No TCC |
|---|---|
| 1. Problema e motivação | Perda de conhecimento com a rotatividade e curva íngreme para entrar em projetos legados (Cap. 1) |
| 2. Objetivos da solução | Requisitos derivados dos CBBs do KM: 19 RF e 10 RNF |
| 3. Projeto e desenvolvimento | O artefato descrito em `arquitetura.md`, construído em specs com o Claude Code (SDD) |
| 4. Demonstração | Ingestão dos dois projetos do golden (Painel e Fabroku) e uso pelo chat na versão de teste em 12 projetos |
| 5. Avaliação | Golden com RAGAS, métricas sem juiz e métricas descritivas por CBB |
| 6. Comunicação | Texto e defesa |

O artefato tem uma iteração de construção já registrada. O roteamento por tipo de fonte deu lugar ao modo multiagente, que virou o núcleo em 25/10. As melhorias que vierem depois da rodada entram como nova iteração da DSR, não como mudança no artefato avaliado.

**Contribuições**, na tipologia de March e Smith (1995):

- **Constructo:** a taxonomia de ativos de conhecimento técnico A1–A5;
- **Método:** o rastreio CBB do KM → requisito → funcionalidade → métrica, replicável em outro laboratório ou organização;
- **Instanciação:** o RAG agêntico, que demonstra o método.

O método é o que justifica o TCC. Uma instanciação envelhece rápido; o método continua válido com os agentes de código que vierem. A taxonomia A1–A5 é constructo do autor; March e Smith (1995) fornecem a tipologia de artefatos, não a taxonomia.

## 4. Fundamentação

| Camada | Referências | Papel no trabalho |
|---|---|---|
| Memória organizacional | Walsh e Ungson (1991); Stein e Zwass (1995) | O sistema como OMIS (sistema de informação de memória organizacional) |
| Conhecimento tácito e explícito | Nonaka (1994) | Base epistemológica: ciclo SECI |
| Capacidade de gestão | IT-CMF (Curley, Kenneally e Carcary, 2016); capacidade KM (portal do IVI; Thornley e Carcary, 2018) | Base prescritiva: os CBBs do KM viram requisitos. Ver `km-itcmf.md` |
| Precedente institucional | Moura et al. (2021), Procedia Computer Science, v. 181; tese de doutorado do orientador | Moura et al. aplicaram a capacidade BPM do IT-CMF no laboratório de desenvolvimento de software de uma IES. Este TCC estende a linha do orientador para o KM |
| Método | Peffers et al. (2007); March e Smith (1995); Hevner et al. (2004); Gregor e Hevner (2013) | DSR, tipos de artefato e posicionamento da contribuição |
| Técnica | Lewis et al. (2020); Gao et al. (2024); Es et al. (2024); Li et al. (2025) | RAG, panorama de RAG, RAGAS e mitigação de alucinação |
| Contexto | Mota et al. (2014); Romanha, Junior e Luche (2019); Silva et al. (2024) | A Fábrica do IFC Araquari, fábricas de software em IES e IA generativa no ensino |

Harness engineering entra só como seção estreita de delimitação, de 2 a 3 páginas, no Cap. 2. As fontes são preprints e blogs, o que pesa contra o critério de fundamentação (peso 2,00 na rubrica). Usar depende do aval do orientador, como o portal do IVI.

A justificativa de desempenho do modo agêntico vem da literatura, não de experimento próprio (SPEC-037 abandonada). A SPEC-047 levanta as referências candidatas, marcadas "a conferir". Nenhuma pode ser inventada.

## 5. A lente da memória organizacional

Use esta lente para situar cada parte do artefato no texto e nas revisões. Stein e Zwass (1995) está em PDF só de imagem: confira a página antes de citar.

**Funções mnemônicas de um OMIS** (Stein e Zwass, 1995) e onde estão no artefato:

| Função | No artefato | Requisitos |
|---|---|---|
| Aquisição | Inventário, ingestão do worker e upload de documentos | RF01–RF04 |
| Retenção | Camada bruta em disco, índice no Chroma e catálogo no SQLite | RF15 |
| Manutenção | Sincronização incremental e expurgo dos ramos que saíram do índice | RF03, ADR-0027 |
| Busca e recuperação | O chat agêntico, com citação | RF06, RF12, RF14 |

**Retentores** (Walsh e Ungson, 1991) e o alcance do artefato:

| Retentor | Na Fábrica | Alcance do artefato |
|---|---|---|
| Indivíduos | O porquê na cabeça dos bolsistas, em parte escrito em issues, PRs e commits | Parcial: captura o rastro escrito (classe A3) e aponta quem sabe (classe A5); o tácito não é capturado |
| Cultura | Combinados de equipe, o que todos sabem e ninguém escreveu | Fora (KM A1) |
| Transformações | Código, configurações, scripts e documentação | Capturado (classes A1 e A2) |
| Estruturas | Quem cuida de quê | Parcial: autoria pelo git; atas e planos só por upload (classe A4) |
| Ecologia | O laboratório físico | Fora |
| Arquivos externos | Egressos que ainda respondem a uma mensagem | Parcial: a classe A5 mostra o handle de quem já saiu |

## 6. KM e os CBBs

O detalhe está em `km-itcmf.md`, seção 4, e no guia `docs/memoria/conceitos.md`, seção 2.3. Resumo do recorte, corrigido em 31/10/2026:

| Escopo | CBBs do KM | Onde aparece |
|---|---|---|
| Instrumenta | A4 Ferramentas e tecnologias, B2 Descoberta e captura, B3 Organização, classificação e acesso, B4 Análise (provisório), B5 Compartilhamento | Requisitos, specs e métricas |
| Apoia | A2 Relacionamentos | Autoria; métrica de acerto nas perguntas de autoria |
| Insumo (provisório) | B6 Governança e B1 Estratégia | Log, painel, lacunas e votos alimentam o diagnóstico |
| Diagnosticado | A3 Desenvolvimento de habilidades, B1 Estratégia | Texto: diagnóstico e recomendação (objetivos 1 e 6) |
| Fora | A1 Cultura | Limitações |

Na KAM, o recorte de agosto (registro histórico) dizia B2, B3, B4, C1, C2 e C4 implementados; A1, A2 e A3 diagnosticados; B1 e C3 fora. Os dois recortes não se correspondem bloco a bloco (`kam-e-km.md`, seção 3). O KM A4 conta porque o artefato é uma ferramenta de KM, não porque o armazenamento da KAM "passou" para ele. A divisão entre o que o artefato instrumenta e o que fica como diagnóstico é, ela mesma, um resultado.

## 7. Taxonomia de classes de ativo

Em ordem crescente de teor tácito. No código, a classe vem do `Enum` único do domínio, com nomes descritivos (ADR-0015). No texto do TCC, as classes aparecem pelo nome (Código, Documentação, Decisão, Processo, Autoria), porque a sigla A1–A5 colide com KM A1–A4 e KAM A1–A3; nos documentos técnicos, "classe A3 (Decisão)" (guia, seção 3.1).

**Critério (guia, seção 3.2):** o tipo de pergunta que o ativo ajuda a responder (o quê e onde, como, por quê, quem). É o que liga a taxonomia ao golden (RF08) e aos especialistas. A regra operacional é a origem e o caminho, e ela não avalia a qualidade: um commit "ajustes" é Decisão e pode não explicar nada. A ancoragem teórica (Walsh e Ungson, 1991, *retention bins*; Stein e Zwass, 1995) é **[ABERTO]**, com redação do Gabriel.

| Classe | No código | Exemplos | Natureza | Escopo |
|---|---|---|---|---|
| A1 Código | `codigo` | Código-fonte, configurações, schemas e o mapa do repositório (SPEC-038) | Explícito, estruturado | Dentro |
| A2 Documentação | `documentacao` | README, wiki, ADR, manuais e documentos enviados pelo admin | Explícito, intencional | Dentro |
| A3 Decisão | `raciocinio` | Issues, PRs, comentários de revisão, mensagens de commit e a linha do tempo (SPEC-025) | Explícito residual, guarda o porquê | Dentro: é o diferencial |
| A4 Processo | `reunioes` | Atas, backlog, planos de sprint | Explícito, fora do repositório | Só pelo upload do admin (ADR-0022, Proposto); a coleta em outras ferramentas segue fora |
| A5 Autoria | `autoria` | Quem escreveu o quê e quando, por handle do GitHub | Metadado derivado, aponta para o tácito | Dentro |

- **A classe Decisão (A3) é a tese.** O código responde o que o sistema faz; issues e PRs respondem por que foi feito assim, e é isso que se perde com a rotatividade. A configuração "agêntico sem A3" mede esse ganho.
- **A3 é fraca na Fábrica.** O levantamento (SPEC-002) achou só 2 issues e 25 PRs com 3 ou mais comentários nos 46 repositórios. No fabricaTransparencia, 121 dos 155 ativos A3 são mensagens de commit, 26 são PRs e 8 são issues. Está pendente com o orientador se o resultado central sai separado por tipo de fonte (discussões e commits). O metadado `tipo_fonte` permite isso.
- **A linha do tempo é A3** porque o histórico entra como trajetória, mas registra "quando", não "porquê". Se ela sai na configuração sem A3 é pendência.
- **A Autoria (A5) roteia para o tácito.** Não é conhecimento capturado: é um ponteiro para o conhecimento tácito, que continua com as pessoas; o sistema aponta quem o detém (apoio ao KM A2). Se um egresso ainda for alcançável, isso vale mais que qualquer trecho de código.
- **Processo (A4) só por upload, e com critério diferente.** Com o ADR-0022 (Proposto), o admin pode enviar atas e planos. O critério da classe hoje é o canal e a escolha do admin, não o tipo de pergunta, e o RF08 e o golden não têm categoria para ela. **[ABERTO]** (guia, seção 3.3): (a) criar a categoria no golden; (b) declarar a classe prevista e não avaliada; (c) fundir com Documentação. Não decida; aponte os lugares afetados.

## 8. Levantamento dos repositórios

É a parte de identificação do KM B2 e a primeira evidência do diagnóstico. Está feito: a SPEC-002 inventariou os 46 repositórios da organização `fabricadesoftware-ifc`, com as pontas de 576 ramos. A tabela do inventário entra no diagnóstico do Cap. 5.

Medidas por repositório: arquivos e linhas depois do filtro de ruído; README, docs e ADR; issues e PRs com 3 ou mais comentários; commits e contribuidores; período de atividade, linguagem e visibilidade. A contagem só filtra candidatos. O teste decisivo é ler as melhores threads dos três projetos escolhidos e conferir se explicam decisões.

| Issues e PRs com porquê nos três projetos | Consequência |
|---|---|
| 30 ou mais | Classe A3 de pé; o plano segue |
| 10 a 29 | Menos perguntas de A3, mais de A2; orientador avisado |
| Menos de 10 | Orientador avisado já; o diferencial migra para mensagens de commit e proveniência, e o resultado central sai por tipo de fonte |

Atualização de 22/11/2026: o golden cobre dois projetos, Painel (2 repositórios) e Fabroku (5 repositórios), escolhidos pelo Gabriel. Antes, previam-se três projetos, com o fabricaPainel quase certo.

## 9. Como falar dos resultados

Com amostra pequena, os resultados são descritivos, não inferenciais. Não afirme que o artefato elevou o nível de maturidade da Fábrica. Formule assim:

- a caracterização do estado atual à luz do KM;
- os CBBs que o artefato endereça;
- a avaliação técnica do artefato;
- a utilidade percebida, se a avaliação com bolsistas for aprovada.

A tabela "pode e não pode afirmar" está em `km-itcmf.md`, seção 8.
