# SPEC-008: Autoria na resposta e "quem sabe sobre X"

- **Status:** Concluída (2026-10-20), com um critério manual pendente por decisão do humano
- **Tipo:** feat
- **Requisitos:** RF13, RNF04 (e a sugestão de autores na abstenção do RF14)
- **CBBs:** B4
- **ADRs relacionados:** ADR-0011
- **Depende de:** SPEC-007
- **Marco:** Núcleo (2026-10-25)
- **Branch:** `feat/008-autoria`
- **PR:** [#18](https://github.com/gabriel04alves/rag-fabrica/pull/18)

## Objetivo

O sistema deriva do `git log` quem trabalhou em cada arquivo (classe A5) e registra os autores de commits, PRs, revisões e comentários. Mostra esses autores pelo handle do GitHub nas respostas, responde "quem sabe sobre X" e, na abstenção, sugere quem trabalhou na área. É onde o sistema aponta para o conhecimento tácito, sem capturá-lo.

## Fora do escopo

- Medir a cobertura de proveniência e o acerto nas perguntas de autoria do golden (SPEC-012).
- Perfil de especialista com área declarada; a autoria vem só do git.

## Pronto quando

- [x] A ingestão grava os autores de cada arquivo, derivados do `git log`, no metadado dos chunks de arquivo, e gera ativos A5 de texto: um resumo do repositório e um por diretório de até 2 níveis, com link para o histórico no GitHub (RF12, teste).
- [x] Os ativos da classe A3 trazem o autor pelo handle do GitHub: o de cada commit (pela API do GitHub, porque o `git log` só tem nome e e-mail), o de cada PR e issue, e o de cada revisão e comentário (teste).
- [x] A pergunta "quem foram os principais atores do projeto?" sobre um repositório ingerido cita handles que batem com o GitHub (passo manual descrito na Verificação).
- [x] O autor aparece pelo handle do GitHub, nunca pelo nome do git nem pelo e-mail; o e-mail não sai do adaptador git nem é gravado no índice, na camada bruta nova, em `consultas` ou na tela. O autor sem conta no GitHub aparece como "autor sem conta no GitHub", e a ingestão registra em `jobs` quantos commits ficaram assim (RNF04, decisão do humano em 2026-10-19; teste).
- [x] A resposta mostra os autores dos arquivos citados (teste).
- [ ] Uma pergunta "quem trabalhou em X?" sobre um repositório ingerido tem resposta que bate com o `git log` (passo manual descrito na Verificação).
- [x] Na abstenção, o sistema sugere quem trabalhou na área quando os resultados mais próximos têm autoria (RF14, teste).
- [x] `uv run lint-imports` passa (RNF01).
- [x] Testes passam.

## Plano

Decisões do humano em 2026-10-19:
- **A5 no índice:** a autoria entra como metadado em cada chunk de arquivo e como ativos A5 de texto, um resumo do repositório e um por diretório de até 2 níveis. São poucas dezenas de embeddings por repositório.
- **Autor sem handle:** aparece com o rótulo "autor sem conta no GitHub".

### Como o handle é achado sem expor o e-mail (RNF04)

O `git log` só tem nome e e-mail. O adaptador git troca o e-mail por um id opaco, o mesmo hash que o inventário já usa em `Commit.autor`, e o e-mail não sai dele. O núcleo escolhe um commit de cada id opaco e pergunta ao GitHub o login do autor desse commit. Usa uma consulta GraphQL só, com aliases `object(oid:)`, em lotes de 50. O resultado vai para a camada bruta como `<nome>.autores.json`, no formato `{sha: login | null}`, sem e-mail (ADR-0009). Reprocessar lê esse arquivo, sem rede.

### Domínio (`dominio/`)

- `MensagemCommit.autor`: o id opaco.
- `Discussao.autor` e `Comentario.autor`: o login, ou `None` quando a conta foi apagada.
- `Chunk.autores` e `Fonte.autores`: os handles, como `("@ana", "@beto")`.
- `autoria.py`:
  - `handle(login)` formata `@login`, e `SEM_CONTA` guarda o rótulo genérico.
  - Bots (`[bot]`) ficam de fora.
  - `autores_por_caminho(mensagens, handles, n=5)` conta os commits por caminho e devolve os n autores com mais commits.
- `TipoFonte.AUTORIA`, com permalink `{url}/commits/{sha}/{diretorio}` e rótulo "autoria de `dir/`" ou "autoria do repositório". A classe é `ClasseAtivo.AUTORIA`, do `Enum` único.

### Portas (`portas/`)

- `Historico.mensagens` passa a trazer o `autor` opaco. A assinatura não muda.
- Nova `Identidades`: `logins(repositorio, shas, atualizar=True) -> dict[str, str | None]`. Com `atualizar`, consulta a API e grava a camada bruta; sem, lê só do disco.

### Adaptadores

- `git.py`: o `%ae` entra no `mensagens` e vira o id opaco ali mesmo.
- `github.py`:
  - `IdentidadesGitHub`, com o token somente leitura (ADR-0011) e a camada bruta.
  - `author { login }` nas consultas de issues, PRs, comentários, revisões e comentários de revisão.
  - O bruto antigo, sem autor, continua legível.
- `chroma.py`: metadado `autores`, uma lista omitida quando vazia (o Chroma recusa lista vazia, como está em `aprendizados.md`).

### Aplicação (`aplicacao/`)

- `ativos.py`:
  - Cada ativo de arquivo leva os autores do seu caminho.
  - Issue e PR levam "Aberta por @x", e cada comentário diz quem comentou.
  - O commit leva "por @x" no cabeçalho.
  - `_de_autoria` monta os ativos A5: o resumo do repositório, com os principais autores, o número de commits e o período, e um ativo por diretório de até 2 níveis.
- `ingerir.py`:
  - Chama `Identidades` só com os SHAs representantes.
  - Registra `commits_sem_handle` no resultado, que vai para `jobs` (RNF02).
  - Reprocessar não chama a rede.
- `prompt.py`: atributo `autores="@a, @b"` no `<trecho>`, e uma regra fixa: autoria só pelo handle, como aparece nos trechos.
- `responder.py`:
  - `_com_fontes` leva os autores para a `Fonte`.
  - Na abstenção, as duas vias acrescentam "Quem trabalhou na área: @a, @b", tirado dos trechos mais próximos com autoria. Na via do limiar, são os mais próximos mesmo acima do limiar. Nenhuma chamada extra ao LLM (RF14).
  - `Resposta.autores_sugeridos` guarda esses handles.
- `composicao.py`: monta a `IdentidadesGitHub` no worker.

### Interface

- `chat.py`: cada fonte mostra os autores ("por @a, @b"), e a abstenção mostra a sugestão.

### Banco

Nenhuma migração. `consultas.ativos` e `consultas.fontes` são JSON e ganham `autores`; `jobs.resultado` ganha `commits_sem_handle`.

### Import-linter

Sem contrato novo. `IdentidadesGitHub` fica em `adaptadores/github.py`, coberto pelos contratos atuais.

### Rastreio

| Parte | RF / RNF | CBB | Métrica |
| --- | --- | --- | --- |
| Autoria por arquivo e ativos A5 | RF13, RF15 | B4 | Cobertura de proveniência e acerto nas perguntas A5 do golden (SPEC-012) |
| Handle nos ativos A3 | RF13 | B4, C2 | Idem; responde "quem decidiu" junto com "por quê" |
| Sem e-mail, rótulo genérico, `commits_sem_handle` | RNF04, RNF02 | Suporte | Cobertura de proveniência: commits com handle sobre o total |
| Sugestão na abstenção | RF14 | B4, B2 | Taxa de abstenção correta (a sugestão não muda a marca) |
| Autores na fonte e no prompt | RF12, RF13 | B4 | Faithfulness nas perguntas A5 |

### Verificação

- **Testes com fakes:**
  - O e-mail nunca aparece num chunk, no bruto ou no resultado (teste com e-mail plantado).
  - Um representante por autor e lotes de 50.
  - O rótulo genérico e a contagem `commits_sem_handle`.
  - Ativos A5 por diretório, com permalink.
  - Autores no metadado, na fonte e no prompt.
  - Sugestão nas duas vias de abstenção.
  - Reprocessar sem rede.
- **Adaptador GitHub:** teste com servidor falso para a consulta por `oid` e o login nulo. Teste do Chroma com o metadado `autores`.
- **Passo manual:** reingerir o `fabricaTransparencia`. Perguntar "quem foram os principais atores do projeto?" e "quem trabalhou em `<diretório>`?", e conferir com `git shortlog -sne` (só localmente, sem gravar os e-mails) e com a página de contribuidores do GitHub.

### Riscos

- **Reingestão:** é necessária, com coleta de rede, porque as discussões precisam do autor. O custo de embedding sobe pouco (os ativos A5), mas a cota diária ainda pesa; usar o `--estimar` antes.
- **Commits sem conta ligada:** um e-mail de commit sem conta no GitHub não tem login. A cobertura real pode ser baixa, e a contagem em `jobs` mostra isso.
- **Repositório privado:** a consulta por `oid` usa o mesmo token de leitura da coleta e não abre acesso novo.

## Tarefas

- [x] 1. Domínio: autor opaco no commit, login nas discussões e comentários, `autores` no chunk e na fonte, `TipoFonte.AUTORIA` e `autoria.py`, com `handle`, rótulo genérico, bots e `autores_por_caminho` (testes)
- [x] 2. Adaptador git: id opaco do autor em `mensagens`, sem e-mail (teste com e-mail plantado)
- [x] 3. Porta `Identidades` e `IdentidadesGitHub`: consulta por `oid` em lotes e camada bruta `autores.json`; `author { login }` nas discussões (testes com servidor falso)
- [x] 4. Chroma: metadado `autores` (teste)
- [x] 5. Ativos e ingestão: autores nos ativos de arquivo e A3, ativos A5 por diretório e do repositório, `commits_sem_handle`, reprocessar sem rede; composição do worker (testes)
- [x] 6. Prompt e `responder`: autores no trecho e na fonte, sugestão de autores nas duas vias de abstenção (testes)
- [x] 7. Chat: autores nas fontes e sugestão na abstenção (teste `AppTest`)
- [x] 8. Docs: `visao-geral.md`, glossário (handle, A5), `aprendizados.md` se surgir armadilha


## Verificação

**2026-10-20, commit `46f6f7e`.** Oito critérios passaram. Um segue sem verificar e virou pendência: "quem trabalhou em X?". Por decisão do humano, a entrega segue para o `/revisar` assim mesmo.

O código é o mesmo da rodada de 2026-10-19 (`8208a95`): de lá para cá só mudaram `aprendizados.md` e esta spec. Por isso os dois passos manuais daquela rodada valem para este commit. A ingestão real não foi repetida. Os dados locais desta cópia não têm o `fabricaTransparencia` indexado, e o `.venv` quebrou durante a rodada (ver observações).

| Critério | Como | Resultado |
| --- | --- | --- |
| Autores no metadado e ativos A5 do repositório e por diretório, com link | `tests/aplicacao/test_autoria_ingestao.py` nesta rodada. Na rodada de 2026-10-19, 30 ativos A5 no índice real, e o resumo do repositório bateu com o `git log` | Passou |
| Ativos A3 com o autor pelo handle (commit, PR, issue, revisão, comentário) | `test_rastreador.py`, `test_identidades.py`, `test_autoria_ingestao.py` | Passou |
| "Quem foram os principais atores do projeto?" cita handles que batem com o GitHub | Passo manual de 2026-10-19 sobre o mesmo código: `@ldmfabio`, `@mateus-lopes` e `@gabriel04alves`, todos autores reais. Ressalva: a ordem não segue o `git log`, porque o resumo A5 do repositório não ficou entre as fontes | Passou, com ressalva (rodada anterior) |
| Handle, nunca nome nem e-mail; rótulo genérico; `commits_sem_handle` | Testes nesta rodada. Na rodada de 2026-10-19, a varredura dos 7 e-mails reais no catálogo, no Chroma e na camada bruta deu 0 ocorrências | Passou |
| A resposta mostra os autores dos arquivos citados | Teste `AppTest` | Passou |
| "Quem trabalhou em X?" bate com o `git log` | Não rodou: na primeira rodada, a cota de geração acabou; nesta, o ambiente local não tinha o índice. Pendência "Passo manual da SPEC-008" em `pendencias.md` | **Não verificado** |
| Sugestão de autores na abstenção | `test_abstencao_pelo_limiar_sugere_quem_trabalhou_na_area`, `test_abstencao_pelo_modelo_tambem_sugere`, `test_abstencao_mostra_a_sugestao_de_autores` | Passou |
| `lint-imports` | `uv run lint-imports` | Passou |
| Testes | `uv run pytest`, duas rodadas | Passou na segunda |

**Referência do `git log`** (rodada de 2026-10-19; commits sem merge por handle): `@mateus-lopes` 48, autor sem conta no GitHub 39, `@gabriel04alves` 21, `@ldmfabio` 8, `@eduardo-da-silva` 4, `@renan1811` 1.

**Observações, fora dos critérios:**

- **Teste instável:** na primeira rodada da suíte, `tests/app/test_admin.py::test_inventario_lista_metricas_e_pede_atualizacao` falhou. Sozinho, passou, e a suíte inteira passou na segunda rodada. A suíte levou 151 a 190 s aqui, contra 15 s na rodada anterior, e o `AppTest` tem tempo-limite. Parece lentidão do `/mnt/c` no WSL, não defeito.
- **`.venv` quebrado:** dois `uv` rodando ao mesmo tempo no `/mnt/c` deixaram o `python-dateutil` sem a pasta do pacote, e o app falhou no import do `pandas`. Um `uv sync` sem outro processo resolveu.
- Seguem as da rodada anterior: "Autoria de o repositório" em vez de "do repositório"; 39 de 121 commits (32%) sem handle; um commit com e-mail malformado (`=`).

Saída:

```
$ uv run pytest
1 failed, 460 passed, 1 deselected, 3 warnings in 190.69s
FAILED tests/app/test_admin.py::test_inventario_lista_metricas_e_pede_atualizacao
$ uv run pytest tests/app/test_admin.py::test_inventario_lista_metricas_e_pede_atualizacao
1 passed in 26.63s
$ uv run pytest
461 passed, 1 deselected, 3 warnings in 151.31s
$ uv run lint-imports
Contracts: 6 kept, 0 broken.
```

## Revisão acadêmica

**2026-10-20, commit `914e4ee`.** A pedido do humano, a revisão deixa de fora o passo manual "quem trabalhou em X?", que ficou como pendência ("Passo manual da SPEC-008"). A entrega fecha sem ajustes.

- **CBB:** B4 (registro de especialistas de domínio), pela autoria derivada do git (RF13), com a sugestão na abstenção (RF14) e o handle no lugar do e-mail (RNF04).
- **Objetivo específico:** 4 ("citação de fontes, indicação de proveniência"). Etapa da DSR: projeto e desenvolvimento, com a demonstração no `fabricaTransparencia`.
- **Sem ressalva:** rastreio, RAG e não agente (nenhuma chamada nova ao LLM; a sugestão é determinística), taxonomia (`ClasseAtivo.AUTORIA` do `Enum` único), escopo e prazo (caminho crítico do Núcleo).

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| E-mail dentro do texto ingerido (trailers `Co-authored-by`, código) não é mascarado; só o autor do commit vira id opaco | Aceito como está. Nos três repositórios locais não há trailer, e a varredura de 2026-10-19 não achou os e-mails dos autores no índice | Aceito; delimitação no texto: o RNF04 vale para a autoria, não para e-mails escritos no conteúdo dos repositórios |
| Sugestão de autores numa pergunta fora do domínio: a via do limiar usa os trechos mais próximos, mesmo acima dele | Aceito como está | Aceito; delimitação no texto: o sistema aponta quem trabalhou perto de onde a pergunta caiu, não quem sabe a resposta |
| Os ativos A5 disputam o top-k com A1, A2 e A3 e continuam na ablação "RAG sem A3" | Registrar para a SPEC-010 | Pendência "Classes presentes em cada configuração" |
| A skill (`references/arquitetura.md`) prevê a tabela `autoria` no SQLite; o repositório usa o metadado `autores` no Chroma e os ativos A5 | Registrar | Pendência em "Lacunas de documentação" |
| O texto do ativo A5 do repositório sai "Autoria de o repositório" | Registrar | Pendência "Português do ativo A5" |
| Passo manual "quem trabalhou em X?" | Fora desta revisão, por decisão do humano | Pendência "Passo manual da SPEC-008" |

**Para o texto:**

- **Cap. 4:** a autoria entra pela mesma recuperação, sem chamada extra. São três formas: o metadado `autores` nos chunks de arquivo, "por @handle" nos ativos A3 e os resumos A5 por diretório, com link para o histórico no GitHub. O e-mail vira hash no adaptador git, e o login sai da API do GitHub pelo SHA de um commit de cada autor. É a forma concreta de "A5 roteia para o tácito".
- **Cap. 5:** no `fabricaTransparencia`, 39 de 121 commits (32%) têm e-mail sem conta no GitHub. É um limite da proveniência derivada do git e um dado da cobertura B4 (SPEC-012).
- **Delimitações:** e-mails escritos no conteúdo dos repositórios não são mascarados; a sugestão na abstenção aponta proximidade, não competência; não há coautores, `--follow` nem `blame`.
- **Pergunta provável da banca:** "como sabem que a pessoa sugerida ainda sabe do assunto?" Resposta: o sistema mostra o período dos commits (primeira e última data no ativo A5) e não afirma competência; o perfil de especialista declarado ficou fora do escopo.

## Desvios e notas

- **Roadmap de 2026-10-18:** na verificação da SPEC-003, o humano pediu os autores de commits, PRs e revisões e decidiu que eles ficam aqui, pelo handle do GitHub, e não pelo nome do git (RF13). Os critérios ganharam a autoria da classe A3.

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

Desvios da implementação (2026-10-19):

- `Ingerir` recebe `identidades` como argumento opcional. Sem ele, que é o caso dos testes antigos, não há autoria nem ativos A5.
- Na issue e no PR, o login nulo (conta apagada ou bruto anterior à SPEC-008) não vira "autor sem conta no GitHub": o autor só fica de fora. O rótulo genérico vale para commits, em que o nulo quer dizer que o e-mail não tem conta ligada.
- A sugestão de autores na abstenção pelo limiar usa os trechos mais próximos, mesmo acima do limiar. Numa pergunta fora do domínio, como "bolo de cenoura", ela sugere quem trabalhou no que ficou mais perto, que pode não ter relação nenhuma. Fica para o `/verificar` e o `/revisar` se vale cortar a sugestão nessa via.
- No máximo 3 handles sugeridos (`MAXIMO_SUGERIDOS`), e o rótulo genérico nunca é sugerido.
- Os ativos A5 por diretório cobrem no máximo 40 diretórios, os com mais arquivos (`MAXIMO_DIRETORIOS_AUTORIA`), para limitar o custo de embedding.

Encerramento (2026-10-20):

- **Critério pendente:** o humano decidiu encerrar a spec com o critério "quem trabalhou em X?" desmarcado. Ele não rodou duas vezes: a cota de geração acabou em 2026-10-19, e o ambiente local não tinha o índice em 2026-10-20. O passo fica na pendência "Passo manual da SPEC-008", para fechar antes da SPEC-012.
