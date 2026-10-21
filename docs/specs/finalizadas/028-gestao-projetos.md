# SPEC-028: Gestão dos projetos: renomear, editar repositórios e remover

- **Status:** Concluída (2026-10-18)
- **Tipo:** feat
- **Requisitos:** RF01, RF11 (papel de admin no núcleo)
- **CBBs:** B3, C1
- **ADRs relacionados:** ADR-0016
- **Depende de:** SPEC-002
- **Marco:** Núcleo (2026-10-25)
- **Branch:** `feat/028-gestao-projetos`
- **PR:** [#14](https://github.com/gabriel04alves/rag-fabrica/pull/14)

## Objetivo

O admin mantém os projetos depois de criados: renomeia, acrescenta e tira repositórios e remove o projeto pela página Admin › Projetos. Completa o RF01, que na SPEC-002 só criava e associava, e mantém a segregação por projeto (B3) fiel à organização.

## Fora do escopo

- Apagar collections, o estado de ingestão ou a camada bruta de um repositório: remover um projeto só desfaz as associações, e o índice fica intacto (remover repositório é a SPEC-005).
- Permissão por projeto, aberto ou restrito (SPEC-022).
- Histórico de conversa por projeto e limpar a conversa ao trocar de projeto (SPEC-007).
- Disparar ingestão a partir da página de projetos (Inventário e SPEC-005).

## Pronto quando

- [x] O admin renomeia um projeto; nome vazio ou já usado é recusado com mensagem (teste do caso de uso e `AppTest`).
- [x] O admin acrescenta e tira repositórios de um projeto, e o seletor de escopo do chat passa a mostrar a nova composição (teste de `EscopoDoProjeto` e `AppTest`). Reaproveita o `AssociarRepositorios` da SPEC-002, que já substitui a composição.
- [x] O admin remove um projeto depois de confirmar por checkbox, sem diálogo do navegador; o projeto some do seletor, e as collections dos repositórios continuam no índice (teste).
- [x] Os casos de uso de editar e remover conferem o papel de admin no núcleo (RF11, teste com usuário comum).
- [x] Passo manual no app: renomear, editar e remover um projeto de teste, e conferir o seletor do chat.
- [x] `uv run lint-imports` passa (RNF01).
- [x] Testes passam.

## Plano

Nada de porta nova, adaptador novo, tabela ou migração. A tabela `projeto_repositorios` já tem `ON DELETE CASCADE` (migração 002), e o `CatalogoSqlite` liga `PRAGMA foreign_keys`. Não toca Chroma, Gemini nem embeddings.

| Parte | Módulo | Serve a |
| --- | --- | --- |
| Porta `Catalogo`: `renomear_projeto(projeto_id, nome)` (levanta `ValueError` se o nome já existe) e `remover_projeto(projeto_id)`. A edição dos repositórios reaproveita `associar`. | `portas/__init__.py`, `tests/fakes.py` | RF01, B3 |
| SQLite: `UPDATE projetos SET nome`, com o `IntegrityError` da `UNIQUE` virando `ValueError` como no `criar_projeto`; `DELETE FROM projetos`, com a cascata limpando `projeto_repositorios`. `repositorios` e `repositorios_ramos` ficam intactos. | `adaptadores/sqlite/__init__.py` | RF01, C1 |
| Casos de uso `RenomearProjeto` (strip, nome vazio recusado) e `RemoverProjeto`, os dois com `exigir_admin`. Só recebem `Catalogo`, nunca o `Indice`. | `aplicacao/projetos.py` | RF01, RF11 |
| Composição: os dois casos no `Servicos`. | `composicao.py` | RNF01 |
| Página Admin › Projetos: em cada projeto, campo de nome com "Renomear", o multiselect atual com "Salvar" e, num `st.expander` "Remover projeto", um `st.checkbox` de confirmação que habilita o botão "Remover". Sem diálogo do navegador; erros com `st.error`. | `app/app_pages/projetos.py` | RF01 |
| `visao-geral.md`: casos de uso de projetos. | docs | — |

**Contratos do import-linter:** nenhum novo; a página só chama casos de uso (RNF01).

**Métrica da avaliação:** nenhuma direta. O projeto é a unidade de escopo do golden ("50 perguntas em 3 projetos"); manter a composição fiel preserva o escopo das perguntas (B3).

**Como cada critério será verificado:**

- Renomear: teste do caso de uso (vazio, repetido, ok) com o fake e com o SQLite; `AppTest` renomeia e confere o catálogo.
- Editar repositórios: teste de `EscopoDoProjeto` depois de `associar` com outra composição; `AppTest` muda o multiselect e confere o catálogo.
- Remover: teste SQLite de que o projeto e suas linhas em `projeto_repositorios` somem e `listar_repositorios` não muda; `AppTest` confere o botão desabilitado sem o checkbox e o projeto fora da lista depois. As collections ficam intactas porque o caso de uso não recebe o `Indice`.
- RF11: o teste parametrizado `test_casos_de_admin_recusam_usuario` ganha os dois casos novos.
- Passo manual no app, `uv run lint-imports` e `uv run pytest`.

**Riscos:**

- Conflito com a SPEC-005 (`remover_repositorio` na porta e no `CatalogoSqlite`): pequeno, resolver no merge.
- No chat, o `selectbox` usa o nome como opção; depois de renomear, a sessão aberta volta ao primeiro projeto. Aceitável; o histórico por projeto é da SPEC-007.
- Chaves de widget por `projeto.id` evitam que o estado de um projeto removido vaze para outro.

Nenhuma dependência nova e nenhum ADR.

## Tarefas

- [x] 1. Porta `Catalogo` (`renomear_projeto`, `remover_projeto`), fake e teste de conformidade.
- [x] 2. SQLite: implementação, com testes (nome único, cascata em `projeto_repositorios`, repositórios intactos).
- [x] 3. Casos de uso `RenomearProjeto` e `RemoverProjeto`, com `exigir_admin`, na composição; testes, incluindo a edição pelo `AssociarRepositorios` refletida no `EscopoDoProjeto`.
- [x] 4. Página Admin › Projetos: renomear e remover com confirmação por checkbox, com testes `AppTest`.
- [x] 5. `visao-geral.md`.

## Verificação

**2026-10-18, commit `dbbcf1c`.** Todos os critérios passaram.

| Critério | Como | Resultado |
| --- | --- | --- |
| Renomear; vazio ou repetido recusado | `test_renomear_projeto` (caso de uso, SQLite e `AppTest`), `test_renomear_com_nome_invalido_mostra_erro` | Passou |
| Editar repositórios e seletor do chat | `test_editar_repositorios_muda_o_escopo`, `test_seletor_do_chat_acompanha_a_gestao_dos_projetos` | Passou |
| Remover com checkbox, collections intactas | `test_remover_projeto_pede_confirmacao`, `test_remover_projeto_desfaz_associacoes_e_mantem_repositorios`, `test_remover_projeto_mantem_os_repositorios` | Passou |
| RF11 no núcleo | `test_editar_e_remover_recusam_usuario` | Passou |
| Passo manual no app | App em `localhost:8528`: o humano criou, renomeou (com erro de nome repetido), editou, removeu com confirmação e conferiu o chat | Passou |
| `uv run lint-imports` | comando | Passou: 6 contratos |
| Testes | `uv run pytest` | Passou: 286 testes |

```text
================ 286 passed, 1 deselected, 3 warnings in 10.76s ================
Contracts: 6 kept, 0 broken.
====================== 15 passed, 27 deselected in 2.17s =======================  (testes dos critérios)
```

## Revisão acadêmica

**2026-10-18, commit `4b36557`.** Sem ajustes.

- **CBBs:** B3 (repositório de ativos segregado por projeto) e C1 (o catálogo continua fiel à organização). RF01 completo, RF11 no núcleo.
- **Objetivo:** 3, a segregação de contextos por projeto. Na DSR, entra no projeto e desenvolvimento.

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| Projeto mutável e o escopo do golden e da rodada (RNF03, RF19) | Registrar como pendência | `pendencias.md`, "Escopo do golden e da rodada", para as SPEC-004 e 010 |
| Renomear e remover sem registro de quem fez; remoção sem desfazer | Aceito: só o admin faz isso, e o índice não é afetado | Delimitação no texto |
| Fora do caminho crítico | Aceito: está pronta e não gasta a cota de embeddings | — |

Os itens 1, 3, 4, 5, 6, 7, 8, 9 e 11 passaram sem ressalva: não toca o `responder`, o LLM, a taxonomia nem o índice.

**Para o texto:**

- Cap. 4: o projeto como unidade de escopo, mantido pelo admin. Remover um projeto desfaz só as associações; a camada ouro (collections) é do repositório, não do projeto. Isso reforça a decisão de uma collection por repositório.
- Pergunta da banca possível: "como garantir que a avaliação não muda se o admin editar um projeto?" A resposta é a pendência acima: o golden fixa os repositórios.

## Desvios e notas

- **Roadmap de 2026-10-18:** criada a pedido do humano enquanto a SPEC-005 esperava a cota diária de embeddings. Não usa embedding nem Chroma. A SPEC-005 (ainda não integrada à `dev`) também toca `projeto_repositorios` no `remover_repositorio`: esperar conflito pequeno no `CatalogoSqlite` e na porta `Catalogo` no merge.

- **Implementação (2026-10-18):** a tarefa 1 foi para um commit com o teste de conformidade do SQLite ainda vermelho, fechado no commit da tarefa 2. O fake passou a numerar projetos por `max(id) + 1`, porque `len + 1` repetiria ids depois de uma remoção. Além dos `AppTest` da página, um teste do chat faz o caminho completo: edita e remove em Admin › Projetos e confere o seletor do chat.

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
