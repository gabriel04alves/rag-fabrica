# SPEC-040: Persona do usuário: resposta didática para o aluno e técnica para o professor

- **Status:** Abandonada (2026-10-30: fase de finalização; mudaria o tom das respostas avaliadas; trabalho futuro)
- **Tipo:** feat
- **Requisitos:** RF09, RF11, RF06; toca RNF03, RNF04 e RF19
- **CBBs:** B2, Suporte
- **ADRs relacionados:** ADR-0026 (Proposto), ADR-0002, ADR-0025 (Proposto)
- **Depende de:** SPEC-039
- **Marco:** Bônus
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O admin define o tipo de cada usuário, aluno ou professor, e o tipo define implicitamente a persona da resposta. Para o aluno, a resposta é bem didática e livre para ensinar. Para o professor, é mais técnica e direta. A persona escolhe o `Estilo` que o compositor da SPEC-039 já recebe, sem mudar o fluxo multiagente.

Pedido do humano no `/plano` da SPEC-039 (2026-10-25).

## Fora do escopo

- Escolha do modelo e chave de geração por usuário (BYOK, pendência própria).
- Busca na internet (SPEC-041).
- Política de resposta editável além da persona (SPEC-017).
- Persona no modo simples, se a SPEC-039 não for adiante.

## Pronto quando

- [ ] O domínio ganha a `Persona` (aluno, professor) e o `Estilo` técnico; cada persona aponta para um estilo (teste).
- [ ] `usuarios` ganha a persona (migração), com aluno como padrão nas contas novas e nas existentes (teste).
- [ ] O admin define a persona de cada usuário em Admin › Usuários; o caso de uso confere o papel no núcleo (RF11, teste e `AppTest`).
- [ ] O `responder` recebe a persona de quem pergunta, por `Perguntar`, e passa o estilo ao compositor; a consulta registra a persona (RNF03, teste).
- [ ] Na avaliação, a persona é fixa e registrada na rodada (RF19).
- [ ] Passo manual: a mesma pergunta como aluno e como professor, com a diferença de tom anotada.
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Preenchido pelo `/plano`.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Domínio: `Persona` e `Estilo` técnico
- [ ] Migração e porta `Usuarios`
- [ ] Caso de uso e Admin › Usuários
- [ ] Persona no `responder` e no registro
- [ ] Docs

## Verificação

Preenchida pelo `/verificar`.

## Revisão acadêmica

Preenchida pelo `/revisar`.

## Desvios e notas

- Confirmado pelo humano no `/plano` da SPEC-039 (2026-10-25): o admin define o tipo de usuário (aluno ou professor) em Admin › Usuários, e isso define implicitamente a persona da resposta. As instruções de cada estilo ficam fixas no código; editá-las seria a SPEC-017.
- A persona muda o tom da resposta, então pesa na avaliação: decidir no `/plano` da SPEC-010 que persona a rodada usa.
