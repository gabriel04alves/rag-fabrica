# ADR-0015: Dar nomes descritivos às classes da taxonomia no código

- **Status:** Aceito (2026-10-18)
- **Data:** 2026-10-18
- **Requisitos:** RF08, RF15
- **Origem:** pendência "Nome das classes da taxonomia" (`memoria/pendencias.md`), decidida com o humano no `/plano 001`

## Contexto

As classes de ativo A1–A5 usam as mesmas letras dos CBBs A1–A3 da análise. A sigla confunde no código, nos logs e no texto. A classe é gravada nos metadados de cada chunk, e trocar o nome depois da primeira indexação exige reindexar tudo.

## Decisão

As classes ficam num `Enum` único em `dominio/`, com nomes descritivos como membros e valores gravados nos metadados:

| Membro do `Enum` | Rótulo no texto | Conteúdo |
| --- | --- | --- |
| `CODIGO` | classe A1 | Código ("onde está") |
| `DOCUMENTACAO` | classe A2 | Documentação deliberada: README, docs, ADR, documentos enviados ("como fazer") |
| `RACIOCINIO` | classe A3 | Issue, PR e mensagem de commit ("por que foi assim") |
| `REUNIOES` | classe A4 | Atas e planos |
| `AUTORIA` | classe A5 | Autoria ("quem trabalhou") |

- O código e os metadados do Chroma usam só os nomes do `Enum`; nenhum outro módulo repete a string.
- A sigla A1–A5 fica só no texto da tese, sempre como "classe A3", para não confundir com "CBB A3".
- A ablação "RAG sem A3" filtra por `RACIOCINIO`.

## Alternativas consideradas

- **Manter A1–A5 no código:** perpetua a colisão com os CBBs.
- **Renomear as siglas no texto (por exemplo, K1–K5):** muda o constructo já descrito na análise e na tese, sem ganho no código.
- **Usar os rótulos da skill `tcc-rag-fabrica`** (executável, documentação, registro de decisão, processo, proveniência): são mais abstratos. A correspondência fica registrada na tabela acima.

## Consequências

- A renomeação no texto, se vier, não toca o índice.
- Os nomes do `Enum` passam a ser contrato do índice: trocar um deles exige reindexar.
- Para verificar: um teste confirma que todo chunk ingerido tem a classe vinda do `Enum` (SPEC-001).
