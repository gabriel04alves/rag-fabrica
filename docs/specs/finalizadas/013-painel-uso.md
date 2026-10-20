# SPEC-013: Painel de uso

- **Status:** Concluída (2026-10-20)
- **Tipo:** feat
- **Requisitos:** RF16 (painel), RNF04, RF18 (exibição)
- **CBBs:** C4
- **ADRs relacionados:** ADR-0001, ADR-0002, ADR-0005
- **Depende de:** SPEC-002, SPEC-006
- **Marco:** Avaliação (2026-11-01)
- **Branch:** `feat/013-painel-uso`
- **PR:** [#20](https://github.com/gabriel04alves/rag-fabrica/pull/20)

## Objetivo

O admin acompanha o uso numa página com os gráficos nativos do Streamlit e vê a lista das perguntas sem resposta, que são lacunas de documentação da Fábrica e alimentam o objetivo específico 6. O repositório trata o RF16 inteiro como Must, e a skill chama o painel de parte Should; por isso ele fica fora do caminho crítico.

## Fora do escopo

- Métricas da avaliação (SPEC-010 a SPEC-012).
- Feedback dos usuários (SPEC-018).
- A coluna `origem` (chat ou avaliação) em `consultas`: entra na SPEC-010, junto com o filtro do painel por ela.
- Classes recuperadas por tipo de pergunta: depende do RF08 e do golden (SPEC-004 e SPEC-012).
- Mascarar a pergunta na gravação: segue com a SPEC-014. Aqui o painel só mascara na exibição.
- Exportar o painel em CSV.

## Pronto quando

- [x] A página Admin › Painel mostra as consultas por dia, por projeto e por classe recuperada, com gráficos nativos do Streamlit.
- [x] A página mostra o total de consultas, a taxa de abstenção, os erros e a mediana de latência e de tokens do período (C4, RNF09).
- [x] O admin escolhe o período: últimos 7, 30 ou 90 dias, ou tudo.
- [x] A página lista as consultas que terminaram em abstenção, com data, projeto, escopo, classes recuperadas e a via da abstenção (limiar ou modelo), sem o texto da pergunta.
- [x] A página lê `consultas` só por casos de uso, que conferem o papel de admin no núcleo (teste).
- [x] O texto da pergunta não sai do banco para o painel, e com ele nenhum e-mail (RNF04) nem segredo digitado (RF18) (teste).
- [x] `uv run lint-imports` passa (RNF01).
- [x] Testes passam.

Mudou no `/plano`: entraram os números do período (a métrica do C4 em `avaliacao.md` inclui latência e tokens), o filtro de período, a via da abstenção e o segredo na pergunta, que o painel passaria a exibir.

## Plano

### Leitura

O caso de uso lê as consultas do período por uma porta nova e agrega em Python puro, no núcleo. O volume é pequeno (centenas de consultas no TCC), e a agregação fica testável com o catálogo falso, sem SQLite. Não há migração: `consultas` já tem tudo desde as migrações 8 a 10.

| Camada | Módulo | O que muda | Serve |
| --- | --- | --- | --- |
| Domínio | `dominio/painel.py` (novo) | `ConsultaRegistrada`: o que o painel lê de uma linha (data, pergunta, projeto id e nome, escopo, classes recuperadas, abstenção, via, erro, latência, tokens). Sem o `usuario`: o painel não precisa dele (RNF04). `Painel`: totais, as três séries e a lista de abstenções. | RF16, C4 |
| Portas | `Catalogo.listar_consultas(desde: datetime \| None)` | Método novo, só leitura. | RF16 |
| Adaptador | `CatalogoSqlite.listar_consultas` | `SELECT` em `consultas`; as classes saem do JSON `ativos` (distintas por consulta). Linhas da fatia vertical, com colunas nulas, viram "sem projeto" e abstenção desconhecida. | RF16 |
| Aplicação | `aplicacao/painel.py` (novo) | `PainelDeUso(usuario, periodo)`: `exigir_admin`, lê, agrega e oculta e-mails e segredos da pergunta com `segredos.mascarar` e um padrão de e-mail. Dia no fuso de Araquari (`America/Sao_Paulo`), passado pela composição: o banco grava UTC, e uma pergunta às 22 h cairia no dia seguinte. | RF16, RF11, RNF04, RF18 |
| Composição | `composicao.py` | `painel_de_uso` em `ServicosApp`. | RNF01 |
| Interface | `app/app_pages/painel.py` (novo), `app/main.py`, `app/tabelas.py` | Página Admin › Painel: `st.segmented_control` do período, `st.metric` dos números, `st.bar_chart` por dia, por projeto e por classe, e `st.dataframe` das abstenções. Rótulo das classes pelo nome do `Enum` com o código A1–A5 (ADR-0015). | RF16, C4 |

### Agregação

- **Por dia:** consultas por data local, com os dias sem consulta preenchidos com zero, para o gráfico não esconder lacunas.
- **Por projeto:** agrupa pelo `projeto_id` e rotula com o nome da consulta mais recente, porque projetos podem ser renomeados (SPEC-028). Sem id: "Sem projeto".
- **Por classe recuperada:** quantas consultas recuperaram ao menos um trecho de cada classe. Uma consulta conta uma vez por classe. É o dado que mostra se as perguntas de "por quê" buscam a classe A3.
- **Abstenções:** `abstencao = 1`, da mais recente para a mais antiga. Consultas com erro (abstenção nula) não entram na lista e são contadas à parte.
- **Medianas:** de latência e de tokens de entrada e saída, só das consultas sem erro e com o valor gravado.

### Fronteiras

Nenhum contrato novo do import-linter. A página só chama `casos.painel_de_uso`; os contratos atuais já proíbem SQLite e adaptadores na interface.

### Verificação dos critérios

| Critério | Como |
| --- | --- |
| Gráficos por dia, projeto e classe | Teste da agregação no núcleo; `AppTest` confere os três gráficos; passo manual no app com o banco local. |
| Números do período e filtro | Teste da agregação com consultas dentro e fora do período; `AppTest` troca o período. |
| Lista de abstenções | Teste da agregação e `AppTest` da tabela. |
| Papel de admin no núcleo | Teste: `PainelDeUso` com usuário comum levanta `AcessoNegado`. |
| Sem e-mail e sem segredo | Teste do caso de uso e `AppTest` com uma pergunta plantada com e-mail e token `ghp_`. |
| Fronteiras e testes | `uv run lint-imports` e `uv run pytest`. |

### Riscos

- **Consultas da avaliação no painel:** sem a coluna `origem`, as perguntas do golden vão entrar no painel e distorcer o C4. Hoje não existe avaliação, então o painel só tem consultas do chat. Fica a pendência para a SPEC-010 (já registrada em `pendencias.md`), com um `PENDENTE:` no caso de uso.
- **Dados reais pobres:** o banco local tem poucas consultas, quase todas do humano num só projeto. O painel funciona, mas o dado para o objetivo 6 só aparece com uso real (SPEC-014).
- **Fuso fixo:** `America/Sao_Paulo` fica na composição, como configuração, não no núcleo.
- **Pergunta em texto puro no banco:** o painel mascara na exibição, mas o banco segue com a pergunta crua até a SPEC-014.

Sem dependência nova e sem ADR: `zoneinfo` é da biblioteca padrão.

## Tarefas

- [x] 1. Domínio `ConsultaRegistrada` e `Painel`, e a porta `Catalogo.listar_consultas`, com o catálogo falso (teste de porta).
- [x] 2. `CatalogoSqlite.listar_consultas`, com classes a partir de `ativos` e linhas antigas com colunas nulas (teste do adaptador).
- [x] 3. Caso de uso `PainelDeUso`: papel de admin, período, agregações, medianas e ocultação de e-mail e segredo (testes).
- [x] 4. Composição: `painel_de_uso` em `ServicosApp` e o fuso (teste da composição).
- [x] 5. Página Admin › Painel, navegação e tabela das abstenções (`AppTest`).
- [x] 6. Documentos: `visao-geral.md` (página e porta) e `estado.md`.
- [x] 7. Tirar o texto da pergunta do painel (pedido do humano depois da verificação): `ConsultaRegistrada` sem `pergunta`, o adaptador não a lê, o caso de uso não mascara mais e a tabela ganha a coluna das classes recuperadas (testes).

## Verificação

**2026-10-20**, commit `55aaf7d`. Segunda rodada, depois da tarefa 7 (texto da pergunta fora do painel). A primeira, em `a24d556`, passou com a pergunta mascarada.

| Critério | Como | Resultado |
| --- | --- | --- |
| Gráficos por dia, projeto e classe | Testes da agregação (fuso, dias vazios, classe contada uma vez por consulta); `AppTest` com 3 gráficos; `AppTest` e passo manual no app com o banco local | Passou |
| Números do período e filtro | Testes da agregação e do período em dias locais; `AppTest` troca para Tudo. No banco local: 40 consultas, 32% de abstenção, 1 erro, 6,9 s e 1439 / 168 tokens, iguais nos três períodos porque todas as consultas são dos últimos 3 dias | Passou |
| Lista de abstenções com data, projeto, escopo, classes e via, sem o texto | Teste da agregação e `AppTest` da tabela (colunas Data, Projeto, Escopo, Classes e Via). No banco local: 6 linhas, 2 sem via (gravadas antes da migração 10); passo manual confirmado pelo humano | Passou |
| Papel de admin no núcleo | `test_usuario_comum_nao_ve_o_painel` (`AcessoNegado`) | Passou |
| Texto da pergunta, e-mail e segredo fora do painel | `test_o_painel_nao_carrega_o_texto_da_pergunta` (`ConsultaRegistrada` sem `pergunta`; e-mail e token `ghp_` plantados fora do `repr`) e `test_painel_nao_mostra_o_texto_da_pergunta`; no banco local, nenhuma das 6 perguntas e nenhum `@` na página | Passou |
| `lint-imports` | `uv run lint-imports` | Passou |
| Testes | `uv run pytest` | Passou |

```
================ 510 passed, 1 deselected, 3 warnings in 16.32s ================
Contracts: 6 kept, 0 broken.
```

## Revisão acadêmica

**2026-10-20**, commit `991fc4b`.

- **CBB:** C4 (analytics de uso), pelo RF16 (painel), com RNF04 e RF18 na exibição.
- **Objetivo:** específico 6 (lacunas de KAM como recomendações), em parte: o painel aponta onde faltou evidência, por projeto, escopo e classe, sem o texto da pergunta.
- **DSR:** demonstração; o painel produz o dado de uso para a avaliação e para o Cap. 5.
- **Passaram sem ressalva:** RAG e não agente (o painel não chama o LLM), classe do `Enum` único, sem caminho de avaliação paralelo, nenhum dado sensível exibido e `PENDENTE:` da coluna `origem` (SPEC-010). Fora do caminho crítico.

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| Sem o texto da pergunta, o objetivo 6 perde o *sobre o quê* das lacunas | Levar ao orientador | `pendencias.md`, "Com o Fábio, lacunas sem o texto da pergunta" |
| A abstenção pelo limiar não grava trechos e aparece sem classes | Registrar como pendência | `pendencias.md`, "Trechos da abstenção pelo limiar" |
| A skill descreve o painel com o texto da pergunta (RF16) | Registrar como pendência; `docs/requisitos/funcionais.md` alinhado | `pendencias.md`, "RF16 na skill" |
| Taxa de abstenção exclui do denominador as consultas com erro e as da fatia vertical | Aceito | Definição explícita no Cap. 5 |

### Para o texto

- **Cap. 4:** a página Admin › Painel como instância do CBB C4: números do período (consultas, taxa de abstenção, erros, latência e tokens medianos, RNF09), consultas por dia, projeto e classe recuperada, e as abstenções. A agregação fica no núcleo, testável sem banco; o dia é o de Araquari, porque o banco grava em UTC.
- **Cap. 4, privacidade:** por minimização (LGPD, RNF04), o texto da pergunta não sai do banco para o painel, e o usuário nunca aparece. É a justificativa da delimitação do objetivo 6.
- **Cap. 5:** a taxa de abstenção é calculada sobre as consultas sem erro com abstenção registrada. Dado local de 2026-10-20: 40 consultas, 32% de abstenção, 1 erro, latência mediana de 6,9 s e 1.439 / 168 tokens medianos. A contagem por classe recuperada mostra se as perguntas buscam a classe A3.
- **Pergunta da banca que abre:** "como as lacunas viraram recomendações se o painel não mostra a pergunta?" A resposta depende da pendência com o orientador.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- **2026-10-20, depois da verificação de `a24d556`:** o humano pediu que o conteúdo da pergunta não seja exibido ao admin. Entre ocultar o texto, anonimizá-lo (tirar handles e nomes) ou mostrar só termos-chave, ele escolheu ocultar. A lista de abstenções mostra data, projeto, escopo, classes recuperadas e via, e o texto nem é lido do banco (minimização, RNF04). Com isso, o mascaramento de e-mail e segredo na exibição deixa de existir, e os critérios da lista e da privacidade foram reabertos (tarefa 7). Custo: o painel diz *onde* faltou evidência, não *sobre o quê*; isso afeta o objetivo específico 6 e foi para `pendencias.md`.
