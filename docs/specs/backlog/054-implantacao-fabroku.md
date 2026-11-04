# SPEC-054: Implantação no Fabroku: Procfile, variáveis e operação

- **Status:** Rascunho
- **Tipo:** chore
- **Requisitos:** RNF07, RNF10, RNF05; toca RF02, RF11
- **CBBs (KM):** A4
- **ADRs relacionados:** ADR-0033 (Proposto), ADR-0012, ADR-0009
- **Depende de:** SPEC-014, SPEC-049, `pendência: Configuração do Fabroku pelo admin` (só o passo manual do deploy)
- **Marco:** Complementos, antecipada pelo humano (roadmap de 2026-11-03)
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O app e o worker sobem no Fabroku, a plataforma de deploy da Fábrica (Dokku), a partir da `main`, com a mesma imagem do Compose, os dados em volumes persistentes e o login Google no domínio com HTTPS. O Compose continua sendo o caminho na máquina local.

## Fora do escopo

- Limite de memória (`resource:limit`): a orientação do Fabroku é subir sem e observar. Se o servidor apertar, vira pedido ao admin, não código.
- `Dockerfile` na raiz do repositório: só se o admin não apontar `docker/Dockerfile` (decidir no `/plano`).
- Postgres, Redis ou armazenamento de objetos (trabalhos futuros do roadmap de 2026-11-02).
- A rodada de avaliação no servidor: a SPEC-010 roda na máquina local, com o índice conferido.
- A ingestão dos 46 repositórios no servidor.
- A entrada de bolsistas: o termo validado pelo orientador e os provedores para projeto restrito seguem nas pendências.
- Mudança de código da aplicação: o `settings.py` já lê as variáveis do ambiente.

## Pronto quando

- [ ] O `Procfile` na raiz declara `web` (Streamlit na porta `$PORT`, com as mesmas opções do Compose) e `worker` (`rag-worker executar`).
- [ ] Na imagem local, `docker run` com `PORT` definida e o comando `web` do `Procfile` responde em `/_stcore/health`, e o comando `worker` com `--uma-vez` termina sem erro (passo manual descrito na spec).
- [ ] `docs/processo/operacao-servidor.md` tem a seção "Fabroku": variáveis do painel, comandos pedidos ao admin (storage, caminho do Dockerfile, nginx), deploy pela `main` com `fabroku deploy --skip-verify`, o que não roda pelo `fabroku run` e os riscos de RAM.
- [ ] O ADR-0033 está no índice dos ADRs, e o `AGENTS.md` (Stack e Comandos) e o `visao-geral.md` citam a implantação no Fabroku.
- [ ] Passo manual no Fabroku (depende da pendência "Configuração do Fabroku pelo admin"): deploy concluído, login Google no domínio com HTTPS, uma pergunta com fonte clicável e os dados preservados depois de um redeploy.
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] `Procfile` na raiz, com `web` e `worker`
- [ ] Conferência local da imagem com os comandos do `Procfile`
- [ ] Seção "Fabroku" em `operacao-servidor.md`
- [ ] `AGENTS.md`, `visao-geral.md` e índice dos ADRs
- [ ] Deploy no Fabroku e passo manual, depois da configuração do admin

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- Origem (roadmap de 2026-11-03): análise do Fabroku a partir da documentação (`llms-full.txt`) e dos repositórios `Fabroku_BackEnd`, `Fabroku_Plugin`, `Fabroku_CLI` e `Fabroku_FrontEnd`. O painel cria o app, define variáveis, dá domínio com Let's Encrypt e faz deploy por `dokku git:sync --build`; não monta volumes nem limita memória. O WebSocket do Streamlit passa pelo nginx do Dokku.
- Conferir no primeiro deploy se o Dokku expande `$PORT` no comando do `Procfile` em app de Dockerfile.
