---
name: tcc-rag-fabrica
description: Contexto e regras do TCC de Gabriel Alves (BSI, IFC Araquari), um artefato RAG para gestão de ativos de conhecimento técnico da Fábrica de Software, orientado pela Knowledge Asset Management (KAM) do IT-CMF e conduzido por DSR. Use sempre que a tarefa tocar o repositório do artefato ou o texto do TCC, mesmo sem citar o TCC, como implementar ou revisar ingestão, catálogo, busca, chat Streamlit, páginas de admin, worker, avaliação com RAGAS ou golden dataset; escrever specs, ADRs, ARQUITETURA.md ou DECISOES.md; decidir se algo entra no escopo; usar a taxonomia A1–A5 ou os CBBs; ou responder dúvidas sobre objetivos, requisitos (RF e RNF), arquitetura, avaliação e decisões do trabalho.
---

# TCC — RAG para gestão de ativos de conhecimento da Fábrica de Software

Esta skill dá o contexto do TCC para que cada decisão de código ou de texto sirva à pesquisa. O sistema não é um chatbot sobre repositórios: é a instanciação de um método (CBB do KAM → requisito → funcionalidade → métrica) e é avaliado por esse método. Tudo o que for construído precisa caber nessa cadeia.

Consolidado em 25/10/2026. Se o repositório tiver `ARQUITETURA.md`, `DECISOES.md` ou specs de entrega, eles mandam nos detalhes de implementação; esta skill explica o porquê. Se divergirem, aponte a divergência em vez de escolher em silêncio.

## O trabalho em um minuto

- **Problema:** a Fábrica de Software do IFC Araquari perde conhecimento com a rotatividade de bolsistas. O que mais se perde é o porquê das decisões.
- **Proposta:** um sistema RAG que captura, classifica e recupera os ativos de conhecimento técnico dos projetos (código, documentação, issues, PRs, commits e autoria), citando as fontes.
- **Enquadramento:** DSR (Peffers et al., 2007); memória organizacional (Walsh e Ungson, 1991; Stein e Zwass, 1995); capacidade KAM do IT-CMF, continuando a linha de Moura et al. (2021), artigo do orientador, Prof. Fábio Longo de Moura.
- **Contribuições (March e Smith, 1995):** constructo = taxonomia de ativos A1–A5; método = rastreio CBB → requisito → funcionalidade → métrica; instanciação = o sistema.
- **Diferencial:** a classe A3 (issues, PRs, mensagens de commit) guarda o porquê. Um agente de código com checkout local lê código e docs, não lê A3 nem a proveniência (A5).
- **Prazos:** defesa em dezembro de 2026; texto final com o orientador até meados de novembro, porque o regimento exige entrega 15 dias antes da apresentação.

## Regras do trabalho

Cada regra tem um motivo. Se uma tarefa parecer exigir quebrar uma delas, pare e pergunte ao Gabriel em vez de contornar.

1. **RAG com orquestração planejada, não agente autônomo.** No modo simples (`MODO_MULTIAGENTE=off`), cada pergunta usa no máximo duas chamadas ao LLM (reescrever a pergunta com o histórico e gerar a resposta). No modo multiagente (SPEC-039, ADR-0025, aprovado pelo humano em 2026-10-25 como spin-off), um orquestrador planeja, especialistas por classe da taxonomia analisam, um compositor junta e um verificador confere, com teto fixo de 9 chamadas. Em nenhum modo há tool calling nativo, laço decidido pelo modelo ou ferramenta que escreve ou acessa a rede: as ferramentas são leituras do índice escolhidas no plano e executadas uma vez pelo núcleo. Não amplie isso sem ADR. A comparação válida é entre os modos do próprio sistema (ablação, SPEC-037), nunca com agentes autônomos. O enquadramento no texto (KAM, IT-CMF, objetivos) segue com o orientador (pendência "Modo multiagente com o orientador").
2. **Todo código rastreia um requisito.** Antes de implementar, ache o RF ou RNF em `references/requisitos.md` e o CBB que ele atende. Pedido sem requisito é fora do escopo até o Gabriel dizer o contrário: funcionalidade sem CBB não entra na avaliação e consome o prazo.
3. **O núcleo não conhece tecnologia.** Arquitetura de portas e adaptadores: `dominio/`, `aplicacao/` e `portas/` não importam Streamlit, Chroma, SDK do Gemini nem SQLite. Interface e CLIs só chamam casos de uso. É isso que permite trocar a interface e avaliar exatamente o caminho que o usuário usa.
4. **Só o worker escreve no índice.** O app e a CLI de avaliação só leem o Chroma; a interface enfileira pedidos na tabela `jobs` e não executa tarefa longa.
5. **A avaliação chama o mesmo `responder` do chat**, com histórico vazio, índice congelado e perfil fixo. Nunca crie um caminho de resposta paralelo para avaliar.
6. **Reprodutibilidade antes de conveniência.** Toda consulta e toda rodada registram modelo, versão do perfil e SHAs indexados. Configuração editável gera versão nova, nunca sobrescreve.
7. **Segredos só no `.env`.** Nenhuma chave no código, no banco em texto puro, em log ou em resposta. Credenciais encontradas nos repositórios ingeridos são mascaradas antes do embedding.
8. **Escopo antes de infraestrutura.** Nada de nuvem própria: tept e AWS foram removidos. A entrega roda localmente via Docker Compose.
9. **Português do Brasil** em comentários, docstrings, documentação, mensagens de commit, interface e respostas do sistema.
10. **Escolhas consolidadas, não novidade.** A meta declarada é um trabalho bem elaborado que sintetize conceitos, não um trabalho inovador. Entre duas opções, prefira a que a literatura justifica.

## Como trabalhar numa tarefa

1. Leia a referência que a tarefa pede (tabela abaixo); não carregue todas.
2. Em entrega nova, apresente primeiro um plano curto, sem código: requisitos e CBBs atendidos, arquivos afetados e critérios de aceite. Gabriel prefere planejar antes de codar; espere o ok antes de editar.
3. Se esbarrar numa decisão pendente (`references/decisoes.md`), siga o padrão assumido, marque com um comentário `PENDENTE:` no código e cite a pendência no resumo. Não decida sozinho.
4. Entregue código completo e executável, não esqueleto comentado.
5. Ao terminar, diga quais critérios de aceite foram atendidos e quais faltam.

Gabriel tem pouco tempo diário e prazo curto: comunique de forma direta, com tabelas e listas, e priorize o caminho crítico (requisitos Must, golden dataset e avaliação).

## Onde está cada coisa

| Precisa de | Leia |
|---|---|
| Problema, pergunta de pesquisa, objetivos, DSR, KAM e CBBs, taxonomia A1–A5, levantamento dos repositórios | `references/contexto-academico.md` |
| Stack, processos, módulos, fluxo de uma pergunta, ingestão em camadas, catálogo, Chroma, páginas do Streamlit | `references/arquitetura.md` |
| RF01–RF19 e RNF01–RNF10, com prioridade, CBB, implementação e critério de aceite | `references/requisitos.md` |
| Configurações da avaliação, métricas, golden dataset, juiz e reprodutibilidade | `references/avaliacao.md` |
| Decisões fechadas, assumidas e pendentes; fora do escopo; cronograma e ordem de corte | `references/decisoes.md` |
| Escrita no Overleaf: abntex2, citações, chaves bibtex, como descrever o artefato | `references/escrita.md` |

## Vocabulário

| Termo | Significado aqui |
|---|---|
| IT-CMF | IT Capability Maturity Framework, do Innovation Value Institute |
| KAM | Knowledge Asset Management, capacidade crítica do IT-CMF com 11 CBBs |
| CBB | Capability Building Block. Implementados: B2, B3, B4, C1, C2, C4 |
| Classe de ativo | A1 executável, A2 documentação, A3 registro de decisão, A4 processo (fora), A5 proveniência |
| Projeto | Unidade de escopo: agrupa repositórios e documentos. Uma conversa nunca mistura projetos |
| Collection | Uma por repositório no Chroma, mais uma de documentos |
| Bronze, prata, ouro | Camadas da ingestão: bruto em disco, ativos no catálogo, chunks e embeddings |
| Golden | Conjunto de 50 perguntas com resposta e ativos de referência |
| Base, RAG, RAG sem A3, Cruzado | As quatro configurações da avaliação |
| Perfil | Configuração versionada do modelo e da política de resposta |

As classes de ativo A1–A5 e os CBBs A1–A3 usam as mesmas letras, e o nome das classes ainda pode mudar. No código, centralize a taxonomia num `Enum` em `dominio/`, para que a renomeação seja uma mudança de uma linha. No texto, escreva sempre "classe A3" ou "CBB A3".

## Manutenção desta skill

Quando uma pendência for resolvida, atualize `references/decisoes.md` e o arquivo que ela afeta, e mude a data de consolidação. As fontes desta versão são a especificação do artefato, o registro de requisitos e o guia de stack, todos de outubro de 2026, mais o guia de orientação de 29/08/2026.
