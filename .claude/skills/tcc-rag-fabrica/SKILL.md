---
name: tcc-rag-fabrica
description: Contexto e regras do TCC de Gabriel Alves (BSI, IFC Araquari), um RAG agêntico para a gestão do conhecimento técnico da Fábrica de Software, orientado pela capacidade Knowledge Management (KM) do IT-CMF, que substituiu a KAM, e conduzido por DSR. Use sempre que a tarefa tocar o repositório do artefato ou o texto do TCC, mesmo sem citar o TCC, como implementar ou revisar ingestão, índice, busca, modo agêntico (orquestrador, especialistas, compositor, verificador), chat Streamlit, páginas de admin, worker, avaliação com RAGAS ou golden dataset; planejar specs no /roadmap, /plano ou /revisar; escrever ADRs; decidir se algo entra no escopo; traduzir códigos de CBB da KAM para o KM; usar a taxonomia A1–A5; ou responder dúvidas sobre objetivos, requisitos, arquitetura, avaliação e decisões do trabalho.
---

# TCC: RAG agêntico para a gestão do conhecimento da Fábrica de Software

Esta skill dá o contexto do TCC para que cada decisão de código ou de texto sirva à pesquisa. O sistema não é um chatbot sobre repositórios. É a instanciação de um método, o rastreio CBB → requisito → funcionalidade → métrica, e é avaliado por esse método. Tudo o que for construído precisa caber nessa cadeia.

Consolidado em 31/10/2026, depois do roadmap de 30/10 (segundo) e da troca da KAM pelo KM no repositório. Esta skill dá o porquê acadêmico. Nos detalhes de implementação mandam os documentos do repositório, nesta ordem: `AGENTS.md`, os ADRs aceitos, a spec ativa, `docs/arquitetura/visao-geral.md` e `docs/requisitos/`. Se divergirem da skill, aponte a divergência em vez de escolher em silêncio.

## O trabalho em um minuto

- **Problema:** a Fábrica de Software do IFC Araquari perde conhecimento com a rotatividade de bolsistas. O que mais se perde é o porquê das decisões.
- **Proposta:** um RAG agêntico que captura, classifica e recupera os ativos de conhecimento técnico dos projetos (código, documentação, issues, PRs, commits e autoria) e responde em linguagem natural, citando as fontes.
- **Enquadramento:**
  - DSR (Peffers et al., 2007);
  - memória organizacional (Walsh e Ungson, 1991; Stein e Zwass, 1995);
  - capacidade Knowledge Management (KM) do IT-CMF, que substituiu a Knowledge Asset Management (KAM) na revisão 18.04;
  - continuidade da linha do orientador, Prof. Fábio Longo de Moura (Moura et al., 2021, que avaliou a BPM).
- **Contribuições (March e Smith, 1995):**
  - constructo: a taxonomia de ativos A1–A5;
  - método: o rastreio CBB do KM → requisito → funcionalidade → métrica;
  - instanciação: o sistema.
- **Diferencial:** a classe A3 (issues, PRs, mensagens de commit) guarda o porquê. Um agente de código com checkout local lê código e docs, não lê a A3 nem a proveniência (classe A5).
- **Fase:** finalização. Restam cerca de 12 h de desenvolvimento; o foco passou para a avaliação, a compreensão do que foi feito e a escrita.
- **Prazos:**
  - marco Avaliação por volta de 08/11/2026, a confirmar com o orientador;
  - texto com o orientador em meados de novembro, porque o regimento exige a versão final 15 dias antes da defesa;
  - defesa em dezembro de 2026. Gabriel aceita concluir até fevereiro de 2027; o calendário está pendente com o orientador.

## O que mudou e o agente precisa saber

| Antes (até 25/10) | Agora |
|---|---|
| KAM do IT-CMF, 11 CBBs (A1–A3, B1–B4, C1–C4) | KM do IT-CMF, 10 CBBs (A1–A4, B1–B6). Desde 31/10, os documentos vivos e o código usam o KM; os registros históricos ficam com a KAM. Leia `references/kam-e-km.md` e `references/km-itcmf.md`, seção 5 |
| "RAG, não agente": no máximo duas chamadas ao LLM | O RAG agêntico é o núcleo e a entrega; o modo simples é só o caminho de queda |
| Ablação entre o modo simples e o agêntico (SPEC-037) | Abandonada em 30/10. A justificativa de desempenho vem da literatura (SPEC-047) |
| Avaliação: Base, RAG, RAG sem A3, Cruzado, 3 rodadas cada | Base, RAG agêntico, agêntico sem A3, Cruzado; uma rodada completa e mais duas do agêntico e do sem A3 |

## Regras do trabalho

Cada regra tem um motivo. Se uma tarefa parecer exigir quebrar uma delas, pare e pergunte ao Gabriel em vez de contornar.

1. **O RAG agêntico é o núcleo, em pipeline planejado.**
   - **Como funciona:** um orquestrador planeja; especialistas por classe da taxonomia (código e mapa, documentação, porquê com a linha do tempo, autoria) leem o índice; um compositor junta as partes; um verificador confere e pode pedir uma revalidação. O teto é de 9 chamadas ao LLM por pergunta (ADR-0025 e ADR-0026, Propostos).
   - **Limites:** é implementação própria no núcleo, sem framework de agentes, sem tool calling nativo e sem laço decidido pelo modelo. As ferramentas só leem o índice, são escolhidas no plano e executadas uma vez pelo núcleo. Nenhum agente escolhe o repositório.
   - **Modo simples:** é a queda, quando o plano é inválido ou todos os especialistas falham, ou quando a flag `MODO_MULTIAGENTE` está desligada.
   - **Comparações:** nenhuma entre os modos, nem com agentes de código autônomos.
   - **Mudanças:** acrescentar chamada, papel ou ferramenta exige ADR, porque muda custo, latência, avaliação e enquadramento.
2. **Toda entrega rastreia um requisito e um CBB do KM.** Antes de implementar, ache o RF ou RNF e o CBB que ele atende (`references/requisitos.md`, `docs/requisitos/`) e aplique a lente de decisão de `references/km-itcmf.md`, seção 7. Pedido sem requisito fica fora do escopo até o Gabriel dizer o contrário.
3. **Escreva o sistema junto do código de CBB.** Escreva "KM B5" ou, ao citar o histórico, "KAM C4 (KM B4)"; nunca "B4" sozinho, porque quatro códigos têm sentidos diferentes nos dois sistemas. Em tabela, o cabeçalho "CBB (KM)" basta. Documentos vivos e código falam KM; specs finalizadas e abandonadas, `docs/contexto/`, ADRs anteriores ao 0030 e migrações aplicadas falam KAM e não se reescrevem (`references/km-itcmf.md`, seção 5). "Suporte" não se usa mais: plataforma é KM A4. Para a taxonomia, escreva "classe A3", nunca "A3" sozinho.
4. **O núcleo não conhece tecnologia nem modelo.** Usa portas e adaptadores: `dominio/`, `aplicacao/` e `portas/` não importam Streamlit, Chroma, SDK de provedor nem SQLite. Provedor é adaptador e modelo é configuração (ADR-0021); o mapa papel → cadeia `provedor:modelo` fica no perfil versionado (ADR-0028). O import-linter confere.
5. **Só o worker escreve no índice.** O app e a CLI de avaliação só leem o Chroma. A interface enfileira trabalho longo na tabela `jobs`.
6. **A avaliação chama o mesmo `responder` do chat**, com histórico vazio, índice conferido, versão do perfil fixada e sem fallback entre modelos (RF19, ADR-0028). Nunca crie um caminho de resposta paralelo para avaliar.
7. **Reprodutibilidade antes de conveniência.** Toda consulta e toda rodada registram modelo de cada etapa, versão do perfil, hash das instruções, SHAs e ramos indexados. Configuração editável gera versão nova, nunca sobrescreve.
8. **Segredos só no `.env`.** Nenhuma chave no código, em log ou em resposta. Credenciais encontradas nos repositórios são mascaradas antes do embedding (RF18). O ADR-0029, Proposto, quer as chaves de provedor cifradas no SQLite; até ser aceito, vale o `.env`.
9. **Idioma:**
   - português do Brasil em documentação, comentários, docstrings, interface e respostas do sistema;
   - commits e títulos de PR em inglês, no padrão Conventional Commits, com o corpo do PR em português (ADR-0014).
10. **Escopo fechado na finalização.** Nada de nuvem própria (tept e AWS saíram); a entrega roda via Docker Compose. Desde 30/10, ideia nova vira trabalho futuro ou pendência, não spec, salvo pedido do Gabriel.
11. **Escolhas consolidadas, não novidade.** A meta é um trabalho bem elaborado, que sintetize conceitos, não um trabalho inovador. Entre duas opções, prefira a que a literatura justifica.

## Como trabalhar numa tarefa

1. Leia a referência que a tarefa pede (tabela abaixo); não carregue todas.
2. Em entrega nova, apresente primeiro um plano curto, sem código. Ele traz requisitos e CBBs do KM atendidos, arquivos afetados, a métrica que vai medir a entrega e os critérios de aceite. Gabriel prefere planejar antes de codar; espere o ok antes de editar. No fluxo SDD, isso é o `/plano`.
3. Se esbarrar numa decisão pendente (`docs/memoria/pendencias.md`, resumida em `references/decisoes.md`), siga o padrão registrado, marque com um comentário `PENDENTE:` e cite a pendência no resumo. Não decida sozinho.
4. Entregue código completo e executável, não esqueleto comentado.
5. Ao terminar, diga quais critérios de aceite foram atendidos e quais faltam.

Gabriel tem pouco tempo diário e prazo curto. Comunique de forma direta, com tabelas e listas, e priorize o caminho crítico:

1. golden;
2. SPEC-048, 049, 004 e 010;
3. métricas;
4. Caps. 4 e 5.

## Onde está cada coisa

| Precisa de | Leia |
|---|---|
| O IT-CMF e o KM, os 10 CBBs, o recorte, a transição no repositório (que arquivo fala KM, qual fala KAM), a lente de decisão, o que afirmar | `references/km-itcmf.md` |
| A diferença entre a KAM e o KM, por que o TCC trocou, a tabela lado a lado dos códigos, a armadilha dos códigos iguais e o reflexo da troca no repositório, na avaliação e no texto | `references/kam-e-km.md` |
| Problema, pergunta de pesquisa, objetivos, DSR, fundamentação, memória organizacional, taxonomia A1–A5, levantamento dos repositórios | `references/contexto-academico.md` |
| Os porquês da stack e da arquitetura, o fluxo agêntico, a ingestão em camadas, o índice | `references/arquitetura.md` (detalhes em `docs/arquitetura/`) |
| RF01–RF19 e RNF01–RNF10 com o CBB do KM, o status e o critério de aceite | `references/requisitos.md` (vigentes em `docs/requisitos/`) |
| Configurações, métricas, golden, juiz e reprodutibilidade | `references/avaliacao.md` (detalhes nas SPEC-004, 010, 031, 011 e 012) |
| Decisões fechadas, propostas e pendentes; fora do escopo; trabalhos futuros; cronograma e ordem de corte | `references/decisoes.md` (vivos em `docs/memoria/pendencias.md` e `docs/specs/README.md`) |
| Escrita no Overleaf: abntex2, citações, chaves bibtex, como escrever o KM e o artefato | `references/escrita.md` |

## Vocabulário

| Termo | Significado aqui |
|---|---|
| IT-CMF | IT Capability Maturity Framework, do Innovation Value Institute (IVI) |
| KM | Knowledge Management, a capacidade crítica do IT-CMF usada no TCC, com 10 CBBs (revisão 18.04 em diante) |
| KAM | Knowledge Asset Management, a capacidade que o KM substituiu (livro de 2016, 11 CBBs). É a origem; só os registros históricos do repositório usam os códigos dela |
| CBB | Capability Building Block. No KM: implementados A2, A4, B2, B3, B4, B5; diagnosticados A3, B1, B6; fora A1 |
| Classe de ativo | A1 executável, A2 documentação deliberada, A3 registro de decisão, A4 processo (só por upload), A5 proveniência. No código: `codigo`, `documentacao`, `raciocinio`, `reunioes`, `autoria` (ADR-0015) |
| RAG agêntico | O modo multiagente (`MODO_MULTIAGENTE=on`): orquestrador, especialistas por classe, compositor e verificador, teto de 9 chamadas. É o artefato avaliado |
| Modo simples | Uma busca e uma chamada de resposta, mais a reescrita se houver histórico. Hoje é só a queda do modo agêntico |
| `[n]` e `[geral]` | No modo agêntico, a origem de cada afirmação: material da Fábrica, que vira link, ou conhecimento do modelo, que nunca vira fonte (ADR-0026) |
| Projeto | Unidade de escopo: agrupa repositórios e documentos. Pode ser aberto ou restrito (ADR-0016). Uma conversa nunca mistura projetos |
| Collection | Uma por repositório no Chroma, mais uma de documentos |
| Camadas bruta, prata e índice | Bruta: clones e JSON em disco. Prata: ativos classificados na memória do worker. Índice: chunks e vetores no Chroma |
| Golden | 50 perguntas com resposta e ativos de referência, escritas pelo Gabriel no formato da SPEC-004 |
| Base, agêntico, agêntico sem A3, Cruzado | As quatro configurações da avaliação (SPEC-010) |
| Perfil | Configuração versionada: mapa de modelos por papel, temperatura, top-k, limiar e política de resposta |

## Manutenção desta skill

Quando uma decisão mudar, atualize `references/decisoes.md` e o arquivo que ela afeta, e mude a data de consolidação. Quando o ADR-0030 for aceito, atualize a seção 5.1 de `references/km-itcmf.md`. Se o orientador mudar um encaixe, mude a seção 3 de `references/kam-e-km.md`, a seção 4 de `references/km-itcmf.md` e a coluna "CBB (KM)" dos documentos vivos. Depois de mexer em documento vivo, rode a conferência da seção 5.5.

Antes de fechar uma alteração, procure termos superados na skill. O comando abaixo deve achar só as menções históricas, nas tabelas de antes e agora e na tradução de códigos:

```sh
grep -rn -E "gemini-embedding|duas chamadas|RAG sem A3|SPEC-037|TERMOS_DIAGRAMA|Codex|tabela .autoria.|checkpoint|ARQUITETURA\.md|DECISOES\.md|Knowledge Asset Management" .claude/skills/tcc-rag-fabrica
```

As fontes desta versão são os documentos do repositório na `dev` de 30/10/2026: `AGENTS.md`, `docs/memoria/`, `docs/specs/README.md`, os ADRs e as specs. Também entram o portal do IVI (KM 18.10, consultado em 30/10/2026) e o fichário "Ahead no TCC" (28/10/2026).
