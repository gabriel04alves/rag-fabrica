# SPEC-014: Acesso dos bolsistas: login Google, papéis e HTTPS

- **Status:** Concluída (2026-10-21)
- **Tipo:** feat
- **Requisitos:** RF11, RNF04, RNF05, RNF10, RF18
- **CBBs:** Suporte
- **ADRs relacionados:** ADR-0002, ADR-0012, ADR-0016
- **Depende de:** SPEC-002, SPEC-009
- **Marco:** Avaliação (2026-11-01)
- **Branch:** `feat/014-acesso-bolsistas`
- **PR:** [#24](https://github.com/gabriel04alves/rag-fabrica/pull/24)

## Objetivo

Cada pessoa entra no app com a própria conta Google e vê só as páginas do seu papel. O admin libera, muda o papel e desativa contas numa página, e quem entra pela primeira vez aceita o termo de consentimento antes do chat. O login entra independentemente da avaliação com bolsistas: o sistema terá mais de um usuário (decisão do humano, 2026-10-20).

O login é o nativo do Streamlit (`st.login`, `st.user`, `st.logout`), sem senha própria, e a autorização é conferida no núcleo a cada interação: desativar uma conta vale na próxima ação dela, sem esperar o cookie expirar.

**Mudanças em relação ao rascunho:**

- Saiu a condição "se a pendência fechar contra, a spec é abandonada" e a dependência da pendência "Com o Fábio" (CEP). A pendência continua aberta só para a avaliação com bolsistas.
- O HTTPS no endereço público vira passo manual documentado, com as duas opções (proxy já existente na Fábrica ou Caddy no Compose). O servidor ainda não é conhecido, e o critério do RNF10 fica pendente até haver endereço (decisão do humano).
- Entraram duas pendências que apontavam para esta spec: o mascaramento dos segredos antes de gravar pergunta, erro e mensagens (RF18) e o e-mail em `jobs.solicitado_por`, mantido como registro de auditoria das ações de admin (decisão do humano).
- Entrou o modo local explícito (`RAG_LOGIN=local`), para desenvolvimento, testes e a máquina do orientador, sem credenciais do Google.

## Fora do escopo

- Senha própria e convite por e-mail.
- Permissão por projeto (SPEC-022, ADR-0016).
- O instrumento da avaliação com bolsistas, que é texto do TCC, não código.
- Infraestrutura de nuvem própria.
- Subir o proxy HTTPS e o domínio público: ficam documentados como passo manual até o servidor ser conhecido.
- Revogar o consentimento pela interface e apagar os dados de uma pessoa (sugestão para depois).
- Restringir o login a um domínio de e-mail e registrar o último acesso.
- Mascarar as consultas e mensagens já gravadas antes desta entrega.

## Pronto quando

- [x] O login é feito por `st.login` com Google; quem não entrou vê só a tela de entrada (passo manual em `localhost`).
- [x] O admin adiciona, muda o papel e ativa ou desativa contas na página Admin › Usuários; o núcleo recusa o pedido de quem não é admin e não deixa o sistema sem admin ativo nem o admin desativar a si mesmo (testes e `AppTest`).
- [x] Quem não é admin não vê nem executa as páginas de admin: o `st.navigation` as esconde, e o núcleo recusa (RF11, teste e passo manual).
- [x] Usuário inativo, fora de `usuarios` ou com e-mail não verificado não usa o chat, e a desativação vale na próxima interação da sessão já aberta (testes e `AppTest`).
- [x] O primeiro acesso registra o consentimento, com a versão do termo, antes do chat (RNF04, teste e `AppTest`).
- [x] O log de uso e as conversas guardam id pseudônimo, nunca o e-mail; o e-mail fica só em `usuarios` e, como auditoria das ações de admin, em `jobs.solicitado_por` (RNF04, teste).
- [x] Pergunta, pergunta reescrita, erro e mensagens são gravados com os segredos mascarados (RF18, teste).
- [x] O segredo do OAuth e o do cookie ficam só no `.env` e chegam ao Streamlit em memória, sem `secrets.toml` (RNF05, teste e conferência do repositório).
- [x] Sem `RAG_LOGIN=local` e sem as credenciais do Google, o app não sobe e diz o que falta; no modo local, um aviso fixo diz que não há login (teste).
- [x] O Compose sobe o app com o login, e o passo manual descreve o HTTPS no endereço público (RNF10). PENDENTE: o login no endereço público com HTTPS só é verificado quando houver servidor.
- [x] `uv run lint-imports` passa (RNF01).
- [x] Testes passam.

## Plano

### Fluxo de entrada

A cada execução do script, o `main.py` resolve quem é a pessoa antes de montar a navegação. Nada do papel fica em cache na sessão: o núcleo relê `usuarios` a cada rerun.

```mermaid
flowchart TD
    a[rerun] --> b{st.user.is_logged_in<br/>ou modo local}
    b -- não --> e[tela Entrar com Google]
    b -- sim --> c[Entrar: e-mail, e-mail verificado]
    c -- não verificado, fora de usuarios ou inativo --> f[tela Sem acesso, com Sair]
    c -- sem consentimento da versão atual --> g[tela Consentimento]
    g -- aceita --> c
    c -- Usuario --> h[navegação por papel]
```

### Camadas

| Camada | Módulo | O que muda | Serve |
| --- | --- | --- | --- |
| Domínio | `dominio/acesso.py` | `Usuario(id, papel)` continua; o `id` passa a ser o e-mail normalizado (minúsculo, sem espaços), ou `admin-local` no modo local, o que mantém as conversas já gravadas. Novos: `UsuarioCadastrado` (e-mail, papel, ativo, criado em, consentimento), `Consentimento` (versão do termo, data), `normalizar_email` e as recusas `NaoCadastrado`, `UsuarioInativo`, `EmailNaoVerificado` e `ConsentimentoPendente`, filhas de `AcessoNegado`. | RF11, RNF04 |
| Domínio | `dominio/consentimento.py` (novo) | `TERMO` e `VERSAO_TERMO`: o texto do consentimento, versionado. Mudar o texto pede versão nova, e cada pessoa aceita de novo. `PENDENTE:` texto a validar com o orientador (pendência do CEP). | RNF04 |
| Portas | `Usuarios` | `obter(email)`, `listar()`, `salvar(usuario)` e `registrar_consentimento(email, versao, em)`. | RF11 |
| Adaptador | `adaptadores/sqlite`: `UsuariosSqlite` e a migração `012_usuarios.sql` | Tabela `usuarios` (e-mail chave primária, papel com `CHECK`, ativo, criado e atualizado em, versão e data do consentimento). | RF11, RNF04 |
| Aplicação | `aplicacao/usuarios.py` (novo) | `Entrar(email, email_verificado)` devolve o `Usuario` ou levanta a recusa; `RegistrarConsentimento`; `ListarUsuarios` e `SalvarUsuario`, com `exigir_admin`, e-mail válido, ao menos um admin ativo e sem desativar ou rebaixar a si mesmo; `SemearAdmins`, para a composição liberar os admins do `.env` (só cria ou reativa, nunca rebaixa). | RF11, RNF04 |
| Aplicação | `aplicacao/responder.py`, `aplicacao/conversas.py` | Pergunta, pergunta reescrita, erro e as mensagens passam por `segredos.mascarar` antes de gravar. O modelo continua recebendo a pergunta como hoje (decisão da SPEC-007). | RF18, RNF05 |
| Composição | `composicao.py` | Lê `RAG_LOGIN` (`google` por padrão, ou `local`), `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `RAG_COOKIE_SECRET`, `RAG_URL_PUBLICA` e `RAG_ADMINS`. Confere o que falta: credenciais, cookie com ao menos 32 caracteres, URL com HTTPS fora de `localhost` e algum admin no `.env` quando a tabela ainda não tem. `segredos_do_login(config)` monta a seção `[auth]` do Streamlit em memória. `ServicosApp` perde o `usuario` fixo e ganha o modo de login e os casos de uso de usuários. `usuario_local()` só vale no modo local. | RNF05, RF11 |
| Interface | `app/servidor.py` (novo) | Lançador `app = st.App("main.py", secrets=...)`: o Streamlit 1.66 recebe a seção `[auth]` por código, então o segredo não vai para um `secrets.toml` em disco e continua só no `.env`. Roda com `streamlit run src/rag_fabrica/app/servidor.py`. | RNF05 |
| Interface | `app/sessao.py` (novo), `app/main.py` | `sessao` lê `st.user` (e-mail e `email_verified`), chama `Entrar` e, conforme a recusa, monta as telas Entrar com Google, Sem acesso (com o e-mail e o botão Sair, para trocar de conta) e Consentimento (o termo e o aceite). As páginas leem o usuário da sessão em vez de `casos.usuario`. No modo local, um `st.warning` fixo avisa que não há login. | RF11, RNF04 |
| Interface | `app_pages/usuarios.py` (novo) | Admin › Usuários: tabela das contas (e-mail, papel, ativo, consentimento) e um formulário para adicionar ou alterar, com `st.segmented_control` do papel e `st.toggle` de ativo. As recusas do núcleo aparecem como `st.error`. | RF11 |
| Interface | `app_pages/conta.py` (novo) | Minha conta: nome, e-mail, papel, data e versão do consentimento, o termo num expander e o botão Sair (`st.logout`). | RNF04 |
| Entrega | `docker/compose.yaml`, `.env.example`, `pyproject.toml` | O app sobe pelo `servidor.py`; o `.env.example` explica cada variável nova; a dependência vira `streamlit[auth]`. A porta continua em `127.0.0.1` até haver proxy. | RNF07, RNF10 |

### Dependência nova

`streamlit[auth]`, que traz o Authlib. O `st.login` não funciona sem ela, e o login pelo Streamlit com Google já é a decisão do ADR-0002. Não muda a arquitetura: não pede ADR.

### Fronteiras

Nenhum contrato novo do import-linter. O `servidor.py` fica em `app/` e só chama a composição, o que a camada já permite; a composição continua sem Streamlit. Os contratos atuais garantem que o núcleo não importa Streamlit e que a interface não importa o SQLite.

### HTTPS (RNF10)

Sem servidor conhecido, a entrega documenta em `docs/testes-manuais/014-acesso-bolsistas.md`:

1. o cliente OAuth no Google Cloud, com os redirects `http://localhost:8501/oauth2callback` e `https://<endereço>/oauth2callback`;
2. o teste do login em `localhost`;
3. as duas opções para o endereço público: o proxy que a Fábrica já tiver (com WebSocket em `/_stcore/stream`) ou um Caddy no Compose com certificado automático. A segunda, se escolhida, vira ADR.

### Verificação dos critérios

| Critério | Como |
| --- | --- |
| Login Google | `AppTest` da tela de entrada com a identidade simulada em `sessao`; passo manual em `localhost` com o cliente OAuth real. |
| Admin › Usuários | Testes de `SalvarUsuario` (não admin, e-mail inválido, último admin, a si mesmo) e `AppTest` do formulário. |
| Páginas de admin | `AppTest` com usuário comum: a navegação não tem Admin; teste de cada caso de uso de admin com `AcessoNegado` (já existem). |
| Inativo, fora da tabela, não verificado | Testes de `Entrar` e `AppTest` que desativa a conta entre dois reruns. |
| Consentimento | Teste de `Entrar` e `RegistrarConsentimento` e `AppTest` do aceite. |
| Pseudônimo | Teste: depois de uma pergunta, nenhuma linha de `consultas`, `conversas` e `mensagens` contém o e-mail. |
| Segredos mascarados | Teste com um token `ghp_` plantado na pergunta e na exceção. |
| Segredo só no `.env` | Teste de `segredos_do_login` e do `repr` da configuração; `git ls-files` sem `secrets.toml`. |
| Modo de login | Testes de `carregar_configuracao` sem credenciais e no modo local; `AppTest` do aviso. |
| Compose e HTTPS | `docker compose up` com o `.env` de exemplo preenchido e o health respondendo; passo manual documentado. |
| Fronteiras e testes | `uv run lint-imports` e `uv run pytest`. |

### Riscos

- **`st.App` com `streamlit run`:** recurso recente do Streamlit. Se as opções de servidor ou o `fileWatcherType` não forem respeitados, a alternativa é rodar o lançador com `uvicorn`. Conferido no `/verificar` pelo Compose.
- **Cookie de 30 dias fixo:** o Streamlit não deixa configurar a validade. Mitigado porque o núcleo relê `usuarios` a cada interação.
- **`AppTest` sem OAuth:** o fluxo real com o Google só aparece no passo manual; os testes simulam a identidade em `sessao`.
- **Conversas antigas:** as conversas do `admin-local` só aparecem no modo local; com o Google, cada pessoa começa sem conversas.
- **E-mail em `jobs`:** decisão do humano, delimitada no texto como auditoria das ações de admin. Só admins enfileiram jobs.
- **Termo de consentimento:** o texto depende do orientador e da resposta sobre o CEP. Mudar o texto depois só pede uma versão nova.
- **Linhas antigas sem máscara:** o banco local tem consultas anteriores com a pergunta crua; ficam como estão (fora do escopo).

## Tarefas

- [x] 1. Domínio: `UsuarioCadastrado`, `Consentimento`, `normalizar_email`, as recusas e o termo versionado; porta `Usuarios` e o fake (testes).
- [x] 2. Migração `012_usuarios.sql` e `UsuariosSqlite` (testes do adaptador).
- [x] 3. Casos de uso `Entrar`, `RegistrarConsentimento`, `ListarUsuarios`, `SalvarUsuario` e `SemearAdmins`, com as regras de admin (testes).
- [x] 4. Segredos mascarados antes de gravar pergunta, reescrita, erro e mensagens (testes).
- [x] 5. Composição: modos de login, validações, `segredos_do_login`, semeadura dos admins e `ServicosApp` sem usuário fixo (testes, sem segredo no `repr`).
- [x] 6. Dependência `streamlit[auth]` e o lançador `app/servidor.py` com os segredos em memória (teste).
- [x] 7. Sessão e navegação: `sessao.py`, telas de entrada, sem acesso e consentimento, aviso do modo local, navegação por papel e páginas com o usuário da sessão (`AppTest`).
- [x] 8. Páginas Admin › Usuários e Minha conta (`AppTest`).
- [x] 9. Compose e `.env.example` com o lançador e as variáveis novas (teste de entrega).
- [x] 10. Documentos: passo manual com o Google Cloud e o HTTPS, `visao-geral.md`, RF11 e RNF04 nos requisitos, comandos do `AGENTS.md`, `aprendizados.md` e `pendencias.md`.
- [x] 11. Skill `tcc-rag-fabrica`: o RF11 deixa de ser condicional aos bolsistas em `references/requisitos.md` e `references/decisoes.md`, e a data de consolidação muda (revisão acadêmica).

## Verificação

2026-10-21, commit `36a96e7`. Desde a primeira rodada (`07b0259`) só mudaram documentos e a skill (tarefa 11; `git diff --stat 54223e4 HEAD` sem nada em `src/`, `tests/`, `docker/` ou `pyproject.toml`). Testes, contratos e Compose rodaram de novo; os passos manuais, feitos pelo humano em `07b0259`, valem para o mesmo código.

| Critério | Como | Resultado |
| --- | --- | --- |
| Login Google, tela de entrada | `tests/app/test_sessao.py` e passo manual em `localhost:8501` com o cliente OAuth real | Passou |
| Admin › Usuários e regras do núcleo | `tests/aplicacao/test_usuarios.py`, `tests/app/test_usuarios.py` | Passou |
| Páginas de admin escondidas e recusadas | `AppTest`, testes de `AcessoNegado` e passo manual com uma segunda conta comum | Passou |
| Inativo, fora da tabela, não verificado | `test_usuarios.py`, `test_sessao.py` e passo manual (desativação vale na próxima ação) | Passou |
| Consentimento antes do chat | `test_usuarios.py`, `test_sessao.py` e passo manual | Passou |
| Pseudônimo no log e nas conversas | `tests/aplicacao/test_conversas.py`, `test_responder_conversa.py` | Passou |
| Segredos mascarados ao gravar | `tests/aplicacao/test_segredos.py`, `tests/test_segredo_plantado.py` | Passou |
| Segredo só no `.env` | `tests/test_composicao.py`; `git ls-files` sem `secrets.toml` | Passou |
| Modo de login | `tests/test_composicao.py`, `test_sessao.py` | Passou |
| Compose com login e passo manual do HTTPS | `docker compose up --build -d`: app `healthy`, PID 1 `streamlit run src/rag_fabrica/app/servidor.py`, `/_stcore/health` 200, `RAG_LOGIN=google`; passo em `docs/testes-manuais/014-acesso-bolsistas.md` | Passou; login no endereço público com HTTPS segue PENDENTE até haver servidor |
| Fronteiras | `uv run lint-imports` | Passou |
| Testes | `uv run pytest` | Passou |
| Tarefa 11: RF11 incondicional na skill | Leitura de `references/requisitos.md` e `references/decisoes.md` | Passou |

```text
================ 594 passed, 1 deselected, 3 warnings in 25.12s ================
Contracts: 6 kept, 0 broken.
```

## Revisão acadêmica

2026-10-21, commits `54223e4` (primeira rodada) e `c62fcb5` (segunda). A segunda rodada conferiu a tarefa 11: a skill não trata mais o RF11 como condicional, e não surgiu ponto novo.

- **CBBs:** Suporte. A entrega não acrescenta CBB do KAM: dá ao sistema mais de um usuário, com o log pseudônimo que alimenta o C4 (painel de uso).
- **Objetivo e DSR:** prepara o objetivo específico 5 (uso pelos bolsistas). Etapa de demonstração da DSR: o artefato passa a funcionar em contexto real com várias pessoas.
- **Passaram sem ressalva:** rastreio, RAG não agente (nenhuma chamada ao LLM a mais), taxonomia e classe A3 intocadas, `responder` único, pseudônimo por HMAC com sal, segredos mascarados ao gravar e só no `.env`, escopo.

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| A skill trata o RF11 como condicional aos bolsistas | Ajustar nesta entrega | Tarefa 11, feita em `53e63d0` |
| O termo de consentimento é provisório | Levar ao orientador: nenhum bolsista usa o app antes de o termo ser validado e de a versão subir | `pendencias.md`, "Com o Fábio" |
| O login no endereço público com HTTPS (RNF10) não foi verificado | Aceito: fica o `PENDENTE` do critério até haver servidor | Spec, "Pronto quando" |
| A entrega fica fora do caminho crítico da avaliação | Informativo: o fluxo de avaliação precisa começar até 2026-10-27 | `pendencias.md`, Cronograma |

### Para o texto

- **Cap. 4:** o controle de acesso como requisito de suporte. Login federado com Google (`st.login`) em vez de senha própria (ADR-0002); dois papéis conferidos no núcleo a cada interação, e não na interface, para que a desativação valha na ação seguinte; o segredo do OAuth em memória, sem arquivo em disco (RNF05).
- **Cap. 4, privacidade (LGPD):** pseudônimo por HMAC com sal no log e nas conversas; o e-mail só em `usuarios` e, como auditoria das ações de admin, em `jobs`; o consentimento versionado, aceito antes do chat; segredos mascarados antes de gravar.
- **Delimitações:** o cookie de sessão de 30 dias é fixo no Streamlit; não há revogação do consentimento nem exclusão de dados pela interface; as linhas gravadas antes da entrega ficam sem máscara; o HTTPS público depende do servidor.
- **Pergunta da banca:** "por que o e-mail aparece em `jobs`, se o log é pseudônimo?" Resposta: é o registro de auditoria das ações de admin, que só admins geram, e está delimitado.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- **Tarefa 3:** `Entrar` devolve o `UsuarioCadastrado`, não o `Usuario`: a página Minha conta precisa do consentimento, e a interface tira o `Usuario` com `.usuario()`.
- **Tarefa 5:** o `.env.example` ganhou as variáveis do login já nesta tarefa, porque o teste de entrega confere que ele lista todas as chaves da composição. O `ServicosApp.usuario` fixo só sai na tarefa 7, junto com as páginas que o usam, para a suíte não ficar vermelha entre as duas. Sem `RAG_LOGIN`, o padrão é `google`: um `.env` antigo passa a pedir as credenciais ou `RAG_LOGIN=local`.
- **Sugestões:** revogar o consentimento pela página Minha conta; restringir o login a um domínio de e-mail; registrar o último acesso de cada conta.
