# SPEC-028: Gestão dos projetos: renomear, editar repositórios e remover

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF01, RF11 (papel de admin no núcleo)
- **CBBs:** B3, C1
- **ADRs relacionados:** ADR-0016
- **Depende de:** SPEC-002
- **Marco:** Núcleo (2026-10-25)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O admin mantém os projetos depois de criados: renomeia, acrescenta e tira repositórios e remove o projeto pela página Admin › Projetos. Completa o RF01, que na SPEC-002 só criava e associava, e mantém a segregação por projeto (B3) fiel à organização.

## Fora do escopo

- Apagar collections, o estado de ingestão ou a camada bruta de um repositório: remover um projeto só desfaz as associações, e o índice fica intacto (remover repositório é a SPEC-005).
- Permissão por projeto, aberto ou restrito (SPEC-022).
- Histórico de conversa por projeto e limpar a conversa ao trocar de projeto (SPEC-007).
- Disparar ingestão a partir da página de projetos (Inventário e SPEC-005).

## Pronto quando

- [ ] O admin renomeia um projeto; nome vazio ou já usado é recusado com mensagem (teste do caso de uso e `AppTest`).
- [ ] O admin acrescenta e tira repositórios de um projeto, e o seletor de escopo do chat passa a mostrar a nova composição (teste de `EscopoDoProjeto` e `AppTest`).
- [ ] O admin remove um projeto depois de confirmar por checkbox, sem diálogo do navegador; o projeto some do seletor, e as collections dos repositórios continuam no índice (teste).
- [ ] Os casos de uso de editar e remover conferem o papel de admin no núcleo (RF11, teste com usuário comum).
- [ ] Passo manual no app: renomear, editar e remover um projeto de teste, e conferir o seletor do chat.
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Porta `Catalogo`: renomear projeto, definir os repositórios do projeto e remover projeto; fakes e teste de conformidade.
- [ ] SQLite: implementação, com testes (nome único, cascata em `projeto_repositorios`).
- [ ] Casos de uso `RenomearProjeto`, `EditarRepositoriosDoProjeto` e `RemoverProjeto`, com `exigir_admin`.
- [ ] Página Admin › Projetos: edição e remoção com confirmação, com testes `AppTest`.
- [ ] Composição e `visao-geral.md`.

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- **Roadmap de 2026-10-18:** criada a pedido do humano enquanto a SPEC-005 esperava a cota diária de embeddings. Não usa embedding nem Chroma. A SPEC-005 (ainda não integrada à `dev`) também toca `projeto_repositorios` no `remover_repositorio`: esperar conflito pequeno no `CatalogoSqlite` e na porta `Catalogo` no merge.

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
