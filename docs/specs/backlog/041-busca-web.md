# SPEC-041: Agente de referência externa: busca na internet com fonte marcada

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** Bônus; toca RF12, RF18, RF19, RNF04, RNF05
- **CBBs (KM):** B5
- **ADRs relacionados:** ADR-0025 e ADR-0026 (Propostos); ADR novo a propor no `/plano`
- **Depende de:** SPEC-039, SPEC-035 (ordem do Bônus), uso do modo didático pelo humano, `pendência: Provedores gratuitos e projetos restritos`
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
- Reavaliação no roadmap de 2026-10-30 (segundo), a pedido do humano:
  - Custo: de 3 a 4 h, mais o ADR, que muda a regra "os agentes só leem o índice" do `AGENTS.md` (ADR-0025).
  - Ganho para a tese: nenhum número, porque fica desligada na avaliação (RF19).
  - Ganho no uso: o `[geral]` passa a ter fonte e link, o que deixa o ensino verificável.
  - Risco na banca: contradiz o motivo de a RF05 (livros) sair do escopo ("não é memória organizacional e compete com a A3"). Se entrar, o texto a enquadra como apoio didático opcional, fora da memória da Fábrica.
  - Risco técnico: a limpeza da consulta em texto livre nunca é completa (vazamento de nomes de repositório privado), e páginas da web abrem caminho para prompt injection.
  - Decisão: fica no Bônus, depois da SPEC-035, e só entra se sobrar tempo depois do núcleo; senão vira trabalho futuro.
