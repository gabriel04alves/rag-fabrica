# SPEC-007: Chat conversacional com escopo e abstenção

- **Status:** Em andamento
- **Tipo:** feat
- **Requisitos:** RF06, RF14, RF10 (regras fixas), RNF06
- **CBBs:** B2, B3
- **ADRs relacionados:** ADR-0001, ADR-0003, ADR-0005, ADR-0010
- **Depende de:** SPEC-002, SPEC-006
- **Marco:** Núcleo (2026-10-25)
- **Branch:** `feat/007-chat-conversacional`
- **PR:** [#16](https://github.com/gabriel04alves/rag-fabrica/pull/16)

## Objetivo

O usuário conversa com histórico salvo, num escopo fixo de um projeto e seus repositórios. O sistema reescreve a pergunta com o histórico, busca nas collections do escopo com limite por repositório, responde em português citando as fontes e se abstém quando não há evidência acima do limiar.

## Fora do escopo

- Sugerir na abstenção quem trabalhou na área e mostrar autoria (SPEC-008).
- Documentos enviados no escopo (SPEC-016).
- Política de resposta editável (SPEC-017); aqui só as regras fixas do código.
- Feedback (SPEC-018) e mermaid (SPEC-019).

## Pronto quando

- [x] As conversas do usuário ficam na barra lateral e reabrem com o histórico (RF06).
- [x] Uma pergunta de acompanhamento, como "e no frontend?", é respondida com o contexto da anterior (RF06; passo manual descrito na Verificação).
- [x] Cada conversa tem escopo fixo; trocar o escopo abre conversa nova, e uma conversa nunca mistura projetos (B3, teste).
- [x] A busca junta o top-k de cada collection do escopo com limite por repositório (teste).
- [ ] Sem resultado acima do limiar do perfil, o sistema se abstém, e uma pergunta sobre projeto inexistente recebe abstenção (RF14, teste).
- [x] Cada pergunta faz no máximo duas chamadas ao LLM, reescrita e resposta, sem ferramentas nem laços (teste com LLM falso que conta as chamadas).
- [x] As regras fixas ficam no código: citar fontes, abster-se, não exibir segredos e tratar o contexto recuperado como dado, delimitado no prompt (RF10, teste do montador do prompt).
- [x] A resposta sai em português mesmo com fontes em inglês (RNF06; passo manual).
- [x] A recuperação mantém um só trecho por caminho e intervalo de linhas: a versão mais próxima entre os ramos (pendência "Versões quase iguais no top-k", teste).
- [x] O rótulo da fonte e o prompt mostram o ramo quando ele não é o padrão (pendência "Ramo na citação", RF12, teste).
- [x] `consultas` registra abstenção, projeto, conversa e pergunta reescrita (pendência "Campos que faltam em `consultas`", teste do adaptador).
- [x] Quando a pergunta ou um trecho traz algo com cara de segredo, a resposta alerta sem repetir o valor e recomenda remover ou rotacionar (RF18, decisão do humano em 2026-10-19; teste do prompt e da detecção).
- [x] `uv run lint-imports` passa (RNF01).
- [x] Testes passam.

## Plano

Decisões do humano em 2026-10-19, sobre as pendências que apontavam para esta spec:

| Pendência | Decisão |
| --- | --- |
| Versões quase iguais no top-k | Um trecho por `(repositório, caminho, linhas)`: fica o mais próximo |
| Ramo na citação | Rótulo e prompt mostram o ramo quando não é o padrão |
| Campos de `consultas` | Abstenção, projeto (id e nome), conversa e pergunta reescrita |
| Segredo na pergunta | Sem máscara; o modelo alerta sem repetir o valor e recomenda remover ou tratar. A gravação em texto puro segue aberta em `pendencias.md` |

### Domínio (`dominio/`)

- `conversa.py`: `Conversa` (id, usuário pseudônimo, projeto id e nome, repositórios fixos, título, criada_em) e `Mensagem` (papel, texto, resposta serializável, criada_em). O escopo é imutável: trocar escopo é criar outra conversa (B3).
- `Resposta` ganha `abstencao: bool`; `Consulta` ganha `abstencao`, `projeto_id`, `projeto`, `conversa_id` e `pergunta_reescrita`.
- `Fonte` ganha `ramo` e `ramo_padrao`; `rotulo()` acrescenta "(ramo X)" quando diferem. `Chunk.fonte()` recebe o ramo padrão do `RepositorioIndexado`.

### Portas (`portas/`)

- `Conversas` (`Protocol`): `criar`, `listar(usuario)`, `obter(id, usuario)`, `acrescentar(conversa_id, mensagens)`, `mensagens(conversa_id)`. `obter` recusa conversa de outro usuário.
- `Gerador` não muda: a reescrita é outra chamada ao mesmo `gerar`.

### Aplicação (`aplicacao/`)

- `responder.py`: `__call__(usuario, pergunta, escopo, historico=(), projeto=None, conversa_id=None)`. Com histórico vazio, uma chamada ao LLM (a avaliação continua assim, RF19); com histórico, a primeira chamada reescreve a pergunta como autônoma, e a segunda responde. Nunca mais de duas, sem ferramentas nem laço (regra 1 da skill).
- `_recuperar`: top-k de cada collection; corta pelo limiar; deduplica por `(repo, caminho, linhas)`; aplica `LIMITE_POR_REPOSITORIO = ceil(k/2)` quando o escopo tem mais de um repositório, e só então fica com os k mais próximos. A constante fica no código, como candidata ao perfil na SPEC-017.
- Abstenção (RF14): sem trecho após o limiar, a resposta é a mensagem fixa de abstenção, com `abstencao=True` e sem chamar o gerador de resposta. A sugestão de autores fica para a SPEC-008.
- `prompt.py`: `INSTRUCOES` ganha a regra de segredos (alertar, não repetir, recomendar remoção ou rotação) e a do histórico; `montar_conteudo` põe o atributo `ramo` no `<trecho>` quando não é o padrão e o histórico num bloco `<historico>`, também tratado como dado. `INSTRUCOES_REESCRITA` e `montar_reescrita(historico, pergunta)` para a primeira chamada. O histórico mandado vai até as últimas `N_MENSAGENS = 6`.
- `segredos.py`: `contem_segredo(texto) -> bool`, reaproveitando os padrões de `mascarar`. Quando a pergunta tem segredo, o conteúdo do prompt ganha uma nota para o modelo alertar.
- `conversas.py`: casos de uso `IniciarConversa(usuario, projeto, repositorios)`, `ListarConversas(usuario)`, `AbrirConversa(usuario, id)` e `Perguntar(usuario, conversa_id, pergunta)`. O `Perguntar` monta o escopo a partir da conversa, chama o `Responder` com o histórico e grava as duas mensagens. Uma conversa nunca recebe um repositório fora do seu projeto (B3).

### Adaptadores e banco

- Migração `009_conversas.sql`: tabelas `conversas` (usuario, projeto_id, projeto_nome, repositorios JSON, titulo, criada_em) e `mensagens` (conversa_id FK, papel, texto, resposta JSON, criada_em), e as colunas novas de `consultas`.
- `adaptadores/sqlite`: `ConversasSqlite` e o `registrar_consulta` com os campos novos.
- `composicao.py`: monta os casos de uso novos em `ServicosApp`.

### Interface (`app/app_pages/chat.py`)

- Barra lateral: botão "Nova conversa" com seletor de projeto e repositórios, e a lista das conversas do usuário, que reabre o histórico do banco (RF06). Na conversa aberta, o escopo aparece só para leitura.
- A abstenção aparece com um aviso próprio (`st.info`), diferente da resposta com fontes.
- Só casos de uso; nada de Chroma ou Gemini (RNF01). Uso a skill `developing-with-streamlit` nessa tarefa.

### Import-linter

Sem contrato novo: `conversas.py` fica na aplicação, e o adaptador, em `adaptadores/sqlite`. Os 6 contratos atuais cobrem esses arquivos.

### Rastreio

| Parte | RF / RNF | CBB | Métrica |
| --- | --- | --- | --- |
| Conversas e reescrita | RF06 | B2 | Passo manual de acompanhamento |
| Escopo fixo por conversa | RF06, RF01 | B3 | Recall@k sem mistura de projetos |
| Limite por repositório e dedup | RF06 | B2, B3 | Recall@k e Precision@k (SPEC-010) |
| Abstenção e registro | RF14, RF16 | B2, C4 | Taxa de abstenção correta (golden), perguntas sem resposta (objetivo 6) |
| Regras fixas no prompt | RF10, RF12, RF18, RNF06 | Suporte | Faithfulness (RAGAS) |
| Ramo no rótulo | RF12 | C2 | Proveniência citável |

### Verificação

- Testes de unidade com fakes: contador de chamadas do `Gerador` (1 sem histórico, 2 com histórico, 0 na abstenção), dedup, limite por repositório, ramo no rótulo, montador do prompt (delimitadores, regras, histórico como dado), recusa de conversa de outro usuário e de repositório fora do projeto.
- Teste do adaptador SQLite: migração 009, ida e volta de conversas e mensagens, colunas novas de `consultas`.
- Passo manual no app com um projeto real: pergunta, depois "e no frontend?"; reabrir a conversa pela barra lateral; pergunta sobre projeto inexistente; resposta em português com fonte em inglês.
- `uv run pytest` e `uv run lint-imports`.

### Riscos

- A reescrita soma latência a cada pergunta de acompanhamento (a pendência RNF09 já espera esse dado; vai para a verificação).
- O `ceil(k/2)` é uma escolha de código, sem perfil; se distorcer a avaliação, vai para o perfil na SPEC-017.
- A pergunta com segredo fica gravada em texto puro em `consultas` e `mensagens` por decisão do humano; a pendência continua aberta para a SPEC-014.
- A mudança de assinatura do `Responder` toca os testes da SPEC-006; o histórico tem padrão vazio para não quebrar o RF19.

## Tarefas

- [x] 1. Domínio: `Conversa`, `Mensagem`, `abstencao` em `Resposta`, campos novos em `Consulta`, ramo em `Fonte` (testes)
- [x] 2. Migração 009 e `ConversasSqlite`, com as colunas novas de `consultas` (testes do adaptador)
- [x] 3. Recuperação: dedup por caminho e linhas e limite por repositório (testes)
- [x] 4. Prompt: regras de segredo e histórico, ramo no trecho, prompt de reescrita; `contem_segredo` (testes do montador)
- [x] 5. `Responder` com histórico: reescrita, abstenção explícita, no máximo duas chamadas, registro dos campos novos (teste com contador)
- [x] 6. Casos de uso de conversas, com escopo fixo e dono conferido, e a composição (testes)
- [x] 7. Página de chat com conversas na barra lateral, seletor de escopo e aviso de abstenção
- [x] 8. Docs: `visao-geral.md`, `pendencias.md` (fechar três e atualizar a de segredos), `glossario.md`
- [x] 9. Marcador de abstenção: quando os trechos não respondem, o modelo começa com um marcador fixo, e o núcleo transforma a resposta em abstenção, sem fontes e com `abstencao` (correção da verificação, opção c, decisão do humano em 2026-10-19; teste)
- [x] 10. Limiar inicial do perfil calibrado em 0,40 com as consultas reais da verificação (teste)

## Verificação

**2026-10-19, commit `d552318`.** Um critério falhou: a abstenção no sistema real.

| Critério | Como | Resultado |
| --- | --- | --- |
| Conversas na barra lateral e reabertura com o histórico | `test_conversa_fica_na_barra_lateral_e_reabre_com_o_historico`; passo manual do humano no app | Passou |
| Acompanhamento com o contexto da anterior | Casos de uso do app com a Gemini real: "Como funciona o login?" e depois "e no frontend?", reescrita como "Como funciona o login no frontend?" (consulta 25) | Passou |
| Escopo fixo, sem misturar projetos | `test_conversa_nunca_mistura_projetos`, `test_iniciar_recusa_repositorio_de_outro_projeto`, `test_acompanhamento_reescreve_com_o_historico_e_o_escopo_fica_fixo` | Passou |
| Top-k por collection com limite por repositório | `tests/aplicacao/test_recuperacao.py` | Passou |
| Abstenção sem evidência e para projeto inexistente | Testes com limiar baixo passam. No sistema real, com o perfil v1 (limiar 2,0), "Qual o cronograma do projeto Zeppelin?" (consulta 26) não se absteve: o modelo respondeu que não havia informação e citou 2 fontes | **Falhou** |
| No máximo duas chamadas ao LLM | `test_nunca_passa_de_duas_chamadas`, `test_com_historico_reescreve_e_depois_responde`, `test_abstencao_nao_chama_o_gerador_da_resposta` | Passou |
| Regras fixas no código, contexto delimitado | `tests/aplicacao/test_prompt.py` | Passou |
| Resposta em português | Consultas 24 a 26, com fontes em inglês e em português | Passou |
| Um trecho por caminho e linhas | `test_mantem_so_a_versao_mais_proxima_de_cada_caminho_e_linhas` | Passou |
| Ramo no rótulo e no prompt | `test_rotulo_mostra_o_ramo_quando_nao_e_o_padrao`, `test_trecho_de_outro_ramo_leva_o_ramo_na_origem_e_no_atributo`, `test_fonte_de_outro_ramo_sai_com_o_ramo` | Passou |
| `consultas` com abstenção, projeto, conversa e reescrita | `test_consulta_grava_abstencao_projeto_conversa_e_reescrita`; consultas 24 a 26 no banco real | Passou |
| Alerta de segredo sem repetir o valor | `test_pergunta_com_segredo_pede_o_alerta`, `test_pergunta_com_segredo_pede_alerta_sem_mascarar` | Passou |
| `lint-imports` | `uv run lint-imports` | Passou |
| Testes | `uv run pytest` | Passou |

**Por que a abstenção falhou.** No índice real, a menor distância cosseno não separa a pergunta fora do escopo das legítimas:

| Pergunta | Menor distância |
| --- | --- |
| Qual a stack do projeto? | 0,278 |
| e no frontend? | 0,286 |
| Como funciona o login? | 0,356 |
| Qual o cronograma do projeto Zeppelin? | 0,365 |
| Qual a receita de bolo de cenoura? | 0,420 |

Perguntas legítimas anteriores chegaram a 0,371 (consultas 1 a 23). Um limiar de 0,36 faria o passo passar, mas por ajuste ao teste. Com o limiar 2,0, quem "se abstém" é o modelo, sem a marca `abstencao` e mostrando as fontes consultadas, o que também infla o RF12. A correção é decisão do humano (veja "Desvios e notas").

**Latência real (pendência do RNF09):** 4,1 s sem histórico, 7,9 s com a reescrita e 4,5 s, com o `gemini-3.8-flash`. A reescrita soma cerca de 3,8 s.

Saída:

```
$ uv run pytest
423 passed, 1 deselected, 3 warnings in 13.52s
$ uv run lint-imports
Contracts: 6 kept, 0 broken.
```

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

Desvios da implementação (2026-10-19):

- A porta `Conversas.obter` recebe só o id; quem confere o dono é o núcleo (`_da_pessoa` em `aplicacao/conversas.py`), não o adaptador. O plano punha o usuário na porta, mas a regra de acesso fica no núcleo, como o RF11.
- A reescrita usa temperatura 0 (`TEMPERATURA_REESCRITA`), fora do perfil: é paráfrase, não criação.
- `consultas.conversa_id` ficou sem chave estrangeira: o log não depende da conversa, e a avaliação grava consultas sem conversa.
- Se a resposta falha, nada vai para o histórico da conversa; a falha fica só em `consultas`.
- A mensagem de abstenção mudou para "Não encontrei nos repositórios do escopo evidência suficiente para responder a essa pergunta."
- O `Perguntar` tira do escopo o repositório que saiu do projeto ou do índice depois de a conversa começar, e recusa a pergunta se o projeto foi removido.

Achado da verificação (2026-10-19): o limiar de distância sozinho não basta para a abstenção no índice real (tabela em "Verificação"). Opções para o `/implementar`, a decidir com o humano: (a) calibrar o limiar do perfil semeado com as consultas reais e aceitar que perguntas próximas do domínio, como a do Zeppelin, passem para o modelo; (b) tratar como abstenção a resposta em que o modelo declara não ter encontrado, com um marcador fixo pedido no prompt, sem chamada extra ao LLM; (c) as duas.

Correção (2026-10-19, opção c): o prompt pede o marcador `SEM_EVIDENCIA` quando os trechos não respondem, e o núcleo troca essa resposta pela abstenção, sem fontes e com o que falta. Os trechos ficam no registro. O limiar do perfil semeado passou a 0,40. A semente só vale para banco novo: no banco local, que já tem a v1 com 2,0, a v2 com 0,40 precisa ser criada pelo caso de uso `CriarVersaoPerfil`, porque a página Admin › Configuração (RF09) ainda não existe.
