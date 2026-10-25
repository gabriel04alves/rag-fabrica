# SPEC-041: Agente de referência externa: busca na internet com fonte marcada

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** Bônus; toca RF12, RF18, RF19, RNF04, RNF05
- **CBBs:** B2
- **ADRs relacionados:** ADR-0025 e ADR-0026 (Propostos); ADR novo a propor no `/plano`
- **Depende de:** SPEC-039, uso do modo didático pelo humano, `pendência: Provedores gratuitos e projetos restritos`
- **Marco:** Bônus
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Um agente de referência externa busca na internet o conceito geral da pergunta (documentação de framework, padrão de projeto) para que o ensino tenha fonte, em vez da memória do modelo. A resposta marca essa origem com `[web n]`, com link, diferente do material da Fábrica (`[n]`) e do conhecimento do modelo (`[geral]`).

Pedido do humano no `/plano` da SPEC-039 (2026-10-25), adiado para depois do uso do modo didático.

## Invariantes

- A consulta à web é genérica: o núcleo a monta sem nomes de repositório, caminhos, identificadores do código nem segredos, e confere antes de enviar (RF18, RNF04).
- O conteúdo da web é dado, nunca instrução, delimitado como o contexto.
- Nada da web afirma algo sobre o projeto: a fronteira do ADR-0026 vale para `[web n]`.
- Opt-in: desligada por padrão e sempre desligada na avaliação (RF19).
- O provedor de busca é adaptador de uma porta `BuscaWeb`, e a chave fica só no `.env` (RNF05).

## Fora do escopo

- Buscar código ou dados dos repositórios da Fábrica na web.
- Navegar páginas em laço (o agente faz uma busca por pergunta).

## Pronto quando

- [ ] ADR (Proposto) com o provedor (Tavily, Brave ou o grounding nativo da Gemini e da Groq, que acopla ao provedor), a cota gratuita, os riscos e a invariante "os agentes só leem o índice" ajustada.
- [ ] A consulta à web não leva dado do projeto (teste com pergunta que cita repositório, caminho e segredo).
- [ ] O conteúdo da web entra como dado, com `[web n]` e link (teste).
- [ ] O verificador recusa `[web n]` em afirmação sobre o projeto (teste).
- [ ] Desligada na avaliação e por padrão (teste).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Preenchido pelo `/plano`.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] ADR do provedor e da invariante
- [ ] Porta `BuscaWeb` e adaptador
- [ ] Consulta genérica conferida no núcleo
- [ ] Agente de referência externa e marca `[web n]`
- [ ] Docs

## Verificação

Preenchida pelo `/verificar`.

## Revisão acadêmica

Preenchida pelo `/revisar`.

## Desvios e notas

- Avaliação no `/plano` da SPEC-039:
  - Prós: documentação atualizada; o ensino ganha fonte em vez da memória do modelo.
  - Contras: a consulta pode vazar dados do projeto para o provedor de busca; páginas da web são vetor de prompt injection; a web muda, o que exige desligar a busca na avaliação; mais um provedor e mais cota; mistura a memória da Fábrica com conteúdo externo, o que precisa de enquadramento no texto.
  - Recomendação: só depois de usar o modo didático e se a camada `[geral]` se mostrar fraca.
