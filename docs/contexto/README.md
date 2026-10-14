# Contexto

Documentos de origem, guardados como foram recebidos ou escritos. Servem para entender a intenção por trás das decisões, não como fonte do estado atual.

## Regras

- Não editar um arquivo daqui depois de salvo. Uma versão nova entra como arquivo novo.
- Nome no formato `AAAA-MM-DD-assunto.md`, com a data do documento, não a da cópia.
- O que daqui virar decisão ou requisito é levado para `adr/`, `requisitos/` ou `arquitetura/`, citando o arquivo de origem.

## Índice

| Data | Documento | Resumo |
| --- | --- | --- |
| 2026-10-04 | [Especificação do artefato RAG](2026-10-04-especificacao-artefato-rag.md) | Stack, arquitetura, 19 RFs, 10 RNFs, escopo e decisões pendentes. Era o `AGENTS.md` original |

## Lacunas conhecidas

- A especificação cita dois Docs de análise e o guia de stack, cujos links não vieram na cópia.
- Os diagramas "contêineres · Streamlit puro" e "módulos · portas e adaptadores" eram conteúdo incorporado e se perderam; `arquitetura/visao-geral.md` os reconstrói a partir do texto.
- Os códigos de CBB (B2, B3, B4, C1, C2, C4) aparecem sem definição. A definição está nos Docs de análise.
