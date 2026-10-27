# SPEC-026: Gestão dos modelos no Admin: mapa de modelos por papel no perfil versionado

- **Status:** Aprovada (2026-10-27)
- **Tipo:** feat
- **Requisitos:** RF09, RF11, RF19, RNF03, RNF05
- **CBBs:** Suporte
- **ADRs relacionados:** ADR-0005, [ADR-0018](../../adr/0018-geracao-com-fallback-entre-provedores.md) (Aceito em 2026-10-27), ADR-0021, [ADR-0025](../../adr/0025-modo-multiagente-implementacao-propria.md) (Proposto), [ADR-0028](../../adr/0028-cadeia-de-modelos-por-papel.md) (Aceito em 2026-10-27)
- **Depende de:** SPEC-042, `pendência: ADR-0018` (fechada em 2026-10-27: ADR-0018 e ADR-0028 aceitos)
- **Marco:** Complementos
- **Branch:** `feat/026-gestao-modelos`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O admin escolhe numa página o modelo de cada papel (reescrita, orquestrador, os quatro especialistas, compositor, verificador, revalidação e a resposta do modo simples) e a cadeia de fallback de cada um, numa versão nova do perfil, em vez de editar o `.env`. Cada consulta registra a versão do perfil que tinha o mapa, o que fecha a lacuna de reprodutibilidade do ADR-0025 (o esforço por papel vem do `.env` e não cria versão).

Reescrita no roadmap de 2026-10-25 (segundo). O adaptador da Groq já existe (`GeradorOpenAICompativel`, SPEC-039), e a cadeia de fallback na sobrecarga e o mapa por papel vêm da SPEC-042. Aqui ficam a página e o perfil versionado.

## Fora do escopo

- Os adaptadores de geração e a lógica do fallback (SPEC-039 e SPEC-042).
- Modelo e chave por usuário (BYOK), trabalho futuro do ADR-0025.
- Fallback de embeddings: vetores de modelos diferentes não se comparam (ADR-0019, ADR-0023).
- O juiz do RAGAS (SPEC-011).
- Editar a chave de API pela tela.
- Temperatura, top-k, limiar e política de resposta na tela (SPEC-017).
- A CLI de avaliação e a gravação do mapa na rodada (SPEC-010). Aqui o `Responder` só ganha a versão fixada que ela vai usar.
- Escolher o modelo do modo simples e o gerador final da rodada (pendência "Gerador final igual entre as configurações"). A entrega dá o mecanismo (o papel `resposta` no mapa); a escolha segue com o humano.
- Listar os modelos que cada provedor oferece pela API: o admin digita o nome.

## Pronto quando

- [ ] O mapa papel → cadeia ordenada de (provedor, modelo) fica no perfil versionado. Um caso de uso de admin grava uma versão nova e confere o papel no núcleo (RF09, RF11, teste).
- [ ] A composição lê o mapa do perfil ativo. O `.env` serve só de semente para a primeira versão, e nenhum nome de modelo entra no núcleo (ADR-0021, teste).
- [ ] A página Admin › Modelos mostra os provedores, se cada chave existe (nunca o valor), o modelo e a cadeia de cada papel, e permite trocar o modelo e a ordem (`AppTest`).
- [ ] Um provedor sem chave no `.env` não pode ser escolhido: o caso de uso recusa no núcleo, e a página diz que variável falta, sem mostrar valor. O Ollama não tem chave e conta como configurado (RNF05, teste).
- [ ] As consultas registram a versão do perfil com o mapa, além do modelo que respondeu em cada etapa (RNF03, teste).
- [ ] Com a versão do perfil fixada e sem fallback, como a SPEC-010 vai montar a rodada, o `responder` usa o mapa daquela versão mesmo que o admin crie outra, e só o primeiro modelo de cada cadeia responde (RF19, teste no `Responder`; a CLI é da SPEC-010).
- [ ] O mapa é lido uma vez por pergunta: uma versão criada no meio da pergunta não mistura dois mapas (RNF03, teste).
- [ ] Passo manual: trocar pela página o modelo do compositor para outro provedor e responder uma pergunta com ao menos uma fonte clicável, em português (RF12, RNF06).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Validado com o RAG agêntico em 2026-10-27: o ADR-0018 e o ADR-0028 foram aceitos pelo humano, e a validação está em cada ADR. O "no `.env`" do ADR-0028 vira só semente.

### Desenho

O perfil passa a guardar o mapa papel → cadeia `provedor:modelo` já resolvido (papel acima do nível). O `Responder` lê a versão do perfil uma vez por pergunta e monta as cadeias dela; os níveis de esforço deixam de escolher modelo depois da semente. Um papel fora do mapa usa o modelo do perfil, na Gemini, como hoje.

| Camada | O que muda | Serve a |
| --- | --- | --- |
| `dominio/perfil.py` | `MapaModelos` (dataclass imutável): pares papel → tupla de `provedor:modelo`, na ordem de tentativa. Confere o formato, papel repetido, cadeia vazia e modelo repetido na cadeia; não conhece nome de provedor nem de modelo (ADR-0021). `ParametrosPerfil.modelos: MapaModelos` ou `None` nas versões anteriores | RF09, RNF03 |
| `portas` | `Perfis.obter(versao)`. Porta nova `ProvedoresGeracao`: `disponiveis()` devolve cada provedor com a variável da chave e se ela existe (nunca o valor), e `modelo(identificador)` devolve o `ModeloEscolhido`. O `SeletorModelos` sai do construtor do `Responder` e passa a ser montado do perfil a cada pergunta | RF09, RNF05 |
| `adaptadores/modelos.py` | `ProvedoresConfigurados` no lugar do `SeletorModelosFixo`: um gerador por provedor, criado na primeira vez, com a chave entregue pela composição | ADR-0018 |
| `adaptadores/sqlite` | Migração 021: `perfis.modelos TEXT` (JSON, nulo antes). `PerfisSqlite` grava, lê e ganha `obter`. Os gatilhos que recusam UPDATE e DELETE continuam | RNF03 |
| `aplicacao/modelos.py` (novo) | `MapaDeModelos` (leitura, admin): versão ativa, mapa por papel na ordem do fluxo e provedores. `DefinirModelos` (admin): recusa provedor desconhecido ou sem chave, dizendo a variável que falta, e cria a versão seguinte com os demais parâmetros do ativo. `SemearModelos`: se o ativo não tem mapa e o `.env` tem cadeias, cria uma versão com elas | RF09, RF11, RNF05 |
| `aplicacao/responder.py`, `multiagente/fluxo.py`, `simples.py` | As cadeias saem do perfil lido no início da pergunta e vão no `Pedido`. O modo simples usa o papel `resposta` na reescrita e na resposta; sem ele, o modelo do perfil (hoje sem mudança de comportamento). Parâmetro novo `versao_perfil`: fixa a versão (`Perfis.obter`) para a rodada | RF19, RNF03 |
| `composicao.py` | `_provedores(config)`: Gemini (chave obrigatória), Groq (`GROQ_API_KEY`), Ollama (sem chave, `OLLAMA_URL`). Na subida do app, `SemearModelos` com o mapa do `.env`. `ServicosApp` ganha `mapa_de_modelos` e `definir_modelos`. O `.env` deixa de valer depois da primeira versão com mapa | ADR-0021, RNF05 |
| `app/app_pages/modelos.py` (novo) | Admin › Modelos, entre Usuários e Painel: tabela dos provedores (variável e "definida" ou "—"), a versão ativa e um formulário com um campo por papel (`provedor:modelo`, separados por vírgula na ordem de tentativa; vazio é o modelo do perfil) e o botão "Salvar como versão N". O erro do caso de uso aparece num `st.error` | RF09, RF11 |
| Docs | `.env.example` (as variáveis de modelo viram semente), `visao-geral.md` (linha Modelos), `modelos.md` | RNF05 |

Contratos do import-linter: nenhum novo. Os atuais já impedem o app de importar adaptadores e o núcleo de importar `openai`, `groq` e `dotenv`. Sem dependência nova.

### Verificação de cada critério

| Critério | Como |
| --- | --- |
| Mapa no perfil e caso de uso de admin | Testes de domínio do `MapaModelos`, de `PerfisSqlite` (ida e volta, versão antiga sem mapa, imutável) e de `DefinirModelos` com usuário comum (recusado) |
| Composição pelo perfil, `.env` como semente | `test_composicao`: a semente cria a versão com mapa uma vez, e mudar o `.env` depois não muda o mapa. Busca de nome de modelo fora dos adaptadores e da composição |
| Página | `AppTest` de `modelos.py`: lista os provedores sem valor de chave, mostra o mapa, troca o compositor e a ordem e cria a versão seguinte |
| Provedor sem chave | Teste de `DefinirModelos` e `AppTest` com a mensagem que cita `GROQ_API_KEY` |
| Consultas com a versão e o modelo de cada etapa | Teste do `Responder` com gerador falso: `perfil_versao` da versão com mapa e `consultas_etapas.modelo` iguais às cadeias dela |
| Versão fixada sem fallback | Teste: fixa a versão 2, cria a 3, pergunta, e as etapas usam o mapa da 2; com sobrecarga no primeiro modelo, a pergunta falha |
| Um mapa por pergunta | Teste: o falso de `Perfis` muda o ativo durante a pergunta, e todas as etapas seguem a versão do início |
| Passo manual | `docs/testes-manuais/026-gestao-modelos.md`: trocar o compositor de provedor pela página, perguntar e ver a fonte clicável e o modelo no depurador |
| `lint-imports` e testes | `uv run lint-imports` e `uv run pytest` |

### RF, CBB e métrica

- RF09, RF11 e RNF05: CBB Suporte. Não muda as respostas avaliadas (natureza F2).
- RF19 e RNF03: alimentam a métrica de reprodutibilidade da SPEC-031. A rodada passa a congelar o mapa pela versão do perfil, o que simplifica a pendência "Mapa de modelos na rodada".
- C4: o painel continua separando por `consultas_etapas.modelo`.

### Riscos

- **Versão nova na primeira subida:** com cadeias no `.env`, a semente cria uma versão a mais do perfil. É o esperado, e fica registrado.
- **`.env` editado depois da semente:** não muda mais nada. O `.env.example` e a página dizem isso.
- **Mudança de assinatura do `Responder`:** muitos testes montam o `seletor`. A tarefa 4 troca os fakes num commit só.
- **`consultas.modelo`** continua sendo o modelo do perfil; o modelo real de cada chamada está nas etapas. O painel não muda.
- **Antecipação antes da avaliação:** a SPEC-010 passa a congelar o mapa pela versão do perfil, e não pelo `.env`. A nota de 2026-10-25 desta spec fica superada.

## Tarefas

- [ ] 1. `MapaModelos` no domínio e `ParametrosPerfil.modelos`, com testes
- [ ] 2. Migração 021 e `PerfisSqlite` com o mapa e `obter`, com testes
- [ ] 3. Porta `ProvedoresGeracao` e `ProvedoresConfigurados` no lugar do `SeletorModelosFixo`, com testes
- [ ] 4. `Responder` com o mapa do perfil lido por pergunta, o papel `resposta` no modo simples e a versão fixada, com testes (fakes migrados)
- [ ] 5. Casos de uso `MapaDeModelos`, `DefinirModelos` e `SemearModelos`, com testes
- [ ] 6. Composição: provedores, semente do `.env` e `ServicosApp`, com testes
- [ ] 7. Página Admin › Modelos, com `AppTest`
- [ ] 8. `.env.example`, `visao-geral.md`, `modelos.md` e o roteiro do passo manual

## Verificação de cada critério

| Critério | Como |
| --- | --- |
| Mapa no perfil e caso de uso de admin | Testes de domínio do `MapaModelos`, de `PerfisSqlite` (ida e volta, versão antiga sem mapa, imutável) e de `DefinirModelos` com usuário comum (recusado) |
| Composição pelo perfil, `.env` como semente | `test_composicao`: a semente cria a versão com mapa uma vez, e mudar o `.env` depois não muda o mapa. Busca de nome de modelo fora dos adaptadores e da composição |
| Página | `AppTest` de `modelos.py`: lista os provedores sem valor de chave, mostra o mapa, troca o compositor e a ordem e cria a versão seguinte |
| Provedor sem chave | Teste de `DefinirModelos` e `AppTest` com a mensagem que cita `GROQ_API_KEY` |
| Consultas com a versão e o modelo de cada etapa | Teste do `Responder` com gerador falso: `perfil_versao` da versão com mapa e `consultas_etapas.modelo` iguais às cadeias dela |
| Versão fixada sem fallback | Teste: fixa a versão 2, cria a 3, pergunta, e as etapas usam o mapa da 2; com sobrecarga no primeiro modelo, a pergunta falha |
| Um mapa por pergunta | Teste: o falso de `Perfis` muda o ativo durante a pergunta, e todas as etapas seguem a versão do início |
| Passo manual | `docs/testes-manuais/026-gestao-modelos.md`: trocar o compositor de provedor pela página, perguntar e ver a fonte clicável e o modelo no depurador |
| `lint-imports` e testes | `uv run lint-imports` e `uv run pytest` |

### RF, CBB e métrica

- RF09, RF11 e RNF05: CBB Suporte. Não muda as respostas avaliadas (natureza F2).
- RF19 e RNF03: alimentam a métrica de reprodutibilidade da SPEC-031. A rodada passa a congelar o mapa pela versão do perfil, o que simplifica a pendência "Mapa de modelos na rodada".
- C4: o painel continua separando por `consultas_etapas.modelo`.

### Riscos

- **Versão nova na primeira subida:** com cadeias no `.env`, a semente cria uma versão a mais do perfil. É o esperado, e fica registrado.
- **`.env` editado depois da semente:** não muda mais nada. O `.env.example` e a página dizem isso.
- **Mudança de assinatura do `Responder`:** muitos testes montam o `seletor`. A tarefa 4 troca os fakes num commit só.
- **`consultas.modelo`** continua sendo o modelo do perfil; o modelo real de cada chamada está nas etapas. O painel não muda.
- **Antecipação antes da avaliação:** a SPEC-010 passa a congelar o mapa pela versão do perfil, e não pelo `.env`. A nota de 2026-10-25 desta spec fica superada.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Mapa por papel no perfil versionado e caso de uso de admin
- [ ] Composição lendo o perfil, com o `.env` como semente
- [ ] Página Admin › Modelos
- [ ] Registro da versão nas consultas e mapa fixo na avaliação
- [ ] `.env.example` e `visao-geral.md`

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.

- Corte se o prazo apertar: o mapa fica fixo no `.env`, sem a página (alternativa do ADR-0018).
- Roadmap de 2026-10-25 (segundo): reescrita. Saíram o `GeradorGroq` (existe desde a SPEC-039, como `GeradorOpenAICompativel`) e a cadeia de fallback (SPEC-042). Entrou o mapa por papel do modo agêntico. Vem depois da avaliação: a rodada congela o mapa pelo `.env` e o registra (SPEC-010).
- `/plano` de 2026-10-27: antecipada pelo humano, antes da avaliação. O ADR-0018 e o ADR-0028 foram validados contra o RAG agêntico e aceitos. Critérios ajustados: a revalidação entra na lista de papéis; o critério da avaliação vira teste no `Responder` com a versão fixada (a CLI é da SPEC-010); entrou o critério de um mapa por pergunta; o Ollama conta como configurado, sem chave. O Fora do escopo ganhou a CLI de avaliação, a escolha do gerador final e a lista de modelos pela API.

