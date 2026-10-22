# SPEC-022: Permissão por projeto

- **Status:** Concluída (2026-10-21)
- **Tipo:** feat
- **Requisitos:** RF11 (ampliado pelo ADR-0016), RF01, RF06, RF13
- **CBBs:** Suporte, B3
- **ADRs relacionados:** ADR-0002, ADR-0003, ADR-0016
- **Depende de:** SPEC-002, SPEC-007, SPEC-008, SPEC-014
- **Marco:** Complementos
- **Branch:** `feat/022-permissao-projeto`
- **PR:** [#31](https://github.com/gabriel04alves/rag-fabrica/pull/31)

## Objetivo

Cada projeto passa a ser aberto ou restrito. Um usuário só vê e consulta os projetos restritos aos quais o admin o ligou, o que permite ingerir repositórios privados sem expor o conteúdo a quem não deveria vê-lo (ADR-0016).

## Fora do escopo

- Espelhar as permissões do GitHub (alternativa descartada no ADR-0016).
- Permissão por repositório ou por documento, dentro de um projeto.
- Aplicar a permissão na exposição via MCP (SPEC-021) e na API (SPEC-035), que entram quando aquelas specs forem planejadas.
- Mudar o `responder`: ele continua recebendo o escopo já resolvido, sem conferir a permissão (ADR-0016).
- Impedir que um repositório fique num projeto aberto e num restrito ao mesmo tempo. O admin é avisado, e a escolha é dele.
- Mostrar ou editar os projetos de cada usuário em Admin › Usuários.

## Pronto quando

- [x] `projetos` ganha a visibilidade aberto ou restrito, e uma tabela liga usuários a projetos restritos. As duas são editadas só pelo admin, com o papel conferido no núcleo (RF11, teste).
- [x] Na página Admin › Projetos, o admin marca um projeto como restrito e escolhe os usuários que o veem (passo manual).
- [x] O seletor de escopo do chat lista só os projetos abertos e os restritos ligados ao usuário. O admin vê todos (teste com `AppTest`).
- [x] O núcleo recusa iniciar, abrir ou perguntar numa conversa de projeto não permitido, mesmo com a chamada montada fora da interface e mesmo que a permissão tenha sido retirada depois de a conversa nascer (teste).
- [x] A página do documento só abre um documento vinculado a algum projeto permitido ao usuário (pendência da revisão da SPEC-016, teste).
- [x] "Quem sabe sobre X" e a sugestão de autores na abstenção consideram só os projetos permitidos ao usuário (RF13, RF14, teste).
- [x] O `responder` não confere a permissão: a CLI de avaliação (SPEC-010) o chama com os projetos do golden, sem passar por ela (RF19, teste). A interface não chama o `responder` direto (teste).
- [x] Admin › Projetos avisa quando um repositório de projeto restrito também está num projeto aberto (teste com `AppTest`).
- [x] Um repositório privado ingerido num projeto restrito não aparece para um usuário fora dele (passo manual com dois usuários).
- [x] `uv run lint-imports` passa (RNF01).
- [x] Testes passam.

## Plano

### Decisões de desenho

| Ponto | Escolha | Motivo |
| --- | --- | --- |
| Regra | `Projeto.permitido(usuario)`: admin, ou projeto aberto, ou o e-mail do usuário entre os membros | Fica no domínio, testável sem banco; é a regra do ADR-0016 numa linha |
| Membros | Tabela `projetos_usuarios (projeto_id, email)`, com chave estrangeira para `usuarios(email)` e cascata | O id do `Usuario` é o e-mail (SPEC-014); não há outro identificador. O e-mail passa a ficar em mais uma tabela, só operacional, nunca no log nem no índice (RNF04); a visão geral registra |
| Projeto aberto de novo | Os membros ficam guardados, sem efeito | Reabrir e restringir de novo não obriga o admin a reescolher as pessoas |
| Onde se confere | `IniciarConversa`, `AbrirConversa`, `Perguntar` e `AbrirDocumento`, a cada chamada | O escopo é o da conversa, fixado antes; conferir a cada pergunta faz a retirada da permissão valer na próxima interação, como a desativação da conta (SPEC-014) |
| `responder` | Não muda | ADR-0016: o escopo chega resolvido, e a avaliação usa o mesmo caminho (RF19) |
| RF13 | Sem código novo de busca: autoria e sugestão saem dos trechos do escopo da conversa | Os ativos A5 ficam na collection de cada repositório (SPEC-008); com o escopo conferido, "quem sabe sobre X" já só vê os permitidos. O teste prova |
| Repositório em dois projetos | Aviso no Admin › Projetos | A permissão é do projeto; um repositório privado num projeto aberto fica visível pelo aberto. Proibir mudaria o RF01; avisar basta |

### Módulos

| Camada | Arquivo | Mudança | Serve |
| --- | --- | --- | --- |
| Domínio | `dominio/jobs.py` | `Visibilidade` (`aberto`, `restrito`); `Projeto` ganha `visibilidade` e `membros` (padrão aberto, sem membros), `permitido(usuario)` e `expostos(projetos)`, os repositórios de um projeto restrito que também estão num aberto. `ProjetoNaoPermitido`, filha de `AcessoNegado` | RF11, B3 |
| Migração | `sqlite/migracoes/016_permissao_projetos.sql` | `projetos.visibilidade` com `CHECK` e padrão `aberto`; `projetos_usuarios` | RF11 |
| Porta | `Catalogo.definir_acesso(projeto_id, visibilidade, membros)`; `listar_projetos` traz visibilidade e membros | RF11 |
| Adaptador | `adaptadores/sqlite` | implementa a porta; e-mail fora de cadastro vira `ValueError` | RF11 |
| Aplicação | `aplicacao/acesso.py` | `exigir_permissao(projeto, usuario)` | RF11 |
| Aplicação | `aplicacao/projetos.py` | `DefinirAcessoProjeto` (só admin; membros normalizados e conferidos em `usuarios`); `ListarProjetos(usuario)` devolve só os permitidos | RF11, RF01, B3 |
| Aplicação | `aplicacao/conversas.py` | conferência nos três casos de uso | RF06, B3 |
| Aplicação | `aplicacao/documentos.py` | `AbrirDocumento` confere os projetos do documento | RF04, RF12 |
| Composição | `composicao.py` | liga `DefinirAcessoProjeto` e os novos argumentos | — |
| Interface | `app_pages/projetos.py` | visibilidade, membros (usuários ativos sem papel de admin) e o aviso de exposição | RF11 |
| Interface | `app_pages/chat.py`, `app_pages/documentos.py` | `listar_projetos(usuario)` | RF06 |
| Fronteira | `pyproject.toml` | contrato novo: `rag_fabrica.app` não importa `rag_fabrica.aplicacao.responder` | RF19, ADR-0016 (o risco "escopo montado fora do caso de uso") |

Sem dependência nova, sem ADR novo: tudo cumpre o ADR-0016, já aceito. O campo `responder` dos serviços fica para a CLI de avaliação; um teste confere que nenhuma página o chama.

### Verificação

| Critério | Como |
| --- | --- |
| Tabela, coluna e papel no núcleo | Teste do adaptador (migração, cascata, e-mail desconhecido) e de `DefinirAcessoProjeto` com usuário comum |
| Admin › Projetos | Passo manual em `docs/testes-manuais/022-permissao-projeto.md` |
| Seletor do chat | `AppTest` com usuário comum, um projeto aberto e dois restritos (um ligado, um não); o admin vê os três |
| Recusa no núcleo | Testes de `IniciarConversa`, `AbrirConversa` e `Perguntar` chamados direto, inclusive depois de retirar a permissão; o índice falso confere que a collection restrita não foi buscada |
| Documento | Teste de `AbrirDocumento` com documento só de projeto restrito |
| RF13 | Teste com o ativo A5 só no repositório restrito: pergunta "quem trabalhou em X" do usuário fora dele não traz o handle |
| RF19 | Teste do `Responder` com escopo de projeto restrito e usuário sem vínculo: responde; teste do contrato do import-linter |
| Aviso | `AppTest` da página de projetos |
| Privado com dois usuários | Passo manual, quando o token alcançar um privado (pendência "Repositórios privados no token"); sem privado, o passo usa um público num projeto restrito |

### Riscos

- O token ainda não alcança os privados. O passo manual do privado pode ficar pendente, como o da SPEC-008; o código é o mesmo com um público.
- Conversas antigas de um projeto que vira restrito deixam de abrir para quem não é membro. É o comportamento pedido, e a mensagem diz por quê.
- O link da fonte de um repositório privado leva ao GitHub, que pede o acesso da própria pessoa. Fica como nota.

### O que rende para o texto

O ADR-0016 vira funcionalidade verificável no Cap. 4: o controle de acesso por projeto é do CBB Suporte e delimita o escopo (B3), e a avaliação segue sem ele, pelo mesmo `responder` (RF19). A skill ainda diz que não há permissão por projeto (pendência já aberta).

## Tarefas

- [x] 1. Domínio: `Visibilidade`, campos e regra do `Projeto`, `expostos` e `ProjetoNaoPermitido`, com testes
- [x] 2. Migração 16, porta `definir_acesso` e adaptador SQLite (e o falso dos testes), com testes
- [x] 3. Casos de uso: `exigir_permissao`, `DefinirAcessoProjeto` e `ListarProjetos(usuario)`, com testes
- [x] 4. Conferência em `IniciarConversa`, `AbrirConversa`, `Perguntar` e `AbrirDocumento`, com os testes de recusa, de RF13 e de RF19
- [x] 5. Contrato do import-linter (o app não importa o `responder`) e o teste dele
- [x] 6. Interface: visibilidade, membros e aviso em Admin › Projetos; seletor filtrado no chat e em Admin › Documentos; composição; testes com `AppTest`
- [x] 7. Documentos: visão geral (tabela nova, e-mail em `projetos_usuarios`, conferência), passo manual em `testes-manuais/` e fechamento da pendência dos documentos

## Verificação

**2026-10-21, commit `33a906e`.** Árvore limpa, sete tarefas concluídas.

| Critério | Como | Resultado |
| --- | --- | --- |
| Visibilidade e tabela de membros, editadas só pelo admin (RF11) | `tests/adaptadores/test_sqlite_permissao.py` (6 testes) e `test_definir_acesso_so_admin` | Passou |
| Admin › Projetos marca o projeto como restrito e escolhe os usuários | Passo manual do humano, mais `test_restringir_projeto_e_escolher_os_membros` | Passou |
| Seletor do chat só com os projetos permitidos; o admin vê todos | `AppTest`: `test_seletor_lista_so_os_projetos_permitidos` e `test_admin_ve_todos_os_projetos_no_seletor` | Passou |
| Recusa no núcleo, inclusive com a permissão retirada depois | `test_iniciar_em_projeto_restrito_so_para_membros` e `test_permissao_retirada_vale_na_proxima_interacao` | Passou |
| Documento só de projeto permitido | `test_abrir_documento_so_de_projeto_permitido` | Passou |
| "Quem sabe sobre X" e a sugestão na abstenção (RF13, RF14) | `test_quem_sabe_sobre_x_so_ve_os_projetos_permitidos` | Passou |
| `responder` sem conferência; a interface não o chama (RF19) | `test_responder_nao_confere_a_permissao`, `test_interface_nao_chama_o_responder_dos_servicos` e o contrato novo | Passou |
| Aviso de repositório restrito em projeto aberto | `AppTest`: `test_aviso_de_repositorio_restrito_em_projeto_aberto`, mais o passo manual | Passou |
| Repositório restrito não aparece para quem está fora (dois usuários) | Passo manual do humano ([`022-permissao-projeto.md`](../../testes-manuais/022-permissao-projeto.md)) | Passou |
| `uv run lint-imports` (RNF01) | Comando | Passou, 7 contratos |
| Testes | `uv run pytest` | Passou, 823 testes |

Os 28 testes de permissão, rodados à parte, passaram. O passo manual com dois usuários foi relatado pelo humano como passou, sem detalhe de qual repositório (privado ou público) nem de quais contas.

```
================ 823 passed, 1 deselected, 5 warnings in 31.25s ================
A interface pergunta por Perguntar, que confere a permissão do projeto
(ADR-0016) KEPT
Contracts: 7 kept, 0 broken.
```

## Revisão acadêmica

**2026-10-21, commit `a9a5b9d`.**

- **CBBs e objetivo:** Suporte (RF11, controle de acesso) e B3 (escopo por projeto). Entra na etapa de demonstração da DSR e viabiliza o uso por bolsistas, base do objetivo 5.
- **Sem ressalva:** rastreio (RF11, RF01, RF06, RF13), RAG e não agente (o `responder` não mudou), taxonomia e A3 intactas, avaliação pelo mesmo `responder` (RF19, testada e protegida por contrato), segredos e log, escopo e prazo (fora do caminho crítico da avaliação).

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| Suporte sem métrica de avaliação | Aceitar como está | Delimitação no texto: requisito de suporte, verificado por teste e passo manual |
| E-mail também em `projetos_usuarios` (RNF04) | Aceitar como está | Tabela operacional, fora do log e do índice; registrada na visão geral |
| Skill diz que não há permissão por projeto | Manter a pendência | Já em `pendencias.md` (alinhar `decisoes.md` e `requisitos.md` da skill) |

**Para o texto (Cap. 4):** a decisão do ADR-0016 (aberto ou restrito por projeto, atribuído pelo admin, em vez de espelhar o GitHub); a conferência no núcleo antes do `responder`, com o contrato do import-linter que impede a interface de contorná-la; a retirada da permissão valendo na próxima interação. **Pergunta da banca:** por que não espelhar as permissões do GitHub? Resposta: o login é Google, e espelhar exigiria o handle de cada pessoa e a API, com mais acoplamento.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

### Implementação (2026-10-21)

- **`EscopoDoProjeto` também confere a permissão.** O plano não citava esse caso de uso. Ele recebe o usuário e recusa o projeto restrito, para que o seletor do chat não monte o escopo de um projeto que o usuário não vê, nem com uma chamada direta.
- **Composição e chamadas das páginas na tarefa 3.** Com a assinatura nova de `ListarProjetos` e de `EscopoDoProjeto`, as páginas e a composição mudaram junto, para cada commit manter a suíte verde. A tarefa 6 ficou com os controles de acesso e os testes de interface.
- **`AbrirConversa` recebe o catálogo.** A conversa de projeto removido ainda abre, como antes; a de projeto que deixou de ser permitido, não.
- **Passo manual.** Os passos estão em [`testes-manuais/022-permissao-projeto.md`](../../testes-manuais/022-permissao-projeto.md). A linha em "Pendentes" do índice só entra se o humano adiar o passo no `/verificar`.
- **O catálogo falso não confere o e-mail dos membros.** No SQLite, a chave estrangeira recusa e-mail fora de `usuarios`; nos testes, o caso de uso confere antes.

### Sugestões fora do escopo

- A barra lateral do chat ainda lista o título das conversas de um projeto que deixou de ser permitido; abrir é recusado. Esconder essas conversas ou marcá-las seria um ajuste pequeno de `ListarConversas`.
- Mostrar, em Admin › Usuários, os projetos restritos de cada pessoa.
