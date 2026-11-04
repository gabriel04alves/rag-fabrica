# SPEC-055: Só repositórios indexados no vínculo do projeto

- **Status:** Rascunho
- **Tipo:** fix
- **Requisitos:** RF01; toca RF11
- **CBBs (KM):** B3
- **ADRs relacionados:** ADR-0016
- **Depende de:** nada
- **Marco:** Complementos; pedida pelo humano (2026-11-04)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Em Admin › Projetos, o campo "Repositórios" passa a listar só os repositórios já ingeridos, que o chat de fato consulta, em vez do inventário inteiro da organização. Assim o admin não vincula um repositório que ainda não responde nada.

## Fora do escopo

- Ingerir um repositório a partir da página de projetos (continua em Admin › Repositórios).
- Desvincular sozinho, no catálogo, um repositório que saiu do índice.
- Mudar o caso de uso `associar_repositorios` ou o núcleo: a mudança é só da interface.

## Pronto quando

- [ ] Um repositório que está só no inventário, sem ingestão, não aparece no campo "Repositórios" (teste em `tests/app/test_admin.py`).
- [ ] Um repositório indexado aparece e pode ser vinculado, com o toast de sempre (teste).
- [ ] Um repositório já vinculado e ainda sem índice continua no campo, para não ser desvinculado sem aviso na próxima gravação (teste).
- [ ] A página continua recusando quem não é admin com "Acesso negado" (RF11; teste existente ou novo).
- [ ] A ajuda do campo diz que a lista é do índice e aponta Admin › Repositórios para ingerir.
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] `uv run pytest` passa.

## Plano

Esboço, a detalhar no `/plano`:

- `app/app_pages/projetos.py`: a lista vem de `casos.listar_repositorios()` (caso de uso `ListarRepositorios`, já montado em `ServicosApp` e sem uso nas páginas), unida aos vinculados (`atuais`), como hoje. A conferência de admin, que hoje vem de `listar_inventario(usuario)`, passa para uma chamada que já confere o papel (por exemplo, `listar_usuarios(usuario)`), dentro do `try`.
- Texto de ajuda: "Só os repositórios já no índice. Para ingerir um novo, use Admin › Repositórios."
- `tests/app/test_admin.py`: o fixture `estado` ganha um repositório indexado no catálogo falso; testes novos para os critérios 1 e 3.

## Tarefas

- [ ] Lista de repositórios do projeto a partir do índice, com testes.

## Verificação

Preenchida pelo `/verificar`.

## Revisão acadêmica

Preenchida pelo `/revisar`.

## Desvios e notas
