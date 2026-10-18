# SPEC-014: Acesso dos bolsistas: login Google, papéis e HTTPS

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF11, RNF10, RNF04
- **CBBs:** Suporte
- **ADRs relacionados:** ADR-0002, ADR-0012
- **Depende de:** SPEC-002, SPEC-009, `pendência: Com o Fábio` (avaliação com bolsistas e CEP)
- **Marco:** Avaliação (2026-11-01)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Se a avaliação com bolsistas entrar, eles entram no sistema com a conta Google, num endereço com HTTPS, e veem só as páginas do seu papel. Se a pendência fechar contra, esta spec sai do roadmap como Abandonada.

## Fora do escopo

- Senha própria e convite.
- Permissão por projeto (SPEC-022, ADR-0016).
- O instrumento da avaliação com bolsistas, que é texto do TCC, não código.
- Infraestrutura de nuvem própria.

## Pronto quando

- [ ] O login é feito por `st.login` com Google, e o admin edita a tabela `usuarios` (e-mail, papel, ativo) numa página.
- [ ] Quem não é admin não vê nem executa as páginas de admin: o `st.navigation` as esconde, e o núcleo recusa (RF11, teste e passo manual).
- [ ] Usuário inativo ou fora de `usuarios` não usa o chat (teste).
- [ ] O log de uso guarda id pseudônimo, nunca o e-mail (RNF04, teste).
- [ ] O primeiro acesso registra o consentimento do usuário antes do chat (RNF04).
- [ ] O login com Google funciona no endereço público da Fábrica, com HTTPS (RNF10; passo manual).
- [ ] O segredo do OAuth fica só no `.env` (RNF05).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Tabela `usuarios` e página de edição
- [ ] `st.login` e navegação por papel
- [ ] Consentimento no primeiro acesso
- [ ] HTTPS no Compose

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
