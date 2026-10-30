# SPEC-045: Skill e documentos alinhados ao RAG agêntico como núcleo

- **Status:** Concluída (2026-10-30)
- **Tipo:** docs
- **Requisitos:** rastreio CBB → requisito → funcionalidade → métrica (objetivo específico 2); toca RF02, RF07, RF09, RF11, RF14, RF16
- **CBBs:** Suporte
- **ADRs relacionados:** [ADR-0025](../../adr/0025-modo-multiagente-implementacao-propria.md), [ADR-0026](../../adr/0026-resposta-aberta-com-atribuicao-de-origem.md) (Propostos), ADR-0013, ADR-0014, ADR-0016, ADR-0022, ADR-0023, ADR-0028
- **Depende de:** nada. O enquadramento nos objetivos específicos segue com o orientador (`pendência: Modo multiagente com o orientador`), mas não bloqueia
- **Marco:** Texto (meados de novembro de 2026)
- **Branch:** `docs/045-alinhamento-documentos-rag-agentico`
- **PR:** [#50](https://github.com/gabriel04alves/rag-fabrica/pull/50)

## Objetivo

A skill `tcc-rag-fabrica` e os documentos de `docs/` descrevem o artefato como ele é: o RAG agêntico é o núcleo e o foco da entrega, o modo simples é só o caminho de queda, e a avaliação não compara os modos. Assim o Cap. 4 pode ser escrito a partir deles sem repetir afirmações superadas. Roadmap de 2026-10-30 (segundo), decisão do humano: só os ajustes na skill que reflitam isso, nada além.

## Fora do escopo

- Escrever os capítulos do TCC no Overleaf.
- Mudar código, requisitos ou ADRs. Um ADR muda de status só por decisão do humano. Os ADRs antigos (0015, 0025) mantêm o texto de quando foram escritos, inclusive "RAG sem A3" e "duas chamadas".
- Trocar os códigos de CBB da KAM pelos do KM nos documentos vivos, nas docstrings e nas specs: espera o aceite do ADR-0030.
- Docstrings e comentários de `src/` e `tests/`: as menções ao modo simples descrevem o código como ele é.
- A explicação de cada agente e das escolhas finas (SPEC-047).
- Editar `docs/contexto/`.

## Pronto quando

- [x] A regra 1 da skill e o `references/decisoes.md` descrevem o RAG agêntico como núcleo, com o modo simples como queda, e tiram a ablação entre os modos (SPEC-037 abandonada).
- [x] O `references/avaliacao.md` da skill traz as quatro configurações da SPEC-010 (Base, agêntico, agêntico sem A3, Cruzado), as repetições decididas e as métricas que ficaram nas SPEC-031, 011 e 012.
- [x] O `references/decisoes.md` da skill traz o cronograma e a ordem de corte do roadmap de 2026-10-30 (segundo), e não mais a busca híbrida como primeiro corte.
- [x] Cada pendência de "skill desatualizada" de `pendencias.md` fica fechada com a data: embedder, checkpoint, RF07, RF09, RF14, RF16, RF02, permissão por projeto, camada prata, autoria, Codex e regra 9 dos commits. A classe A4 entra só se o ADR-0022 for aceito. Conferência: o `grep` pelos termos superados na skill (comando no fim do `SKILL.md`) só acha ocorrências na tabela "Superado → atual" ou em frases que negam o termo; cada ocorrência é lida e listada na Verificação. *(Ajustado no `/plano`: a skill nova cita os termos superados de propósito, para dizer que estão superados, então "não acha nada" não é atingível.)*
- [x] O `glossario.md` traz a definição dos códigos de CBB (B2, B3, B4, C1, C2, C4) e os termos do modo agêntico que faltarem.
- [x] *(Novo no `/plano`, pedido do humano: "refletir as novas diretrizes no restante do projeto".)* Fora da skill, os documentos vivos não afirmam mais o que a skill marcou como superado: "RAG, não agente" com duas chamadas como regra geral, a ablação "RAG sem A3" e a configuração RAG simples na rodada, a busca híbrida e o MCP como bônus pendentes. Conferência: `grep -rnE "RAG, não agente|RAG sem A3|RAG simples|cinco configura|Busca híbrida \(BM25" AGENTS.md README.md docs/processo docs/arquitetura docs/requisitos docs/memoria/glossario.md docs/memoria/pendencias.md` só acha histórico datado ou nome de pendência, listado na Verificação.
- [x] *(Novo no `/plano`.)* `temp/` está no `.gitignore` e nenhum arquivo dela entra no Git.

## Plano

**Situação ao abrir a entrega.** O humano trouxe em `temp/` a skill reescrita e os documentos que ela toca. O conteúdo é idêntico, arquivo por arquivo, ao dos três commits que já estavam na branch remota `docs/045-alinhamento-documentos-rag-agentico` (feitos em 2026-10-30, numa sessão fora dos commands): `5a29f24` (skill), `2b809fb` (ADR-0030, glossário, pendências) e `7294426` (`/revisar` e linha da skill no `AGENTS.md`). O `/plano` apoiou a branch local nesses commits, sem duplicá-los; "colocar o conteúdo de `temp/` no projeto" já está feito por eles. Os critérios 1 a 5 são conferidos no `/verificar` contra esses commits.

**O que falta: o restante do projeto com as diretrizes novas.** As diretrizes são as da skill nova: o RAG agêntico é o núcleo e o modo simples é a queda; a avaliação tem quatro configurações (Base, RAG agêntico, agêntico sem A3, Cruzado) e não compara os modos; busca híbrida, MCP e ablação por etapa são trabalho futuro; o referencial é o KM do IT-CMF, com os códigos da KAM mantidos nos documentos até o aceite do ADR-0030 e o sistema escrito junto do código em toda saída nova. Só documentos; nenhum módulo, porta, tabela ou contrato do import-linter muda.

| Arquivo | Divergência achada | Ajuste |
| --- | --- | --- |
| `docs/processo/fluxo-de-entrega.md` (l. 69–70) | Resumo do `/revisar` com "RAG, não agente: no máximo duas chamadas" e a ablação "RAG sem A3" | Igualar aos itens 1, 3 e 4 do `/revisar` novo: teto de 9 chamadas, sem tool calling nem framework, simples como queda; "agêntico sem A3"; CBB do KM no rastreio |
| `docs/arquitetura/visao-geral.md` ("Fluxo de uma pergunta", l. 146) | Abre pelo modo simples, como se fosse o caminho principal | Abrir pelo modo agêntico, o padrão e o núcleo; o modo simples descrito como queda e como `MODO_MULTIAGENTE=off`. Os passos numerados não mudam, porque descrevem o código |
| `docs/memoria/glossario.md` (Modo multiagente) | "o oposto é o modo simples" | "o modo simples é a queda", com link ao termo RAG agêntico |
| `docs/requisitos/funcionais.md` (Bônus) | Busca híbrida "entra se o núcleo fechar até 25/10" e MCP como bônus | Passam para trabalho futuro, com a SPEC abandonada. Nenhum RF muda: a seção não é requisito |
| `docs/arquitetura/analise-modelos.md` (l. 99–117) | Estimativa da rodada com cinco configurações, RAG simples e 3 rodadas | Nota datada no topo da seção: a rodada mudou para quatro configurações e 1 completa mais 2 do agêntico e do sem A3 (SPEC-010); a conta é refeita na SPEC-010. A análise fica como registro |
| `docs/memoria/pendencias.md` (itens "Gerador final igual", "Classes presentes", "Linha do tempo na classe A3", "RAG sem A3 no modo multiagente") | Citam a configuração RAG simples e a ablação "RAG sem A3" | Nota "SPEC-045 (2026-10-30)" com o nome atual da configuração; nenhuma pendência é fechada nem decidida, e o título da pendência fica, porque a SPEC-010 a cita pelo nome |
| `README.md` | Já diz que `MODO_MULTIAGENTE=on` é o padrão | Só conferir; muda se a leitura achar afirmação superada |

**Rastreio.** Serve ao objetivo específico 2 (rastreio CBB → requisito → funcionalidade → métrica) e ao Cap. 4: o texto sai de documentos coerentes entre si. CBB: Suporte (KAM), A4 no KM. Nenhuma métrica da avaliação muda.

**Verificação.** Os dois `grep` dos critérios, com cada ocorrência lida e classificada; `git check-ignore temp/` e `git ls-files temp` vazio; `uv run pytest` e `uv run lint-imports` só para confirmar que nada fora de `docs/` mudou.

**Riscos.**

- O ADR-0030 e a regra 1 nova da skill ainda dependem do orientador (pendências "Com o Fábio, KM no lugar da KAM" e "Modo multiagente com o orientador"). Se ele recusar, a skill e estes ajustes voltam; por isso os documentos vivos mantêm os códigos da KAM.
- Os três commits da branch vieram de uma sessão fora dos commands. O `/revisar` deve olhar o diff inteiro (`git diff dev...HEAD`), não só os commits desta sessão.
- A skill carregada pelo harness numa sessão aberta antes do merge pode ser a versão antiga em cache: confira o arquivo, não a memória da sessão.

## Tarefas

- [x] Levantar as divergências entre a skill e `docs/` (lista das pendências) (`5a29f24`, sessão de 2026-10-30)
- [x] Atualizar `references/` e o `SKILL.md` da skill, com `references/km-itcmf.md` novo (`5a29f24`)
- [x] Atualizar o `glossario.md`, propor o ADR-0030 e fechar as pendências em `pendencias.md` (`2b809fb`)
- [x] Ajustar o `/revisar` e a linha da skill no `AGENTS.md` (`7294426`)
- [x] Alinhar `docs/processo/fluxo-de-entrega.md` ao `/revisar` novo
- [x] Alinhar a visão geral e o glossário: o modo agêntico como núcleo e o simples como queda
- [x] Passar a busca híbrida e o MCP de Bônus para trabalho futuro em `docs/requisitos/funcionais.md`
- [x] Nota datada em `docs/arquitetura/analise-modelos.md` e notas nas pendências que citam RAG simples e "RAG sem A3"

## Verificação

2026-10-30, commit `e1318e2`.

| Critério | Como | Resultado |
| --- | --- | --- |
| Regra 1 e `decisoes.md`: agêntico como núcleo, simples como queda, sem ablação | Leitura de `SKILL.md` (tabela "Superado → atual") e `decisoes.md` l. 26 | Passou |
| `avaliacao.md`: quatro configurações, repetições, métricas das SPEC-031, 011 e 012 | Leitura de l. 20–66 | Passou |
| `decisoes.md`: cronograma e ordem de corte novos, sem a busca híbrida como primeiro corte | Seção 6 (l. 135–156); a busca híbrida só aparece como abandonada (l. 122) | Passou |
| Pendências de "skill desatualizada" fechadas; grep da skill | 12 linhas "Fechada em 2026-10-30" em `pendencias.md`; A4 e regra 9 seguem abertas de propósito (ADR-0022 e ADR-0014 Propostos). O grep achou 14 ocorrências, todas lidas: tabela "Superado → atual" e frases que negam o termo (SKILL l. 37–39, avaliacao l. 25 e 135, contexto-academico l. 106, decisoes l. 26 e 55, arquitetura l. 142 "Sem checkpoint"), a definição de KAM/KM (SKILL l. 19 e 97, km-itcmf l. 5, escrita l. 75) e o próprio comando (SKILL l. 117) | Passou |
| `glossario.md`: CBB, códigos KAM e KM, RAG agêntico | Leitura das linhas novas | Passou |
| Grep dos documentos vivos | 12 ocorrências, todas lidas: nota da SPEC-045 e tabela antiga de `analise-modelos.md` (registro, sob a nota), item da busca híbrida em "Trabalho futuro", e 7 pendências (nome da pendência ou nota da SPEC-045) | Passou |
| `temp/` fora do Git | `git check-ignore temp/` imprime `temp/`; `git ls-files temp` vazio | Passou |

```
uv run pytest -q   -> 1383 passed, 4 deselected, 5 warnings in 58.30s
uv run lint-imports -> Contracts: 9 kept, 0 broken.
```

## Revisão acadêmica

2026-10-30, commit `c6f5585`.

- **CBBs atendidos:** KAM Suporte (KM A4); a entrega não implementa CBB, alinha os documentos que sustentam o rastreio CBB → requisito → funcionalidade → métrica.
- **Objetivo e DSR:** objetivo específico 2 (rastreio), etapa de comunicação da DSR, em preparação do Cap. 4. Toca também o enquadramento dos objetivos 1 e 6 pelo ADR-0030 (Proposto).
- **Passaram sem ressalva:** métrica (nenhuma muda), RAG agêntico planejado (só texto, teto de 9 mantido), taxonomia e A3, avaliação pelo mesmo `responder`, reprodutibilidade e segredos, prazo (datas e ordem de corte da skill batem com o roadmap).

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| 11. A nota da pendência "Gerador final igual" diz que o ponto vale para "Base e Cruzado", mas o Cruzado é o agêntico sobre outro projeto e compõe com o mesmo modelo; só a Base usa o modelo do perfil | Aceito como está, por decisão do humano | A nota segue imprecisa; ao tratar a pendência na SPEC-010, ler como "Base contra as demais configurações" |
| 1. `CBBs: Suporte` na spec sem o sistema | Aceito como está: a KAM vale até o ADR-0030 | Spec inalterada |
| 7. ADR-0030 e troca de referencial numa spec que dizia não mudar ADRs | Registrado como pendência | `pendencias.md`: "ADR-0030 dentro da SPEC-045" |

**Para o texto:** a tabela "Superado → atual" da skill e as quatro configurações da avaliação são o que o Cap. 4 pode afirmar hoje. O modo simples entra só como queda, sem comparação entre os modos; a justificativa de desempenho vem da literatura (SPEC-047). Pergunta provável da banca: por que o KM, e não a KAM do livro de 2016, e por que a fonte do KM é literatura cinzenta (portal do IVI e white paper). Depende do aval do orientador.

## Desvios e notas

- Criada no roadmap de 2026-10-25 (segundo). Só mexe em documentos e cabe numa sessão com pouco recurso de máquina.
- Roadmap de 2026-10-30 (segundo): virou a primeira entrega, enxuta. Saíram o critério do enquadramento com o orientador (fica na pendência) e a conferência lado a lado dos RF06, RF12 e RF14 (vai para a SPEC-047). Entraram o agêntico como núcleo e o RF09 na skill.
- 2026-10-30, pedido do humano numa sessão fora do fluxo de commands: a entrega também leva a troca do referencial da KAM pelo KM do IT-CMF.
  - **Na skill:** `references/km-itcmf.md` (novo) explica o IT-CMF, o KM, os 10 CBBs, o recorte, a tradução dos códigos da KAM e a lente de decisão para código. Os demais arquivos da skill passam a usar o KM.
  - **No repositório:** o [ADR-0030](../../adr/0030-km-no-lugar-da-kam.md) (Proposto) registra a correspondência. O glossário define os códigos dos dois sistemas, e o critério do glossário fica atendido com eles.
  - **Fora da skill:** o item 3 do `/revisar`, que ainda conferia "no máximo duas chamadas", passou a conferir o teto do modo agêntico; a linha da skill no `AGENTS.md` foi ajustada.
  - **Ficou de fora:** a troca dos códigos de CBB nos documentos vivos, que espera o aceite do ADR-0030.
  - **Classe A4:** a skill a descreve só pelo upload, com o ADR-0022 Proposto; a pendência segue aberta até o aceite.
- `/implementar` (2026-10-30): duas pendências fora da lista do plano também citavam a RAG simples ou o "RAG sem A3" ("Gerador" e "Com o Fábio, classe A3 fraca") e ganharam a mesma nota. O `README.md` foi conferido e não mudou: já diz que `MODO_MULTIAGENTE=on` é o padrão.
