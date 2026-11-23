---
name: tcc-rag-fabrica
description: Contexto e regras do TCC de Gabriel Alves (BSI, IFC Araquari), um RAG agêntico para a gestão do conhecimento técnico da Fábrica de Software, orientado pela capacidade Knowledge Management (KM) do IT-CMF, que substituiu a KAM, e conduzido por DSR. Use sempre que a tarefa tocar o repositório do artefato ou o texto do TCC, mesmo sem citar o TCC, como implementar ou revisar ingestão, índice, busca, modo agêntico (orquestrador, especialistas, compositor, verificador), chat Streamlit, páginas de admin, worker, avaliação com RAGAS ou golden dataset; planejar specs no /roadmap, /plano ou /revisar; escrever ADRs; decidir se algo entra no escopo; traduzir códigos de CBB da KAM para o KM; usar a taxonomia A1–A5; ou responder dúvidas sobre objetivos, requisitos, arquitetura, avaliação e decisões do trabalho.
---

# TCC: RAG agêntico para a gestão do conhecimento da Fábrica de Software

Esta skill dá o contexto do TCC para que cada decisão de código ou de texto sirva à pesquisa. O sistema não é um chatbot sobre repositórios. É a instanciação de um método, o rastreio CBB → requisito → funcionalidade → métrica, e é avaliado por esse método. Tudo o que for construído precisa caber nessa cadeia.

Consolidado em 31/10/2026, depois do roadmap de 30/10 (segundo), e revisto em 22/11/2026 na avaliação (roadmap de 22/11, segundo) e da troca da KAM pelo KM no repositório. Esta skill dá o porquê acadêmico. Nos conceitos (IT-CMF, KAM e KM, relação de cada CBB com o artefato, taxonomia, condições de avaliação, convenções de escrita) manda o guia canônico `docs/memoria/conceitos.md`, exceto no que ele marca como **[ABERTO]**; leia-o antes de escrever texto do TCC ou de revisar documentos. Nos detalhes de implementação mandam os documentos do repositório, nesta ordem: `AGENTS.md`, os ADRs aceitos, a spec ativa, `docs/arquitetura/visao-geral.md` e `docs/requisitos/`. Se divergirem da skill, aponte a divergência em vez de escolher em silêncio.

## O trabalho em um minuto

- **Problema:** a Fábrica de Software do IFC Araquari perde conhecimento com a rotatividade de bolsistas. O que mais se perde é o porquê das decisões.
- **Proposta:** um RAG agêntico que captura, classifica e recupera os ativos de conhecimento técnico dos projetos (código, documentação, issues, PRs, commits e autoria) e responde em linguagem natural, citando as fontes.
- **Enquadramento:**
  - DSR (Peffers et al., 2007);
  - memória organizacional (Walsh e Ungson, 1991; Stein e Zwass, 1995);
  - capacidade Knowledge Management (KM) do IT-CMF, que substituiu a Knowledge Asset Management (KAM) na revisão 18.04;
  - continuidade da linha do orientador, Prof. Fábio Longo de Moura (Moura et al., 2021, que avaliou a BPM).
- **Contribuições (March e Smith, 1995):**
  - constructo: a taxonomia de classes de ativo (Código, Documentação, Decisão, Processo, Autoria), com o critério do tipo de pergunta que o ativo ajuda a responder;
  - método: o rastreio CBB do KM → requisito → funcionalidade → métrica;
  - instanciação: o RAG agêntico executável.
- **Diferencial:** a classe Decisão (A3: issues, PRs, mensagens de commit) guarda o porquê. Um agente de código com checkout local lê código e docs, não lê a classe Decisão nem a Autoria (A5).
- **Fase:** finalização. Restam cerca de 12 h de desenvolvimento; o foco passou para a avaliação, a compreensão do que foi feito e a escrita.
- **Prazos:**
  - marco Avaliação por volta de 05/12/2026 (era 08/11), a confirmar com o orientador;
  - texto com o orientador depois da avaliação (era meados de novembro; nova data com o orientador), porque o regimento exige a versão final 15 dias antes da defesa;
  - defesa em dezembro de 2026. Gabriel aceita concluir até fevereiro de 2027; o calendário está pendente com o orientador.

## O que mudou e o agente precisa saber

| Antes (até 25/10) | Agora |
|---|---|
| KAM do IT-CMF, 11 CBBs (A1–A3, B1–B4, C1–C4) | KM do IT-CMF, 10 CBBs (A1–A4, B1–B6). Desde 31/10, os documentos vivos e o código usam o KM; os registros históricos ficam com a KAM. Leia `references/kam-e-km.md` e `references/km-itcmf.md`, seção 5 |
| "RAG, não agente": no máximo duas chamadas ao LLM | O RAG agêntico é o núcleo e a entrega; o modo simples é só o caminho de queda |
| Ablação entre o modo simples e o agêntico (SPEC-037) | Abandonada em 30/10. A justificativa de desempenho vem da literatura (SPEC-047) |
| Avaliação: Base, RAG, RAG sem A3, Cruzado, 3 rodadas cada | Base, RAG agêntico, agêntico sem A3, Cruzado; uma rodada completa e mais duas do agêntico e do sem A3 |
| Correspondência KAM → KM tratada como 1:1 (KAM B2 → KM B5, C3 → A4, C4 → B4) e "6 CBBs implementados" | Desde 31/10 (guia de conceitos): correspondência conceitual com fusões, divisões e blocos sem equivalente (guia, seção 2.2); o artefato instrumenta, apoia ou dá insumo a CBBs, nunca os implementa (guia, seção 2.3) |

## Regras do trabalho

Cada regra tem um motivo. Se uma tarefa parecer exigir quebrar uma delas, pare e pergunte ao Gabriel em vez de contornar.

1. **O RAG agêntico é o núcleo, em pipeline planejado.**
   - **Como funciona:** um orquestrador planeja; especialistas por classe da taxonomia (código e mapa, documentação, porquê com a linha do tempo, autoria) leem o índice; um compositor junta as partes; um verificador confere e pode pedir uma revalidação. O teto é de 9 chamadas ao LLM por pergunta (ADR-0025 e ADR-0026, Propostos).
   - **Limites:** é implementação própria no núcleo, sem framework de agentes, sem tool calling nativo e sem laço decidido pelo modelo. As ferramentas só leem o índice, são escolhidas no plano e executadas uma vez pelo núcleo. Nenhum agente escolhe o repositório.
   - **Modo simples:** é a queda, quando o plano é inválido ou todos os especialistas falham, ou quando a flag `MODO_MULTIAGENTE` está desligada.
   - **Comparações:** nenhuma entre os modos, nem com agentes de código autônomos.
   - **Mudanças:** acrescentar chamada, papel ou ferramenta exige ADR, porque muda custo, latência, avaliação e enquadramento.
2. **Toda entrega rastreia um requisito e um CBB do KM.** Antes de implementar, ache o RF ou RNF e o CBB que ele atende (`references/requisitos.md`, `docs/requisitos/`) e aplique a lente de decisão de `references/km-itcmf.md`, seção 7. Pedido sem requisito fica fora do escopo até o Gabriel dizer o contrário.
3. **Escreva o sistema junto do código de CBB, e o verbo certo.** Escreva "KM B5" ou, ao citar o histórico, "KAM C2 (KM B3)"; nunca "B4" sozinho, porque quatro códigos têm sentidos diferentes nos dois sistemas. O artefato **instrumenta** (KM A4, B2, B3, B4 provisório, B5), **apoia** (KM A2) ou dá **insumo** (KM B6 e B1); nunca "implementa" um CBB. Em tabela, o cabeçalho "CBB (KM)" basta. Documentos vivos e código falam KM; specs finalizadas e abandonadas, `docs/contexto/`, ADRs anteriores ao 0030 e migrações aplicadas falam KAM e não se reescrevem (`references/km-itcmf.md`, seção 5). "Suporte" não se usa mais: plataforma é KM A4. Para a taxonomia, escreva "classe A3 (Decisão)" nos documentos técnicos e só o nome da classe no texto do TCC, porque A1–A5 colide com KM A1–A4 e KAM A1–A3.
4. **O núcleo não conhece tecnologia nem modelo.** Usa portas e adaptadores: `dominio/`, `aplicacao/` e `portas/` não importam Streamlit, Chroma, SDK de provedor nem SQLite. Provedor é adaptador e modelo é configuração (ADR-0021); o mapa papel → cadeia `provedor:modelo` fica no perfil versionado (ADR-0028). O import-linter confere.
5. **Só o worker escreve no índice.** O app e a CLI de avaliação só leem o Chroma. A interface enfileira trabalho longo na tabela `jobs`.
6. **A avaliação chama o mesmo `responder` do chat**, com histórico vazio, índice conferido, versão do perfil fixada e sem fallback entre modelos (RF19, ADR-0028). Nunca crie um caminho de resposta paralelo para avaliar.
7. **Reprodutibilidade antes de conveniência.** Toda consulta e toda rodada registram modelo de cada etapa, versão do perfil, hash das instruções, SHAs e ramos indexados. Configuração editável gera versão nova, nunca sobrescreve.
8. **Segredos só no `.env`.** Nenhuma chave no código, em log ou em resposta. Credenciais encontradas nos repositórios são mascaradas antes do embedding (RF18). O ADR-0029, Proposto, quer as chaves de provedor cifradas no SQLite; até ser aceito, vale o `.env`.
9. **Idioma:**
   - português do Brasil em documentação, comentários, docstrings, interface e respostas do sistema;
   - commits e títulos de PR em inglês, no padrão Conventional Commits, com o corpo do PR em português (ADR-0014).
10. **Escopo fechado na finalização.** Nada de nuvem própria (tept e AWS saíram); a entrega roda via Docker Compose na máquina local e, no endereço público, no Fabroku, a plataforma de deploy da Fábrica (SPEC-054, ADR-0033 Proposto). Desde 30/10, ideia nova vira trabalho futuro ou pendência, não spec, salvo pedido do Gabriel.
11. **Escolhas consolidadas, não novidade.** A meta é um trabalho bem elaborado, que sintetize conceitos, não um trabalho inovador. Entre duas opções, prefira a que a literatura justifica.
12. **Conceitos sem atalho (guia, seções 5 e 6).** A Base é piso de referência, não concorrente a superar. O modo simples é queda, nunca linha de base. A ablação sem a classe Decisão tira o conteúdo e o caminho (especialista do porquê, linha do tempo, revalidação), e o texto declara essa confusão de fatores. O Cruzado é controle negativo. A Autoria aponta para o conhecimento tácito, não o captura. Nenhuma afirmação de mudança de nível de maturidade.

## Como trabalhar numa tarefa

1. Leia a referência que a tarefa pede (tabela abaixo); não carregue todas.
2. Em entrega nova, apresente primeiro um plano curto, sem código. Ele traz requisitos e CBBs do KM atendidos, arquivos afetados, a métrica que vai medir a entrega e os critérios de aceite. Gabriel prefere planejar antes de codar; espere o ok antes de editar. No fluxo SDD, isso é o `/plano`.
3. Se esbarrar numa decisão pendente (`docs/memoria/pendencias.md`, resumida em `references/decisoes.md`), siga o padrão registrado, marque com um comentário `PENDENTE:` e cite a pendência no resumo. Não decida sozinho.
4. Entregue código completo e executável, não esqueleto comentado.
5. Ao terminar, diga quais critérios de aceite foram atendidos e quais faltam.

Gabriel tem pouco tempo diário e prazo curto. Comunique de forma direta, com tabelas e listas, e priorize o caminho crítico:

1. golden;
2. SPEC-057 (já, contra saídas falsas) e 058 (a partir de cerca de 01/12);
3. métricas;
4. Caps. 4 e 5.

## Onde está cada coisa

| Precisa de | Leia |
|---|---|
| Termos fixos, relação de cada CBB com o artefato, correspondência KAM → KM corrigida, nomes das classes, papel de cada condição da avaliação, ameaças à validade, inconsistências conhecidas e o protocolo de revisão | `docs/memoria/conceitos.md` (guia canônico; prevalece sobre esta skill) |
| O IT-CMF e o KM, os 10 CBBs, o recorte, a transição no repositório (que arquivo fala KM, qual fala KAM), a lente de decisão, o que afirmar | `references/km-itcmf.md` |
| A diferença entre a KAM e o KM, por que o TCC trocou, a tabela lado a lado dos códigos, a armadilha dos códigos iguais e o reflexo da troca no repositório, na avaliação e no texto | `references/kam-e-km.md` |
| Problema, pergunta de pesquisa, objetivos, DSR, fundamentação, memória organizacional, taxonomia A1–A5, levantamento dos repositórios | `references/contexto-academico.md` |
| Os porquês da stack e da arquitetura, o fluxo agêntico, a ingestão em camadas, o índice | `references/arquitetura.md` (detalhes em `docs/arquitetura/`) |
| RF01–RF20 e RNF01–RNF10 com o CBB do KM, o status e o critério de aceite | `references/requisitos.md` (vigentes em `docs/requisitos/`) |
| Configurações, métricas, golden, juiz e reprodutibilidade | `references/avaliacao.md` (detalhes nas SPEC-057, 058 e 012) |
| Decisões fechadas, propostas e pendentes; fora do escopo; trabalhos futuros; cronograma e ordem de corte | `references/decisoes.md` (vivos em `docs/memoria/pendencias.md` e `docs/specs/README.md`) |
| Escrita no Overleaf: abntex2, citações, chaves bibtex, como escrever o KM e o artefato | `references/escrita.md` |

## Vocabulário

| Termo | Significado aqui |
|---|---|
| IT-CMF | IT Capability Maturity Framework, do Innovation Value Institute (IVI) |
| KM | Knowledge Management, a capacidade crítica do IT-CMF usada no TCC, com 10 CBBs (revisão 18.04 em diante) |
| KAM | Knowledge Asset Management, a capacidade que o KM substituiu (livro de 2016, 11 CBBs). É a origem; só os registros históricos do repositório usam os códigos dela |
| CBB | Capability Building Block: bloco de uma capacidade crítica, avaliado por níveis de maturidade de 1 a 5; não é funcionalidade de software. No KM, o artefato instrumenta A4, B2, B3, B4 (provisório) e B5, apoia A2 e dá insumo para B6 e B1; A3 e B1 são diagnóstico; A1 fica fora |
| Instrumentar (um CBB) | O artefato oferece meio técnico para práticas descritas no CBB. Nunca "implementar o CBB" |
| Classe de ativo | Código (A1), Documentação (A2), Decisão (A3), Processo (A4, só por upload; avaliação em aberto), Autoria (A5). No código: `codigo`, `documentacao`, `raciocinio`, `reunioes`, `autoria` (ADR-0015). Critério: o tipo de pergunta que o ativo ajuda a responder; a regra operacional é a origem e o caminho |
| Ativo e chunk | Ativo é a unidade de origem (arquivo, discussão, commit, autoria, parte de documento); chunk é a janela textual indexada. Não são sinônimos; o recall conta ativos |
| RAG agêntico | O modo multiagente (`MODO_MULTIAGENTE=on`): orquestrador, especialistas por classe, compositor e verificador, teto de 9 chamadas. É o artefato avaliado |
| Modo simples | Uma busca e uma chamada de resposta, mais a reescrita se houver histórico. É só a queda do modo agêntico e configuração alternativa, nunca linha de base nem condição de avaliação |
| `[n]` e `[geral]` | No modo agêntico, a origem de cada afirmação: material da Fábrica, que vira link, ou conhecimento do modelo, que nunca vira fonte (ADR-0026) |
| Projeto | Unidade de escopo: agrupa repositórios e documentos. Pode ser aberto ou restrito (ADR-0016). Uma conversa nunca mistura projetos |
| Collection | Uma por repositório no Chroma, mais uma de documentos |
| Camadas bruta, prata e índice | Bruta: clones e JSON em disco. Prata: ativos classificados na memória do worker. Índice: chunks e vetores no Chroma |
| Golden | 50 perguntas com resposta e ativos de referência, em Painel e Fabroku, escritas pelo Gabriel (`avaliacao/golden.jsonl`, lido e validado pela SPEC-057) |
| Base, agêntico, agêntico sem A3, Cruzado | As quatro configurações da avaliação (SPEC-057), numa rodada única: piso de referência, o artefato, a ablação da classe Decisão e do seu caminho, e o controle negativo |
| Abstenção | Resposta sem evidência suficiente ou recusa pela política, com a origem registrada; não é falha técnica |
| Perfil | Configuração versionada: mapa de modelos por papel, temperatura, top-k, limiar e política de resposta |

## Manutenção desta skill

Se esta skill divergir de `docs/memoria/conceitos.md`, corrija a skill. Se o guia parecer errado, aponte em `docs/memoria/pendencias.md`, sem mudar o guia. Quando uma decisão mudar, atualize `references/decisoes.md` e o arquivo que ela afeta, e mude a data de consolidação. Quando o ADR-0030 for aceito, atualize a seção 5.1 de `references/km-itcmf.md`. Se o orientador mudar um encaixe, mude a seção 3 de `references/kam-e-km.md`, a seção 4 de `references/km-itcmf.md` e a coluna "CBB (KM)" dos documentos vivos. Depois de mexer em documento vivo, rode a conferência da seção 5.5.

Antes de fechar uma alteração, procure termos superados na skill. O comando abaixo deve achar só as menções históricas, nas tabelas de antes e agora e na tradução de códigos:

```sh
grep -rn -E "gemini-embedding|duas chamadas|RAG sem A3|SPEC-037|TERMOS_DIAGRAMA|Codex|tabela .autoria.|checkpoint|ARQUITETURA\.md|DECISOES\.md|Knowledge Asset Management" .claude/skills/tcc-rag-fabrica
```

Também procure as violações do guia de conceitos. Os acertos devem estar só nas linhas que explicam o erro ou citam o histórico:

```sh
grep -rn -i -E "implementad|rua fica|precisa superar|linha de base|baseline|captura.{0,20}tácito|KAM B2.{0,10}KM B5|KAM C3.{0,10}KM A4|KAM C4.{0,10}KM B4" .claude/skills/tcc-rag-fabrica
```

As fontes desta versão são os documentos do repositório na `dev` de 30/10/2026: `AGENTS.md`, `docs/memoria/`, `docs/specs/README.md`, os ADRs e as specs. Também entram o portal do IVI (KM 18.10, consultado em 30/10/2026), o fichário "Ahead no TCC" (28/10/2026) e o guia de consolidação de conceitos (31/10/2026, `docs/memoria/conceitos.md`).
