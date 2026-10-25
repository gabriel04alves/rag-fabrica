# Escrita do texto

Consolidado em 14/10/2026. Vale quando a tarefa for redigir ou revisar trechos do TCC, ou gerar material (tabelas, figuras, descrições) para o texto.

## Ferramentas e convenções

- O texto final é escrito no Overleaf com o modelo abntex2; rascunhos ficam no Google Docs.
- Entregue trechos prontos para colar no Overleaf: LaTeX válido, sem markdown.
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

Obras citadas no trabalho sem chave registrada aqui: Es et al. (2024), RAGAS; Gao et al. (2024), panorama de RAG; March e Smith (1995). Para elas e para qualquer obra nova (por exemplo Cockburn, 2005, sobre portas e adaptadores, ou o modelo C4 de Simon Brown), confira a chave no `.bib` antes de citar. Nunca invente chave nem referência.

## Capítulos e estado (outubro de 2026)

| Capítulo | Estado |
|---|---|
| 1. Introdução | Escrito e revisado |
| 2. Fundamentação teórica (~25 páginas) | Gargalo; harness engineering só como seção de apoio de 2 a 3 páginas |
| 3. Metodologia | DSR (Peffers et al., 2007) |
| 4. Artefato | Separado ou fundido ao Cap. 3 (pendente com o orientador); exige os objetivos específicos revisados antes |
| 5. Resultados | Depende do golden dataset e da avaliação |

## Como descrever o artefato

- Comece pelo método: a tabela CBB → requisito → funcionalidade → métrica. A rastreabilidade está em `requisitos.md`.
- Descreva a arquitetura no nível de contêiner do modelo C4 e pelo padrão de portas e adaptadores. A separação entre núcleo e entradas justifica avaliar exatamente o caminho que o usuário usa.
- Dê o motivo de cada decisão técnica: collection por repositório, ingestão em camadas, duas chamadas ao LLM no modo simples e o teto de 9 no multiagente, perfil versionado, índice congelado na avaliação.
- Escreva as delimitações como decisões justificadas, não como omissões: classe A4, CBBs B1 e C3, livros, webhook.
- Chame o sistema de solução ou sistema baseado em RAG, nunca de agente. O modo multiagente se descreve como RAG com orquestração de agentes especializados num pipeline planejado (ADR-0025), não como agente autônomo; o termo exato no texto fica com o orientador.

## Cuidados com a rubrica

- A fundamentação tem peso 2,00: prefira fontes revisadas por pares; preprints e blogs só com aval do orientador.
- Resultado sem objetivo específico correspondente é penalizado (item VI).
- Resultados descritivos, não inferenciais; não afirme ganho de nível de maturidade.
- A forma de declarar o uso de IA no desenvolvimento está pendente com o orientador; não a redija por conta própria.
