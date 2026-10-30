# ADR-0030: Adotar a capacidade KM do IT-CMF no lugar da KAM

- **Status:** Proposto
- **Data:** 2026-10-30
- **Requisitos:** todos os RF e RNF, pela coluna CBB; objetivos específicos 1, 2 e 6
- **Origem:** decisão do humano em outubro de 2026 sobre o referencial do TCC; correspondência proposta no fichário "Ahead no TCC" (2026-10-28); SPEC-045

## Contexto

O enquadramento de agosto de 2026 ancorou o TCC na capacidade crítica Knowledge Asset Management (KAM) do IT-CMF, com 11 CBBs em três categorias. Todos os requisitos, specs e métricas usam os códigos dela: B2, B3, B4, C1, C2 e C4 implementados; A1, A2 e A3 diagnosticados; B1 e C3 fora.

Na revisão 18.04 do IT-CMF (2018), o Innovation Value Institute redesenhou a KAM e a renomeou para Knowledge Management (KM). A ênfase passou do ativo armazenado para o conhecimento em uso. A definição perdeu "armazenar, manter e proteger" e ganhou "analisar e compartilhar". O KM tem 10 CBBs em duas categorias: A, construir a capacidade (A1–A4), e B, usar a capacidade (B1–B6).

O humano decidiu adotar o KM, a versão vigente, cuja ênfase vai na direção do artefato. A KAM continua como origem, citada pelo livro de 2016. O precedente do orientador (Moura et al., 2021) avaliou a capacidade BPM, então não há precedente de KAM a preservar.

O repositório tem cerca de 50 arquivos com códigos da KAM, inclusive docstrings em `src/`. Quatro códigos existem nos dois sistemas com sentidos diferentes (A1, A2, A3, B2), e o B3 e o B4 também.

## Decisão

O referencial do TCC é a capacidade Knowledge Management (KM) do IT-CMF. A correspondência entre os blocos é esta:

| KAM (repositório) | KM | Escopo no TCC |
|---|---|---|
| A1 Estratégia | B1 Estratégia, revisão e metas | Diagnóstico |
| A2 Papéis e competências | A3 Desenvolvimento de habilidades | Diagnóstico |
| A3 Medição de impacto de valor | B6 Governança (a conferir) | Diagnóstico |
| B1 Cultura | A1 Cultura | Fora |
| B2 Métodos habilitadores | B5 Compartilhamento | Implementado |
| B3 Repositório de ativos | B3 Organização, classificação e acesso | Implementado |
| B4 Registro de especialistas | A2 Relacionamentos (a conferir) | Implementado |
| C1 Identificação e captura | B2 Descoberta e captura | Implementado |
| C2 Perfilamento e classificação | B3 Organização, classificação e acesso | Implementado |
| C3 Gestão do armazenamento | A4 Ferramentas e tecnologias | Implementado |
| C4 Analytics de uso | B4 Análise do conhecimento (a conferir) | Implementado |
| Suporte (plataforma) | A4 Ferramentas e tecnologias | Implementado |

O recorte passa a ter seis CBBs implementados (A2, A4, B2, B3, B4, B5), três diagnosticados (A3, B1, B6) e um fora (A1).

A permissão por projeto (ADR-0016) atende também o B3, que inclui respeitar confidencialidade e direitos de acesso (a conferir).

Detalhes que a implementação segue:

- Enquanto este ADR for Proposto, os documentos do repositório mantêm os códigos da KAM. Toda saída nova que cite CBB escreve o sistema junto do código ("KM B5", "KAM C4").
- A skill `tcc-rag-fabrica` já usa o KM e traz a tabela de tradução (`references/km-itcmf.md`).
- Depois do aceite, uma spec troca os códigos nos documentos vivos: `docs/requisitos/`, o glossário, o roadmap, as specs do backlog e as docstrings. As specs finalizadas ficam como estão, porque são registro histórico.

## Alternativas consideradas

- **Manter a KAM:** a fonte é um livro revisado (2016), mas é uma versão substituída em 2018. A banca pode perguntar por que usar uma versão substituída, e a ênfase da KAM no armazenamento combina menos com um RAG que responde na hora da dúvida.
- **Renomear tudo agora:** a revisão do IT-CMF adotada, a aceitação do portal do IVI como fonte e três encaixes ainda dependem do orientador. Renomear antes do aval arrisca uma segunda troca.

## Consequências

- O texto ganha uma ligação direta entre o artefato e o KM: conhecimento em uso, compartilhamento (B5) e acesso ao conhecimento contextual (a classe A3) e tácito (a classe A5).
- O armazenamento, que ficava fora na KAM (C3), passa a contar pelo A4; só a cultura fica fora.
- Os códigos colidem entre os dois sistemas e com a taxonomia A1–A5: o risco de leitura errada sobe até a renomeação.
- O KM vive no portal do IVI e num white paper (Thornley e Carcary, 2018), ou seja, literatura cinzenta. Isso depende da pendência sobre preprints e literatura cinzenta.
- Três encaixes ficam a conferir: o registro de especialistas no A2, o painel de uso no B4 e a medição de impacto no B6.
- Para verificar: depois da renomeação, um `grep` pelos códigos C1, C2, C3 e C4 nos documentos vivos não acha nada fora do histórico.
