# Contexto acadêmico

Consolidado em 14/10/2026. O enquadramento atual vem da orientação de agosto de 2026. A proposta submetida em junho de 2026 ("Sistema de Recuperação Semântica para Suporte à Memória Organizacional da Fábrica de Software do IFC Araquari") usa o enquadramento anterior, sem IT-CMF, KAM nem taxonomia; não a use como fonte de requisitos.

## Sumário

1. Identificação e prazos
2. Título, pergunta e objetivos
3. Método: DSR
4. Fundamentação
5. KAM e os CBBs
6. Taxonomia de ativos A1–A5
7. Levantamento dos repositórios
8. Como falar dos resultados

## 1. Identificação e prazos

| Item | Valor |
|---|---|
| Autor | Gabriel Alves |
| Curso | Bacharelado em Sistemas de Informação, IFC Campus Araquari |
| Orientador | Prof. Fábio Longo de Moura, primeiro autor de Moura et al. (2021) |
| Objeto empírico | Fábrica de Software do IFC Araquari, com equipes de bolsistas que se renovam |
| Defesa | Dezembro de 2026 |
| Texto final | Com o orientador até meados de novembro: o regimento exige a versão final 15 dias antes da apresentação |
| Metas do autor | Nota de 90% ou mais; um trabalho relevante e bem elaborado, que sintetize conceitos sem precisar ser inovador |

## 2. Título, pergunta e objetivos

**Título de trabalho** (orientação de agosto de 2026): Gestão de ativos de conhecimento técnico em projetos de software por meio de RAG: uma abordagem baseada na Knowledge Asset Management do IT-CMF.

**Pergunta de pesquisa:** Como uma solução baseada em RAG, orientada pelas práticas de Knowledge Asset Management do IT-CMF, pode apoiar a gestão e a recuperação dos ativos de conhecimento técnico dos projetos da Fábrica de Software do IFC e contribuir para a continuidade desses projetos diante da rotatividade de seus membros?

**Objetivo geral:** Desenvolver e avaliar uma solução baseada em RAG, orientada pela Knowledge Asset Management do IT-CMF, para apoiar a gestão, a recuperação e o uso dos ativos de conhecimento técnico dos projetos da Fábrica de Software do IFC, contribuindo para a inserção de novos membros e para a continuidade do desenvolvimento.

**Objetivos específicos** (esboço de 29/08/2026, a validar com o orientador):

1. Caracterizar o estado atual da gestão de ativos de conhecimento técnico da Fábrica de Software do IFC Araquari à luz dos *capability building blocks* da capacidade crítica Knowledge Asset Management do IT-CMF;
2. Derivar, a partir dos CBBs selecionados, os requisitos de projeto do artefato, estabelecendo rastreabilidade entre cada requisito e o bloco correspondente;
3. Implementar o fluxo de identificação, captura, perfilamento e classificação dos ativos de conhecimento técnico, com segregação de contextos por projeto;
4. Desenvolver o mecanismo de recuperação e exploração dos ativos em linguagem natural, com citação de fontes, indicação de proveniência e registro analítico de uso;
5. Avaliar o artefato em duas dimensões — fidelidade técnica da recuperação, via RAGAS, e utilidade percebida junto aos membros da Fábrica quanto aos CBBs endereçados;
6. Sistematizar as lacunas de KAM não cobertas pelo artefato como recomendações de evolução da capacidade para a organização.

Os objetivos precisam estar fechados antes do Cap. 4: resultado sem objetivo correspondente é penalizado na rubrica (item VI). Se a avaliação com bolsistas sair do escopo (pendência do CEP), o objetivo 5 precisa ser reescrito.

| Objetivo | Onde se realiza |
|---|---|
| 1 | Levantamento dos repositórios (C1) e diagnóstico dos CBBs A1–A3 |
| 2 | Rastreabilidade em `requisitos.md` |
| 3 | Ingestão, catálogo e classificação (C1, C2, B3) |
| 4 | Chat, citação, autoria e log de consultas (B2, B4, C4) |
| 5 | `avaliacao.md` |
| 6 | Texto, alimentado pelo painel de uso e pelas perguntas sem resposta |

## 3. Método: DSR

O ciclo segue as seis etapas de Peffers et al. (2007):

| Etapa | No TCC |
|---|---|
| 1. Problema e motivação | Perda de conhecimento com a rotatividade; curva íngreme para entrar em projetos legados |
| 2. Objetivos da solução | Requisitos derivados dos CBBs do KAM |
| 3. Projeto e desenvolvimento | O artefato descrito em `arquitetura.md` |
| 4. Demonstração | Ingestão dos três projetos escolhidos e uso pelo chat |
| 5. Avaliação | RAGAS e métricas descritivas por CBB |
| 6. Comunicação | Texto e defesa |

**Contribuições**, na tipologia de March e Smith (1995):

- **Constructo:** a taxonomia de ativos de conhecimento técnico A1–A5;
- **Método:** o rastreio CBB → requisito → funcionalidade → métrica, replicável em outro laboratório ou organização;
- **Instanciação:** o sistema RAG que demonstra o método.

O método é o que justifica o TCC. Uma instanciação envelhece rápido; o método continua válido com os agentes de código que vierem.

## 4. Fundamentação

| Camada | Referências | Papel no trabalho |
|---|---|---|
| Memória organizacional | Walsh e Ungson (1991); Stein e Zwass (1995) | O sistema como OMIS (sistema de informação de memória organizacional) |
| Conhecimento tácito e explícito | Nonaka (1994) | Base epistemológica |
| Capacidade de gestão | IT-CMF, capacidade crítica KAM | Base prescritiva: os CBBs viram requisitos |
| Precedente institucional | Moura et al. (2021), Procedia Computer Science, v. 181 | Aplicou a capacidade BPM do IT-CMF no laboratório de desenvolvimento de software de uma IES; este TCC estende a linha do orientador para a KAM |
| Método | Peffers et al. (2007); March e Smith (1995) | DSR e tipos de artefato |
| Técnica | Lewis et al. (2020); Gao et al. (2024); Es et al. (2024); Li et al. (2025) | RAG, panorama de RAG, RAGAS e mitigação de alucinação |
| Contexto | Mota et al. (2014); Romanha, Junior e Luche (2019); Silva et al. (2024) | A Fábrica do IFC Araquari, fábricas de software em IES e IA generativa no ensino |

Harness engineering entra só como seção estreita de apoio (2 a 3 páginas) no Cap. 2. As fontes são preprints e blogs, o que pesa contra o critério de fundamentação (peso 2,00 na rubrica); usar depende de aval do orientador.

## 5. KAM e os CBBs

A KAM é a capacidade de identificar, capturar, perfilar, classificar, armazenar, manter, proteger e explorar os ativos de conhecimento da organização. Organiza-se em três categorias com 11 CBBs:

| CBB | Nome | Escopo no TCC | Onde aparece |
|---|---|---|---|
| A1 | Estratégia de KAM | Diagnosticado e recomendado | Texto |
| A2 | Papéis e competências | Diagnosticado e recomendado | Texto (por exemplo, papel de curador da ingestão) |
| A3 | Medição de impacto de valor | Diagnosticado e recomendado | Texto, com evidência da avaliação e do log |
| B1 | Cultura de conhecimento | Fora do escopo | Limitações |
| B2 | Métodos habilitadores | Implementado | Chat, citação e abstenção (RF06, RF07, RF12, RF14) |
| B3 | Repositório de ativos | Implementado | Chroma, catálogo e projetos (RF01) |
| B4 | Registro de especialistas de domínio | Implementado | Autoria derivada do git (RF13) |
| C1 | Identificação e captura | Implementado | Levantamento, ingestão e sincronização (RF01–RF04) |
| C2 | Perfilamento e classificação | Implementado | Taxonomia e metadados (RF15) |
| C3 | Gestão de armazenamento | Fora do escopo | Limitações |
| C4 | Analytics de uso | Implementado | Log, painel e feedback (RF16, RF17) |

A divisão entre implementado e diagnosticado é, ela mesma, um resultado: mostra o que um artefato técnico pode fazer por uma capacidade de gestão e o que fica com a organização.

## 6. Taxonomia de ativos A1–A5

Em ordem crescente de teor tácito:

| Classe | Exemplos | Natureza | Custo de ingestão | Escopo |
|---|---|---|---|---|
| A1 Artefato executável | Código-fonte, configs, schemas | Explícito, estruturado | Baixo | Dentro |
| A2 Documentação deliberada | README, wiki, ADR, manuais, documentos enviados pelo admin | Explícito, intencional | Baixo | Dentro |
| A3 Registro de decisão | Issues, PRs, comentários de revisão, mensagens de commit | Explícito residual, guarda o porquê | Médio | Dentro: é o diferencial |
| A4 Artefato de processo | Atas, backlog, planos de sprint | Explícito, fora do repositório | Alto | Fora: delimitação justificada |
| A5 Proveniência humana | Quem escreveu o quê e quando | Metadado derivado, aponta para o tácito | Baixo, derivado do git | Dentro |

- **A3 é a tese.** O código responde o que o sistema faz; issues e PRs respondem por que foi feito assim, e é isso que se perde com a rotatividade. A ablação "RAG sem A3" mede exatamente esse ganho.
- **A5 roteia para o tácito.** O sistema não captura conhecimento tácito; aponta quem o detém (CBB B4). Se um egresso ainda for alcançável, isso vale mais que qualquer trecho de código.
- **A4 fica fora** como delimitação escrita, não como omissão.
- **Nome pendente:** as letras colidem com os CBBs A1–A3; o nome das classes deve ser decidido antes da primeira indexação, porque vira metadado de cada chunk.

## 7. Levantamento dos repositórios

É a primeira entrega e a parte de identificação do C1: o inventário da organização da Fábrica no GitHub, à qual Gabriel tem acesso de membro. O mesmo coletor depois captura os três projetos escolhidos, e a tabela do inventário entra no diagnóstico do Cap. 5.

Medir por repositório:

- arquivos e linhas de código depois do filtro de ruído;
- presença de README, docs e ADR;
- issues e PRs com 3 ou mais comentários, contando os de revisão de código, onde muitas vezes está o porquê;
- commits e contribuidores por semestre;
- período de atividade, linguagem e visibilidade.

A contagem só filtra candidatos. O teste decisivo é ler as melhores threads e conferir se explicam decisões.

| Issues e PRs com porquê nos três projetos | Consequência |
|---|---|
| 30 ou mais | A3 de pé; o plano segue |
| 10 a 30 | Menos perguntas de A3, mais de A2; orientador avisado |
| Menos de 10 | Orientador avisado já; o diferencial migra para mensagens de commit e proveniência (B4) |

## 8. Como falar dos resultados

Com amostra pequena, os resultados são descritivos, não inferenciais. Não afirme que o artefato elevou o nível de maturidade da Fábrica. Formule como caracterização do estado atual, identificação dos CBBs que o artefato endereça e avaliação técnica do artefato, mais a utilidade percebida se a avaliação com bolsistas for aprovada.
