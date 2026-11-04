# SPEC-055: Só repositórios indexados no vínculo do projeto

- **Status:** Concluída (2026-11-04)
- **Tipo:** fix
- **Requisitos:** RF01; toca RF11
- **CBBs (KM):** B2, B3
- **ADRs relacionados:** ADR-0016
- **Depende de:** nada
- **Marco:** Complementos; pedida pelo humano (2026-11-04)
- **Branch:** `fix/055-repositorios-indexados-no-projeto`
- **PR:** #61

## Objetivo

Em Admin › Projetos, o campo "Repositórios" passa a listar só os repositórios já ingeridos, que o chat de fato consulta, em vez do inventário inteiro da organização. Assim o admin não vincula um repositório que ainda não responde nada.

## Fora do escopo

- Ingerir um repositório a partir da página de projetos (continua em Admin › Repositórios).
- Desvincular sozinho, no catálogo, um repositório que saiu do índice.
- Mudar o caso de uso `associar_repositorios` ou o núcleo: a mudança é só da interface.

## Pronto quando

- [x] Um repositório que está só no inventário, sem ingestão, não aparece no campo "Repositórios" (teste em `tests/app/test_admin.py`).
- [x] Um repositório indexado aparece e pode ser vinculado, com o toast de sempre (teste).
- [x] Um repositório já vinculado e ainda sem índice continua no campo, para não ser desvinculado sem aviso na próxima gravação (teste).
- [x] A página continua recusando quem não é admin com "Acesso negado" (RF11; teste existente ou novo).
- [x] A ajuda do campo diz que a lista é do índice e aponta Admin › Repositórios para ingerir.
- [x] O "Como" do RF01 em `docs/requisitos/funcionais.md` diz que o admin escolhe entre os repositórios já ingeridos.
- [x] `uv run lint-imports` passa (RNF01).
- [x] `uv run pytest` passa.

## Plano

**Rastreio.** RF01 (projetos com repositórios). O projeto é a unidade de escopo da recuperação e da permissão, e por isso a entrega instrumenta o KM B3 e o KM B2. O artefato não implementa nenhum dos dois. O vínculo passa a oferecer só o que o chat consegue consultar. A entrega não mexe em nenhuma métrica da avaliação: não muda o `responder`, o índice nem o escopo das perguntas.

**Módulos tocados.** Só a interface e um documento de requisito. O núcleo não muda. Não há porta, adaptador, tabela, migração ou contrato novo do import-linter.

- `src/rag_fabrica/app/app_pages/projetos.py`:
  - a lista do campo "Repositórios" vem de `casos.listar_repositorios()`, o caso de uso `ListarRepositorios`, que já está montado em `ServicosApp` e em `tests/app/servicos.py` e não é usado em nenhuma página;
  - a lista continua unida aos vinculados (`atuais`), como hoje, para que o vinculado sem índice não suma do campo e não seja desvinculado sem aviso na próxima gravação;
  - a conferência de admin (RF11), que hoje vem de `listar_inventario(usuario)`, passa para `listar_usuarios(usuario)`, que já chama `exigir_admin`; o `CONTAS` entra no mesmo `try`;
  - a ajuda passa a ser "Só os repositórios já no índice. Para ingerir um novo, use Admin › Repositórios.";
  - a docstring do módulo diz que a escolha é entre os repositórios indexados.
- `tests/app/test_admin.py`:
  - o fixture `estado` registra `fabrica-ifc/portal` como indexado no catálogo falso (`registrar_repositorio`);
  - `portal-front` continua só no inventário;
  - os testes que vinculam `portal-front` passam a registrá-lo como indexado.
- `docs/requisitos/funcionais.md`: o "Como" do RF01 deixa de dizer "a partir do inventário da organização" e passa a dizer "entre os repositórios já ingeridos". O inventário continua alimentando Admin › Repositórios.

**Verificação de cada critério.**

| Critério | Como |
| --- | --- |
| 1. Só no inventário não aparece | Teste: `portal-front` fora de `multiselect(key="repos-<id>").options` |
| 2. Indexado aparece e vincula | Teste existente `test_criar_projeto_e_associar_repositorios`, com os dois repositórios indexados |
| 3. Vinculado sem índice fica | Teste novo: projeto vinculado a um repositório sem índice; a opção e o valor continuam no campo |
| 4. Não admin recusado | Teste novo: a página com `Papel.USUARIO` mostra o erro "Acesso negado". A navegação já esconde a página, então o teste roda a página direto |
| 5. Ajuda | Teste: o `help` do campo cita Admin › Repositórios |
| 6. RF01 | Leitura do diff |
| 7 e 8 | `uv run lint-imports` e `uv run pytest` |

**Riscos.**

- Um repositório no meio da primeira ingestão só aparece quando ela termina. É o comportamento pedido.
- Um repositório que saiu do índice e está vinculado a outros projetos continua vinculado neles, e esta entrega não muda isso (fora do escopo).
- O caso de uso `ListarRepositorios` não recebe o usuário. Ele só lista o que está indexado, e a conferência de admin da página continua no `try`.

**ADRs.** Nenhum.

## Tarefas

- [x] 1. Lista de repositórios do projeto a partir do índice: página, ajuda e testes (critérios 1 a 5, 7 e 8).
- [x] 2. O "Como" do RF01 em `docs/requisitos/funcionais.md` (critério 6).

## Verificação

Em 2026-11-04, commit `99465a8` (árvore limpa).

| Critério | Como | Resultado |
| --- | --- | --- |
| 1. Só no inventário não aparece | `test_repositorios_do_projeto_sao_so_os_do_indice` (opções do campo) | Passou |
| 2. Indexado aparece e vincula | `test_criar_projeto_e_associar_repositorios` | Passou |
| 3. Vinculado sem índice fica | mesmo teste novo (opção e valor mantidos, gravação preserva o vínculo) | Passou |
| 4. Não admin recusado | `test_projetos_recusa_quem_nao_e_admin` | Passou |
| 5. Ajuda cita Admin › Repositórios | mesmo teste novo (`help`) | Passou |
| 6. RF01 em `funcionais.md` | leitura do diff: "escolhe entre os repositórios já ingeridos" | Passou |
| 7. `uv run lint-imports` | comando | Passou |
| 8. `uv run pytest` | comando | Passou |

```
1543 passed, 4 deselected, 5 warnings in 83.99s
Contracts: 16 kept, 0 broken.
```

## Revisão acadêmica

- **Data e commit revisado:** 2026-11-04, `9102130`. A seção "Verificação" ainda não estava preenchida; a revisão vale para este commit e se repete se o `/verificar` mudar o código.
- **CBBs e objetivo:** KM B3 (o projeto como unidade de escopo) e KM B2, instrumentados; o artefato não os implementa. Nenhum objetivo específico avança: é ajuste de usabilidade da demonstração. Sem efeito em métrica, `responder`, índice ou escopo das perguntas.

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| RF11: o `ListarRepositorios` não confere o papel no núcleo; a página confere via `listar_usuarios` | Aceito. A leitura expõe só o que o chat já mostra, a spec registra o risco e o teste "Acesso negado" guarda a troca | Aceito (delimitação) |
| `README.md:127` chama de Admin › Inventário a página Admin › Repositórios | Registrada como pendência | `pendencias.md`, "Lacunas de documentação" |
| `visao-geral.md` não diz que o vínculo lista só os indexados | Aceito. A arquitetura não mudou e o RF01 já registra o comportamento | Aceito |

- **Para o texto:** uma frase no Cap. 4 (ou onde o projeto for descrito): o escopo do projeto se limita ao que está no índice, o que evita montar uma condição de avaliação, como o Cruzado, sobre um repositório que não responde. Nenhuma tabela ou número novo; a entrega não abre pergunta nova para a banca.

## Desvios e notas

- **Tarefa 2 (2026-11-04):** a referência da skill (`.claude/skills/tcc-rag-fabrica/references/requisitos.md`, RF01) repetia "a partir do inventário da organização" e foi alinhada ao `funcionais.md`, como manda a manutenção da skill.
- **Tarefa 1 (2026-11-04):** o critério 4 já passava antes da mudança, porque o `listar_inventario` também confere o papel. O teste novo fica como guarda de regressão para a troca da conferência para o `listar_usuarios`.
- **CI (2026-11-04, depois do `/pr`):** o job `imagem` passou a falhar em `uv sync --locked --no-dev --check` quando o `ubuntu-latest` virou Ubuntu 26.04: o uv julga o pacote do projeto pela data da pasta `src`, que o Docker do runner novo não preserva. Só docs tinham mudado. Correção no `ci.yml`, pedida pelo humano nesta entrega: runner fixado em `ubuntu-24.04` e checagem só das dependências contra o lock (`--no-install-project --inexact`), com o import do projeto no `tests/test_ambiente.py`. Conferida localmente, inclusive com uma dependência removida, que a checagem acusa.
