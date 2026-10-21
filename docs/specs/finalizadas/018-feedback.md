# SPEC-018: Feedback nas respostas

- **Status:** Concluída (2026-10-21)
- **Tipo:** feat
- **Requisitos:** RF17, RNF04, RF18
- **CBBs:** C4
- **ADRs relacionados:** ADR-0001
- **Depende de:** SPEC-007
- **Marco:** Complementos
- **Branch:** `feat/018-feedback`
- **PR:** [#26](https://github.com/gabriel04alves/rag-fabrica/pull/26)

## Objetivo

O usuário avalia cada resposta com `st.feedback` e um comentário opcional, e o voto fica ligado à consulta. Se a avaliação com bolsistas entrar, o feedback vira dado de utilidade percebida, e esta spec sobe para o marco Avaliação.

## Fora do escopo

- Questionário da avaliação com bolsistas.
- Exportar o feedback. (Mostrar os números no painel entrou na tarefa 7, na revisão acadêmica.)
- Feedback por fonte citada ou por trecho; o voto é da resposta inteira.
- Feedback nas respostas gravadas antes desta entrega: as mensagens antigas não sabem de que consulta vieram.

## Pronto quando

- [x] Cada resposta do chat, inclusive a abstenção, tem `st.feedback` (polegar para cima ou para baixo) e um campo opcional de comentário.
- [x] O voto e o comentário ficam gravados e ligados à linha de `consultas` (RF17, teste).
- [x] Votar de novo na mesma resposta atualiza o voto em vez de duplicá-lo, e desmarcar o voto o retira (teste).
- [x] Só quem fez a pergunta avalia a resposta, conferido no núcleo (teste).
- [x] O feedback guarda o id pseudônimo, nunca o e-mail (RNF04, teste).
- [x] Segredos no comentário são mascarados antes de gravar (RF18, teste).
- [x] O termo de consentimento menciona as avaliações e os comentários, numa versão nova (RNF04, teste).
- [x] Ao reabrir a conversa, cada resposta mostra o voto e o comentário já dados (`AppTest`).
- [x] Admin › Painel mostra, no período, o total de respostas avaliadas, a taxa de votos 👍 e quantas têm comentário, sem o texto do comentário (teste; tarefa 7).
- [x] `uv run lint-imports` passa (RNF01).
- [x] Testes passam.

Mudanças em relação ao rascunho: a abstenção também recebe voto, desmarcar retira o voto, a conferência do dono no núcleo, a máscara do comentário e o voto mostrado ao reabrir viraram critérios; o termo de consentimento entrou por decisão do humano. As respostas antigas e o feedback por fonte entraram em "Fora do escopo".

## Plano

Uma tabela nova (`feedback`, migração 15), uma porta nova (`Feedbacks`), dois casos de uso e o widget no chat. A resposta passa a saber de que consulta veio, e o termo de consentimento ganha a versão 2. Nenhuma dependência nova, nenhum contrato novo do import-linter.

### Decisões do plano

| Decisão | Motivo |
| --- | --- |
| `Catalogo.registrar_consulta` devolve o id da linha, e `Resposta` ganha `consulta_id: int \| None = None`, preenchido pelo `responder` | É a única forma de ligar o voto à consulta (RF17) sem procurar a consulta por texto ou horário. A CLI de avaliação usa o mesmo `responder` (RF19); o campo a mais não muda a resposta. |
| O `consulta_id` vai no JSON de `mensagens.resposta` | O chat redesenha o histórico a partir do banco depois de cada pergunta. Sem o id na mensagem, o widget não saberia que consulta avaliar. As mensagens antigas leem `None` e ficam sem widget. |
| Polegar (`st.feedback("thumbs")`), voto 0 ou 1 | É o que o RF17 pede, sem escala. Uma escala Likert pertence ao questionário da avaliação com bolsistas, fora do escopo. O voto binário dá uma taxa simples de respostas úteis. |
| Uma linha por consulta: `consulta_id` é a chave de `feedback`, gravada com `INSERT ... ON CONFLICT DO UPDATE` | Cada consulta tem um dono só, então "votar de novo atualiza" sai da própria chave, sem duplicar. |
| Desmarcar o voto apaga a linha, e o comentário vai junto | O `st.feedback` deixa desmarcar. Guardar um comentário sem voto criaria um terceiro estado que o RF17 não pede. |
| O dono é conferido no núcleo: o `usuario` da consulta precisa ser o pseudônimo de quem vota | Mesma regra das conversas (`_da_pessoa`): só o dono abre a conversa e, portanto, só ele avalia. A interface não decide quem pode votar. |
| Comentário com `sem_segredos` e no máximo 1.000 caracteres, conferidos no núcleo | RF18: o comentário é texto livre, como a pergunta. O limite também vai no `max_chars` do campo. |
| O comentário fica num `st.popover("Comentar")` com um `st.form`, que só aparece depois do voto | O formulário evita um rerun a cada tecla. O voto grava na hora, pelo `on_change` do `st.feedback`. |

### Partes

| Parte | Módulo | Serve a |
| --- | --- | --- |
| Domínio: `Voto` (`NEGATIVO = 0`, `POSITIVO = 1`), `Feedback` (consulta, usuário pseudônimo, voto, comentário, registrado em), `TAMANHO_COMENTARIO = 1000`. `Resposta.consulta_id`. | `dominio/feedback.py`, `dominio/modelos.py` | RF17, RNF04 |
| Porta `Feedbacks`: `dono(consulta_id) -> str \| None` (o `usuario` da consulta), `gravar(feedback)` (cria ou atualiza), `retirar(consulta_id)` e `da_conversa(conversa_id) -> dict[int, Feedback]`. `Catalogo.registrar_consulta` passa a devolver `int`. Fake em `tests/fakes.py`. | `portas/__init__.py` | RF17 |
| SQLite: `015_feedback.sql` com `feedback` (`consulta_id` chave e FK para `consultas` com cascata, `usuario NOT NULL`, `voto` com `CHECK (voto IN (0, 1))`, `comentario NOT NULL DEFAULT ''`, `criado_em`, `atualizado_em`). `FeedbacksSqlite`. `registrar_consulta` devolve o `lastrowid`. O `consulta_id` entra e sai do JSON da mensagem. | `adaptadores/sqlite/` | RF17, RNF04 |
| `responder`: devolve a resposta com o `consulta_id` gravado. Na falha nada muda: a exceção segue e não há resposta para avaliar. | `aplicacao/responder.py` | RF17, RF16 |
| Casos de uso: `AvaliarResposta(usuario, consulta_id, voto, comentario="")` confere o dono, mascara e limita o comentário e grava; com `voto=None`, retira. `FeedbackDaConversa(usuario, conversa_id)` confere o dono da conversa e devolve os votos por consulta. | `aplicacao/feedback.py` | RF17, RF18, RNF04 |
| Composição: `FeedbacksSqlite` e os dois casos de uso em `ServicosApp`. | `composicao.py` | RNF01 |
| Interface: em `mostrar`, a resposta com `consulta_id` ganha `st.feedback` com `default` no voto salvo e `on_change` que chama `AvaliarResposta`; com voto dado, o popover "Comentar" com o comentário salvo, `max_chars` e "Enviar". O voto gravado aparece com um `st.toast` curto. | `app/app_pages/chat.py` | RF17 |
| Termo de consentimento: "as suas avaliações das respostas e os comentários" na lista do que fica registrado, e `VERSAO_TERMO = 2`. Quem aceitou a versão 1 aceita de novo no próximo acesso, pelo fluxo da SPEC-014. O texto segue provisório (`PENDENTE:`) até o orientador validar. | `dominio/consentimento.py` | RNF04 |
| Documentação: `visao-geral.md` (porta, tabela e fluxo), RF17 em `docs/requisitos/funcionais.md` (voto binário, desmarcar e dono) e `feedback` no glossário, se ainda não estiver. | docs | — |

**Contratos do import-linter:** nenhum novo. `aplicacao/feedback.py` é núcleo e não importa SDK; o chat só chama os casos de uso.

**CBB e métrica:** o RF17 completa o C4 (analytics de uso) com o sinal de utilidade percebida ao lado do log do RF16. Na avaliação offline (golden, RAGAS) o feedback não entra: as rodadas não passam pelo chat. Se a avaliação com bolsistas entrar (pendência "Com o Fábio"), a taxa de votos positivos por projeto e o cruzamento com abstenção e classe recuperada viram dado da SPEC-012 ou do Cap. 4; esta entrega só garante que o dado existe e se liga à consulta.

### Como cada critério será verificado

| Critério | Verificação |
| --- | --- |
| Widget em cada resposta, inclusive a abstenção | `AppTest` do chat: uma resposta e uma abstenção, cada uma com um `feedback`; mensagem antiga, sem `consulta_id`, sem widget. |
| Ligado à consulta | Teste do `responder` (o `consulta_id` da resposta é o da consulta registrada), do SQLite (o id volta do `registrar_consulta` e do JSON da mensagem) e `AppTest`: votar grava a linha de `feedback` daquela consulta. |
| Votar de novo e desmarcar | Teste do caso de uso e do SQLite: dois votos, uma linha com o último; `voto=None` apaga. |
| Só o dono | Teste do `AvaliarResposta` e do `FeedbackDaConversa` com outro usuário (`AcessoNegado`) e com consulta inexistente (`ValueError`). |
| Pseudônimo | Teste SQLite: a linha de `feedback` tem o pseudônimo e o e-mail não aparece em nenhuma coluna. |
| Máscara e limite | Teste do caso de uso com um token plantado no comentário (`[segredo removido]` gravado) e com 1.001 caracteres (recusado). |
| Termo | Teste do domínio (o texto cita avaliações e comentários, versão 2) e o teste existente do consentimento pendente com quem aceitou a versão 1. |
| Voto mostrado ao reabrir | `AppTest`: com o feedback já gravado, o widget vem com o voto e o popover com o comentário. |
| `lint-imports` e testes | `uv run lint-imports` e `uv run pytest`. |
| Passo manual | Votar e comentar uma resposta real no app, reabrir a conversa e conferir a linha no banco. Gasta uma geração; se a cota não deixar, fica em `testes-manuais/`. |

### Riscos

- O `AppTest` cobre o `st.feedback` (`at.feedback`), mas o conteúdo do `st.popover` pode não ser simulado. Se não for, o comentário fica testado no caso de uso e o `AppTest` confere só o voto; o envio do comentário vai para o passo manual.
- O `st.feedback` guarda o estado pela `key`; se a `key` for a mesma em duas conversas, o voto de uma apareceria na outra. A `key` usa o `consulta_id`, único no banco.
- Mudar o retorno de `registrar_consulta` toca o fake e os testes que o usam; o valor de retorno era ignorado, então nenhum chamador quebra.
- O termo de consentimento (`dominio/consentimento.py`, provisório) falava de perguntas, respostas e fontes, não de avaliações e comentários. Decidido pelo humano no `/plano` (2026-10-21): incluir no termo e subir para a versão 2. Todo usuário aceita de novo no próximo acesso.

## Tarefas

Cada tarefa vira um commit, e cada tarefa de código tem teste.

1. [x] Domínio e portas: `Voto`, `Feedback`, `Resposta.consulta_id`, a porta `Feedbacks`, o retorno de `registrar_consulta` e os fakes, com testes do domínio.
2. [x] SQLite: migração 015, `FeedbacksSqlite`, o id devolvido por `registrar_consulta` e o `consulta_id` no JSON da mensagem, com testes (chave única, cascata, pseudônimo).
3. [x] `responder` com o `consulta_id` e os casos de uso `AvaliarResposta` e `FeedbackDaConversa`, com testes (dono, atualizar, retirar, máscara, limite).
4. [x] Composição e interface: o widget e o comentário no chat, com `AppTest`.
5. [x] Termo de consentimento: avaliações e comentários, versão 2, com teste.
6. [x] Documentação: `visao-geral.md`, RF17, glossário e a nota da versão 2 do termo na pendência "Com o Fábio".
7. [x] Painel: caso de uso e números do feedback no Admin › Painel (respostas avaliadas, taxa de 👍, respostas com comentário), sem o texto do comentário nem o pseudônimo, com teste e `AppTest`. Veio da revisão acadêmica: sem leitura, o feedback do C4 não chega ao Cap. 5.

## Verificação

Verificada em 2026-10-21 no commit `dd4e2d9`, com a árvore limpa. A rodada anterior (`e3858ad`) cobriu os critérios 1 a 9; a tarefa 7 (revisão acadêmica) acrescentou o critério do painel, e todos foram conferidos de novo pela suíte inteira.

| Critério | Como | Resultado |
| --- | --- | --- |
| `st.feedback` e comentário em cada resposta, inclusive a abstenção | `tests/app/test_chat.py` (`test_resposta_tem_feedback_e_o_voto_fica_ligado_a_consulta`, `test_abstencao_tambem_recebe_feedback`) e passo manual no app real | Passou |
| Voto e comentário ligados à linha de `consultas` (RF17) | `test_voto_fica_ligado_a_consulta_com_o_pseudonimo`, `test_comentario_fica_gravado_com_o_voto` | Passou |
| Votar de novo atualiza; desmarcar retira | `test_votar_de_novo_troca_o_voto_sem_duplicar`, `test_retirar_apaga_o_voto` e passo manual | Passou |
| Só quem perguntou avalia (núcleo) | `test_so_quem_perguntou_avalia`, `test_feedback_da_conversa_so_para_o_dono` | Passou |
| Id pseudônimo, nunca o e-mail (RNF04) | `test_feedback_guarda_o_pseudonimo_e_nunca_o_email` | Passou |
| Segredos mascarados no comentário (RF18) | `test_comentario_sai_com_os_segredos_mascarados` | Passou |
| Termo cita avaliações e comentários, versão nova (RNF04) | `test_termo_cita_as_avaliacoes_e_os_comentarios`, `test_consentimento_de_versao_antiga_e_recusado` | Passou |
| Conversa reaberta mostra voto e comentário | `test_conversa_reaberta_mostra_o_voto_e_o_comentario` e passo manual | Passou |
| Admin › Painel mostra respostas avaliadas, taxa de 👍 e com comentário, sem o texto (tarefa 7) | `test_avaliacoes_do_periodo`, `test_o_painel_nao_carrega_o_comentario_nem_quem_votou`, `test_le_o_voto_e_se_ha_comentario_sem_o_texto`, `test_painel_mostra_as_avaliacoes_sem_o_comentario` | Passou |
| `uv run lint-imports` passa (RNF01) | Comando | Passou |
| Testes passam | `uv run pytest` | Passou |

Saída real:

```text
747 passed, 1 deselected, 5 warnings in 29.81s
Contracts: 6 kept, 0 broken.
```

Passo manual (aceite do termo v2, 👍 com comentário, troca para 👎, desmarcar, reabrir a conversa): passou, segundo o humano.

## Revisão acadêmica

Revisada em 2026-10-21 nos commits `62ddb46` (tarefas 1 a 6) e `09a9761` (tarefa 7, pedida pela primeira revisão).

- **CBB e objetivo:** C4 (analytics de uso), pelo RF17, com RF16 (painel), RNF04 e RF18. Avança o objetivo específico 5 (uso e qualidade percebida), na etapa de demonstração da DSR. Fora do caminho crítico; não muda o cronograma nem a ordem de corte.
- **Sem ressalva:** rastreio, métrica (a taxa de votos positivos sai do painel), RAG e não agente (o `responder` só devolveu o id da consulta), avaliação com o mesmo `responder` (RF19), taxonomia e A3 intocadas, segredos e pseudônimo (o painel lê só o voto e se há comentário, nunca o texto nem o pseudônimo), escopo.

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| O feedback era gravado, mas nada o lia | Ajustar nesta entrega | Tarefa 7, feita e verificada (`aefc1f9`) |
| O comentário é texto livre, só com segredos mascarados | Aceitar como está: o termo v2 cobre o comentário, o id é pseudônimo e a análise é agregada | Delimitação para o texto |
| A skill descreve o RF17 de forma mais curta que o repositório (polegar 0/1, abstenção, desmarcar, dono no núcleo, números no painel) | Divergência apontada; a skill acompanha na próxima mudança dela | Nota aqui |
| Sem a coluna `origem` em `consultas`, o painel misturaria consultas da avaliação (RF19) com as do uso real | Sem ação aqui: já é a pendência `PENDENTE:` do `PainelDeUso`, resolvida na SPEC-010. O feedback só nasce no app, então a taxa de votos não é afetada | Aceito |

**Para o texto:**
- Cap. 4: o voto binário (polegar) em vez de escala Likert, porque a escala pertence ao questionário da avaliação com bolsistas; a chave única por consulta, em que votar de novo troca o voto e desmarcar o retira; o dono conferido no núcleo; o painel que mostra só números, sem o texto do comentário.
- Cap. 5: a taxa de votos positivos e a taxa de respostas com comentário como métricas de uso do C4, lidas do painel e agregadas por período.
- Delimitação: o comentário é livre e só tem os segredos mascarados.
- Pergunta provável da banca: o voto de quem sabe pouco do assunto vale como medida de qualidade? Resposta: é utilidade percebida, não corretude; a corretude vem do RAGAS e do golden.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- **`/implementar` (2026-10-21):**
  - O risco do `st.popover` não se confirmou: o `AppTest` do Streamlit 1.66 simula o conteúdo dele e o envio do formulário. O comentário ficou testado também na interface, e não só no caso de uso. A armadilha (o campo do formulário perde o valor se o teste roda o app antes do clique) está em `aprendizados.md`.
  - Votar de novo mantém o comentário já gravado: o `on_change` do `st.feedback` repassa o comentário salvo. Só desmarcar o voto apaga os dois.
  - `FeedbackDaConversa` reaproveita `_da_pessoa` de `aplicacao/conversas.py` para conferir o dono, em vez de repetir a regra.
  - A versão do esquema subiu para 15, e os dois testes que conferem o `user_version` acompanharam.
  - O id da consulta vai para a `Resposta` também na CLI de avaliação, que usa o mesmo `responder` (RF19). Não muda o texto nem as fontes.
- **`/implementar`, tarefa 7 (2026-10-21):** o painel lê o feedback pelo `Catalogo.listar_consultas`, com um `LEFT JOIN` em `feedback` que traz só o voto e se há comentário. A `ConsultaRegistrada` ganhou `voto` e `comentada`, e o `Painel`, `avaliadas`, `comentadas` e `taxa_positiva`. Assim o `PainelDeUso` não ganhou dependência nova, e o texto do comentário nem sai do banco. O período é o da consulta, como nos outros números do painel. No fake, `FeedbacksFalsos` grava no dicionário `feedback` do `CatalogoFalso`, o mesmo que o painel lê.
