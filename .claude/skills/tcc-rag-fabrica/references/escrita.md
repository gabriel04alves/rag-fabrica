# Escrita do texto

Consolidado em 30/10/2026. Vale quando a tarefa for redigir ou revisar trechos do TCC ou gerar material para o texto (tabelas, figuras, descrições). Também vale na seção "Para o texto" do `/revisar`.

## Ferramentas e convenções

- O texto final é escrito no Overleaf com o modelo abntex2. Gabriel avalia migrar para VSCode com Git (versionamento e sem limite de compilação); a decisão está em aberto.
- Entregue trechos prontos para colar: LaTeX válido, sem markdown.
- Citação com o autor como sujeito da frase: `\citeonline{chave}` ("Segundo \citeonline{peffers2007design}, ..."). Citação entre parênteses: `\cite{chave}`.
- Figuras em `ModeloTCC/figuras/`, com `\caption`, `\label` e `\fonte{Elaborado pelo autor (2026).}`.
- Português do Brasil e normas ABNT.
- Gabriel prefere correções aplicadas sobre a estrutura existente do texto a versões alternativas reescritas, e uma seção por vez.

## Chaves bibtex estabelecidas

| Chave | Obra |
|---|---|
| `walsh1991organizational` | Walsh e Ungson (1991), memória organizacional |
| `stein1995organizational` | Stein e Zwass (1995), sistemas de informação de memória organizacional |
| `nonaka1994dynamic` | Nonaka (1994), teoria dinâmica da criação de conhecimento organizacional |
| `peffers2007design` | Peffers et al. (2007), método da DSR |
| `moura2021` | Moura et al. (2021), IT-CMF e BPM no laboratório de desenvolvimento de software de uma IES |
| `lewis2020retrieval` | Lewis et al. (2020), geração aumentada por recuperação |
| `li2025mitigating` | Li et al. (2025), mitigação de alucinação em LLMs com RAG, raciocínio e agentes |
| `mota2014experiencia` | Mota et al. (2014), a experiência da Fábrica de Software no ensino de SI no IFC Araquari |
| `romanha2019fabrica` | Romanha, Junior e Luche (2019), fábricas de software em instituições de ensino superior |
| `silva2024inteligencia` | Silva et al. (2024), IA generativa no ensino de programação |

**Sem chave registrada**, cadastrar no `.bib` antes de citar:

- Curley, Kenneally e Carcary (2016), o livro do IT-CMF;
- o portal do IVI (KM, com revisão e data de acesso);
- Thornley e Carcary (2018), o white paper do KM;
- Es et al. (2024), RAGAS;
- Gao et al. (2024), panorama de RAG;
- March e Smith (1995);
- Hevner et al. (2004);
- Gregor e Hevner (2013);
- Malkov e Yashunin (2020), HNSW;
- Cockburn (2005), portas e adaptadores;
- o modelo C4 de Simon Brown;
- a tese de doutorado do orientador.

Para qualquer obra, confira a chave no `.bib`. Nunca invente chave, referência, página ou número: um único caso na arguição abala a confiança no texto inteiro. Toda citação é conferida na fonte, com página. Todo número vem do repositório (specs, `estado.md`, relatório da rodada) com a origem anotada.

## Capítulos

A estrutura do Cap. 2 foi proposta em 18/10, com cerca de 26 páginas:

| Seção | Assunto | Páginas |
|---|---|---|
| 2.1 | Conhecimento organizacional: tácito, explícito e SECI | 2,5 |
| 2.2 | Memória organizacional: retentores e processos | 3,5 |
| 2.3 | Sistemas de informação de memória organizacional (OMIS) | 3,5 |
| 2.4 | Fábricas de software acadêmicas e rotatividade | 2 |
| 2.5 | IT-CMF e a capacidade crítica KM (era KAM) | 4,5 |
| 2.6 | LLMs e geração aumentada por recuperação | 4 |
| 2.7 | Avaliação de sistemas RAG | 2 |
| 2.8 | Agentes de código e harness engineering, como delimitação | 2,5 |
| 2.9 | Trabalhos relacionados | 2 |

| Capítulo | Estado (outubro de 2026) |
|---|---|
| 1. Introdução | Escrita e corrigida. Falta trocar KAM por KM, revisar os objetivos e ajustar a delimitação ("filtragem por metadados" virou uma collection por repositório) |
| 2. Fundamentação teórica | Estrutura pronta, redação não começou. É o gargalo (peso 2,0 na rubrica) |
| 3. Metodologia | DSR (Peffers et al., 2007). Falta: tipo de pesquisa, critério de escolha dos dois projetos do golden (Painel e Fabroku), instrumentos (golden, configurações, juiz), instrumento do diagnóstico dos CBBs A3, B1 e B6 do KM, delimitação da classe A4 e declaração do uso de IA |
| 4. Artefato | Separado ou fundido ao Cap. 3, pendente com o orientador. Exige os objetivos revisados. A base é a SPEC-047 |
| 5. Resultados | Depende do golden e da rodada |
| 6. Considerações finais | Responder à pergunta; recomendações de KM para a Fábrica (objetivo 6); trabalhos futuros |

## Como escrever o KM

O detalhe está em `km-itcmf.md`.

- **Introdução e pergunta:** troque "Knowledge Asset Management" por "capacidade Knowledge Management do IT-CMF". Uma frase basta: "o KM, que substituiu a KAM na revisão 18.04".
- **§2.5, parágrafo de transição:**
  1. Apresente o IT-CMF e a KAM pelo livro (Curley, Kenneally e Carcary, 2016).
  2. Mostre a mudança para o KM em 2018 (portal do IVI; Thornley e Carcary, 2018) e o motivo: o conhecimento em uso.
  3. Feche ligando ao artefato: um RAG responde na hora da dúvida.
- **Escopo:** use a crítica da própria literatura do IT-CMF, de que o KM falha quando vira só ferramenta. Ela justifica a cultura (KM A1) fora, KM A3 e B1 como diagnóstico e KM B6 e B1 como destino do insumo, não como código.
- **Verbo:** o artefato instrumenta KM B2, B3, B4, B5 e A4, apoia KM A2 e fornece insumo para KM B6 e B1; KM A3 e B1 são diagnosticados; KM A1 fica fora. Proibido: "CBB implementado", "o artefato implementa o B3", "seis CBBs implementados" (guia de conceitos, seção 2.4).
- **Tabela no Cap. 3 ou 4:** CBB do KM → relação (instrumenta, apoia, insumo) → requisito → funcionalidade → métrica. A KAM aparece só na seção que explica a troca de referencial e a continuidade com Moura et al. (2021), com a tabela de correspondência conceitual (`kam-e-km.md`, seção 3), que compara definições, não funcionalidades.
- **Nomes:** CBB sempre com o prefixo do sistema ("KM B5", "KAM C4"). Classe de ativo sempre pelo nome: Código, Documentação, Decisão, Processo, Autoria; se a sigla for indispensável numa tabela técnica, "classe A3 (Decisão)". As letras colidem nos dois sistemas e na taxonomia.
- **Banca: "por que não a KAM do livro?"** (1) O IVI descontinuou a KAM na revisão 18.04 e a substituiu pelo KM; (2) o KM separa habilitadores (A) de processos (B), o que distingue o que a ferramenta faz do que a organização precisa fazer. A troca não é renumeração: o mapa foi redesenhado. Confirme com o orientador que o portal e o white paper podem ser citados.
- **Precedente:** pelo levantamento da skill, Moura et al. (2021) avaliou a BPM, não a KAM; o guia de conceitos ainda marca a conferência como **[ABERTO]**. Se tiver sido a KAM, o texto precisa de um parágrafo de continuidade. O TCC estende a linha do orientador para outra capacidade do mesmo framework.

## Como descrever o artefato

- **Comece pelo método:** a tabela CBB do KM → requisito → funcionalidade → métrica, a partir de `requisitos.md`.
- **Arquitetura:** descreva-a no nível de contêiner do modelo C4 e pelo padrão de portas e adaptadores. A separação entre núcleo e entradas justifica avaliar exatamente o caminho que o usuário usa.
- **O RAG agêntico:**
  - chame-o de "solução baseada em RAG" ou "RAG agêntico", nunca de "agente" sozinho;
  - descreva-o como orquestração planejada de agentes especializados por classe da taxonomia, com teto fixo de chamadas e ferramentas só de leitura;
  - o termo exato no texto fica com o orientador.
- **Condições da avaliação:** a Base é piso de referência (o que um LLM genérico não sabe sobre a Fábrica), não o concorrente a superar; o modo simples é queda, nunca linha de base; a ablação sem a classe Decisão tira o conteúdo e o caminho, e o texto declara isso como ameaça à validade; o Cruzado é controle negativo.
- **Conhecimento tácito:** o sistema não o captura; a classe Autoria aponta quem o detém.
- **Linguagem acadêmica:** nada de jargão de processo ("decisão do humano", "o humano"); escreva "decisão do autor" ou "com o orientador".
- **Desempenho:** a justificativa vem da literatura, transposta para o cenário da Fábrica (SPEC-047), não de comparação própria. Toda referência de ganho fica marcada "a conferir" até ser lida.
- **Decisões técnicas:** dê o motivo de cada uma, a partir dos ADRs:
  - collection por repositório;
  - ingestão em camadas;
  - embedder local;
  - modelos por papel;
  - teto de 9 chamadas;
  - `[n]` e `[geral]`;
  - perfil versionado;
  - índice conferido na avaliação;
  - regra de ramos.
- **Delimitações:** escreva-as como decisões justificadas, não como omissões. A SPEC-047 reúne as que as pendências mandam "declarar no texto". Exemplos:
  - KM A1;
  - classe A4 só por upload;
  - livros;
  - webhook;
  - limite de 5 ramos em andamento;
  - comentário livre só mascarado;
  - política que reduz, mas não garante.
- **Iterações da DSR:** as specs abandonadas viram trabalhos futuros, e as melhorias depois da rodada, iteração da DSR.
- **Capturas de tela** das entregas de interface estão em `docs/capturas/`.

## Cuidados com a rubrica

| Critério | Peso |
|---|---|
| I. Título e resumo | 1 |
| II. Introdução | 1 |
| III. Fundamentação teórica | 2 |
| IV. Procedimentos metodológicos | 2 |
| V. Apresentação e análise dos dados | 2 |
| VI. Considerações finais | 1 |
| VII. Estrutura e referências | 1 |

- **Fundamentação:** pede fontes confiáveis, clássicas e atuais. Prefira fontes revisadas por pares. Preprints, blogs e o portal do IVI só com aval do orientador.
- **Objetivos:** resultado sem objetivo específico correspondente é penalizado (item VI).
- **Resultados:** descritivos, não inferenciais. Não afirme ganho de nível de maturidade.
- **Uso de IA:** a forma de declarar o uso de IA no desenvolvimento e na escrita está pendente com o orientador; não a redija por conta própria. O artefato foi construído com o Claude Code guiado por specs, e as specs, verificações e revisões do repositório são a evidência.
