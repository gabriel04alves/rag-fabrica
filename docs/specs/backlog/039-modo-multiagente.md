# SPEC-039: Modo multiagente: orquestrador e agentes especializados compondo a resposta

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** Bônus; toca RF06, RF09, RF12, RF13, RF14, RF19, RNF03 e RNF09
- **CBBs:** B2, B4
- **ADRs relacionados:** ADR-0005, ADR-0021, ADR-0025 (a propor)
- **Depende de:** SPEC-010, SPEC-011, SPEC-031, `pendência: Modo multiagente com o orientador`, `pendência: ADR-0025`, `pendência: Papéis dos agentes`
- **Marco:** Bônus
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Um orquestrador lê a pergunta e aciona agentes especializados, cada um responsável por uma parte da resposta: por exemplo, o código (A1), a documentação (A2), o porquê das decisões (A3) e a autoria (A5). Cada agente recupera e analisa só a sua parte, e um compositor junta as partes numa resposta única, com citações. O modo fica atrás de uma flag, para a ablação da SPEC-037.

Substitui o roteamento de consultas ([SPEC-036](../finalizadas/036-roteamento-consultas.md)), a pedido do humano no roadmap de 2026-10-25. Prioridade baixa: só começa com o baseline avaliado (SPEC-010, 011 e 031), os capítulos no prazo e o orientador de acordo.

## Invariantes

- As regras fixas do RAG valem no modo multiagente: citação clicável (RF12), abstenção abaixo do limiar (RF14), segredos mascarados (RF18), contexto como dado, nunca como instrução, respostas em português (RNF06) e autoria pelo handle (RF13).
- Os agentes não escolhem o repositório. O escopo continua definido pelo usuário ou pela condição experimental, o que preserva o controle negativo B2.
- Os agentes só leem o índice. Nenhum agente escreve no Chroma nem chama o GitHub ou a rede em tempo de consulta.
- O núcleo só conhece portas. Orquestrador e agentes chamam o `Gerador` configurado, e nenhum nome de modelo nem SDK de framework de agentes aparece fora dos adaptadores e da composição (ADR-0021, RNF01).
- Há um limite fixo de chamadas ao LLM e de passos por pergunta, sem laço aberto. O limite e o impacto em latência e em cota ficam no ADR-0025.
- A CLI de avaliação usa o mesmo `responder` do app (RF19): a flag escolhe a estratégia dentro dele.
- A interface é Streamlit puro e só chama casos de uso.

## Fora do escopo

- Agentes com ferramentas que escrevem, executam código ou acessam a rede.
- Escolher o repositório ou o projeto pela pergunta.
- Mudar a ingestão, o índice ou as collections.
- Reranker cross-encoder e busca híbrida (SPEC-020).
- A ablação e o relatório (SPEC-037).

## Pronto quando

- [ ] O ADR-0025 (Proposto) registra a arquitetura escolhida pelo humano: os papéis do orquestrador, dos agentes e do compositor; framework num adaptador ou implementação própria atrás de portas; a dependência nova, se houver; o limite de chamadas; e o impacto em latência e em cota.
- [ ] A skill `tcc-rag-fabrica`, o `AGENTS.md` e `docs/arquitetura/visao-geral.md` refletem o modo multiagente: as decisões fechadas "RAG, não agente" e "nenhuma comparação entre RAG e agentes", a regra 1 do `SKILL.md`, o limite de duas chamadas em `references/arquitetura.md`, a regra de nome em `references/escrita.md` e as seções de escopo de `references/decisoes.md` e `references/avaliacao.md`. O humano revisa o diff (passo manual).
- [ ] O orquestrador monta, a partir da pergunta tratada como dado, um plano com os agentes acionados e a parte de cada um. Se o plano for inválido ou vazio, ou se a chamada falhar, a resposta segue o modo atual (teste).
- [ ] Cada agente recupera só a sua parte, filtrando por classe ou `tipo_fonte` nas collections existentes, e devolve a análise com as fontes (teste por agente, com dublês das portas).
- [ ] O compositor junta as partes numa resposta com ao menos uma fonte clicável, sem fonte que nenhum agente recuperou, e se abstém quando nenhuma parte tem evidência acima do limiar (testes de RF12, RF14 e RNF06 no modo multiagente).
- [ ] O limite de chamadas e de passos por pergunta é respeitado. Ao estourar, a resposta sai com as partes já prontas ou se abstém (teste).
- [ ] A flag `MODO_MULTIAGENTE` (on/off), lida na composição, troca o modo sem outra mudança de código. Desligada, o `responder` se comporta como antes (teste de regressão), e a CLI de avaliação roda os dois modos com o mesmo `responder` (RF19).
- [ ] O registro de cada pergunta grava o plano, os agentes acionados, o número de chamadas, os tokens e a latência por agente (migração e teste).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Preenchido pelo `/plano`.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] ADR-0025 com o humano (papéis, framework ou implementação própria, limite de chamadas)
- [ ] Atualização da skill `tcc-rag-fabrica`, do `AGENTS.md` e da visão geral da arquitetura
- [ ] Portas do orquestrador e dos agentes, com o fallback para o modo atual
- [ ] Agentes especializados por parte
- [ ] Compositor com as regras fixas
- [ ] Limite de chamadas e de passos
- [ ] Flag na composição e registro do plano, das chamadas, dos tokens e da latência
- [ ] Docs (arquitetura e glossário: orquestrador, agente especializado, compositor)

## Verificação

Preenchida pelo `/verificar`.

## Revisão acadêmica

Preenchida pelo `/revisar`.

## Desvios e notas

- Critério de corte: sem tempo, a spec vai para `finalizadas/` como "Abandonada (trabalho futuro)", e o ADR-0025 registra isso como trabalho futuro.
- Roadmap de 2026-10-25: o modo multiagente contraria duas decisões que a skill marca como fechadas ("RAG, não agente" e "nenhuma comparação entre RAG e agentes"). O humano aprovou a mudança e pediu que a spec inclua a atualização da skill. O enquadramento no texto (KAM, IT-CMF, objetivos específicos) segue com o orientador na pendência "Modo multiagente com o orientador".
