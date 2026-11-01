# SPEC-049: Prontidão para o deploy: travas da ingestão, armazenamento, capacidade e explicabilidade

- **Status:** Concluída (2026-11-01)
- **Tipo:** feat (era test; no `/plano` de 2026-10-31 ganhou as travas de recursos e absorveu a SPEC-047)
- **Requisitos:** RNF02, RNF07, RNF09; toca RF02, RF03, RF06, RF12, RF13, RF14, RF16; objetivos específicos 2 (rastreio CBB → requisito) e 4 (recuperação com citação, proveniência e registro de uso)
- **CBBs (KM):** B2 e A4 (Parte A); B5, A2 e B4 (Parte B). Até 2026-10-31 a spec usava a KAM: C1, C3 e Suporte; B2, B4 e C4
- **ADRs relacionados:** ADR-0003, ADR-0009, ADR-0011, ADR-0012, ADR-0023, ADR-0027 (Parte A); [ADR-0025](../../adr/0025-modo-multiagente-implementacao-propria.md) e [ADR-0026](../../adr/0026-resposta-aberta-com-atribuicao-de-origem.md) (Propostos), ADR-0018, ADR-0028 (Parte B)
- **Depende de:** SPEC-048 no roadmap; antecipada pelo humano no `/plano` de 2026-10-31 (ver Desvios e notas)
- **Marco:** Avaliação (cerca de 2026-11-08, a confirmar com o orientador), antes da rodada da SPEC-010; a Parte B serve ao marco Texto
- **Absorveu:** a [SPEC-047](../abandonadas/047-explicabilidade-rag-agentico.md), que virou a Parte B, por pedido do humano
- **Branch:** `feat/049-capacidade-ingestao`
- **PR:** [#52](https://github.com/gabriel04alves/rag-fabrica/pull/52)

## Objetivo

Deixar o artefato pronto para subir no servidor da Fábrica sem derrubá-lo, saber quanto ele custa e deixá-lo explicável para quem chega: orientador, banca e a próxima equipe da Fábrica. Pedido do humano no `/plano` de 2026-10-31, que juntou as SPEC-047 e 049 numa entrega e num documento só.

**Parte A: travas, armazenamento e capacidade.**

1. **Travas.** A ingestão tem teto de CPU e de memória, e o consumo do worker não cresce com o tamanho dos binários do repositório. Uma ingestão grande pode ficar lenta, mas não derruba a máquina nem o app.
2. **Armazenamento.** Como os dados ficam guardados (camada bruta, Chroma, SQLite, volumes), quanto cresceram até aqui e se é mesmo preciso guardar o clone inteiro de cada repositório.
3. **Capacidade e operação.** Medidas em repositórios grandes, a projeção para os 46 repositórios e um guia de operação com o Docker documentado e os recursos mínimos do servidor.

Parte da medida já foi feita à mão pelo humano: a ingestão do `fabricaPainel_frontEnd` no Compose (job 13, 2026-10-30: 75 ramos, 1.365 textos, 18 min 40 s, EmbeddingGemma 2 em CPU). Ela entra no relatório como a primeira medida, e esta spec completa o que faltou nela (pico de RAM, tempo por etapa, disco).

**Parte B: explicabilidade do RAG agêntico e revisão da documentação.**

4. **RAG agêntico explicado.** Um documento em `docs/arquitetura/` explica o RAG agêntico como ele está no código: o que cada agente faz, com que entrada, saída e modelo, por que existe e por que a divisão é essa, o motivo de cada escolha fina e o ponto da literatura que a sustenta. É a base do Cap. 4: a justificativa de desempenho vem de trabalhos que já mostraram o ganho, e o texto a transpõe para o cenário da Fábrica (roadmap de 2026-10-30, segundo: o foco é a explicabilidade, não a comparação entre os modos).
5. **Documentação coerente com o código.** A documentação do repositório é conferida contra o código, para que se ache, sem ler o código, o que o sistema faz, como os dados andam e como operá-lo.

## Achados do `/plano` (2026-10-31)

Medidos nos 46 clones que o inventário (SPEC-002) já deixou em `dados/bruto/` e no volume `rag-fabrica_dados`:

| Achado | Medida | Consequência |
| --- | --- | --- |
| O clone faz checkout do ramo padrão, e nada lê a cópia de trabalho | 203 MB de checkout contra 174 MB de `.git` nos 46 clones (54%); `fabricaWeather`: 137 MB, só 18 MB de `.git` | Clonar com `--no-checkout` corta mais da metade da camada bruta sem mudar o índice |
| `ColetorGit._blobs` lê todos os blobs de todos os ramos na memória, de uma vez, antes de qualquer filtro | `fabricaWeather`: 4 blobs maiores que 200 KB somam 249 MB descomprimidos | A RAM do worker cresce com os binários e arquivos gigantes, que a seleção descarta depois (`TAMANHO_MAXIMO` de 200 KB, `selecao.py`) |
| O PyTorch usa todos os núcleos, e o Compose não limita CPU nem memória | 8 núcleos, sem `cpus` nem `mem_limit` no `compose.yaml` | Uma ingestão disputa a CPU com o app; um pico de RAM derruba a máquina (já aconteceu na SPEC-032, pendência "RAM do embedder local") |
| O worker roda um job por vez | `ExecutarProximoJob` consome a fila em série | A concorrência já tem trava; falta a de recursos |
| Volumes no Compose de teste | `dados` 446 MB (Chroma 55 MB, camada bruta com 46 clones), `modelos` 1,5 GB, imagem 3,96 GB | O disco não é o gargalo; RAM e tempo de CPU são |

## Fora do escopo

Parte A:

- Otimizar a velocidade da ingestão ou da busca (lote, quantização, outro embedder, ONNX). Um gargalo vira sugestão nesta spec ou pendência.
- Servir o embedder num processo só (SPEC-035) e decidir a pendência "RAM do embedder local": aqui só entra o dado.
- Clone parcial (`--filter=blob:limit`) ou apagar o clone depois da ingestão: mudam o ADR-0009 ou o ADR-0011. Se as medidas o justificarem, viram um ADR Proposto e uma pendência, sem implementação.
- Mudar o embedder, o chunking, o `TAMANHO_MAXIMO` ou o limite de ramos (ADR-0023, ADR-0027).
- Instalar ou configurar o servidor da Fábrica, e o HTTPS (pendência "HTTPS no endereço público").
- Mexer nas collections dos três projetos do golden: a medida usa outros repositórios.
- Rodar a medida durante a rodada da SPEC-010, porque as duas disputariam a CPU.

Parte B:

- Comparar o modo simples com o agêntico por experimento (a SPEC-037 foi abandonada).
- Mudar código, prompts ou o teto de chamadas. Uma inconsistência achada entre o documento e o código vira sugestão nesta spec ou um `/hotfix`.
- Escrever o capítulo no Overleaf.
- Aceitar os ADR-0025 e 0026: é decisão do humano.

## Pronto quando

### Parte A: travas (código, com teste)

- [x] O coletor clona com `--no-checkout`, e um clone antigo com cópia de trabalho continua funcionando. Ingestão e inventário dão as mesmas contagens com e sem checkout (teste com repositório git de verdade).
- [x] O coletor só lê o conteúdo dos blobs até um tamanho máximo, recebido da composição e igual ao `TAMANHO_MAXIMO` da seleção. Os arquivos maiores continuam na árvore do mapa, e as contagens do inventário e os chunks da ingestão não mudam (teste com um blob acima do limite).
- [x] O embedder local usa no máximo `RAG_EMBEDDER_THREADS` threads, lido só pela composição; sem a variável, fica o padrão do PyTorch (teste com o carregador falso).
- [x] O `compose.yaml` limita CPU e memória do worker e do app por variáveis com padrão (`RAG_WORKER_CPUS`, `RAG_WORKER_MEMORIA`, `RAG_APP_CPUS`, `RAG_APP_MEMORIA`), e o worker recebe as threads iguais às CPUs. `docker compose config` mostra os limites.
- [x] Com o worker morto por falta de memória, o job termina em erro com motivo, não fica em execução (RNF02): conferido no Compose com um limite baixo de propósito, e o app continua respondendo.

### Parte A: limites da fila e visibilidade (pedido do humano no `/implementar` de 2026-10-31)

- [x] No máximo `RAG_INGESTOES_SIMULTANEAS` jobs executam ao mesmo tempo (padrão 1), mesmo com mais de um worker: a vaga é reservada no mesmo `UPDATE` que reserva o job (teste no SQLite e no fake).
- [x] A fila recusa pedidos acima de `RAG_FILA_MAXIMA` jobs pendentes ou em execução (padrão 60), com `FilaCheia`; a interface, a agenda e os botões tratam a recusa como pedido pulado, não como falha.
- [x] O worker grava a RAM do processo em cada progresso e, acima de `RAG_WORKER_MEMORIA_MAX_MB`, para o job com erro legível (variável, valor, etapa e o que fazer), antes do OOM do kernel.
- [x] Admin › Repositórios mostra, ao vivo (5 s): fila (pendentes, em execução e o limite), a RAM do worker contra o teto, cada job em execução com etapa, textos, tempo e RAM, o aviso de "sem sinal" quando um job em execução não grava progresso há mais de 5 min, e as falhas recentes com a mensagem inteira (inclusive memória e OOM).

### Parte A: armazenamento e capacidade (medida)

- [x] Uma tabela traz, para os 46 repositórios, os textos a embeddar (`rag-worker ingerir --estimar`), com e sem o limite de ramos, e o disco do clone (`.git` e checkout).
- [x] Além do `fabricaPainel_frontEnd`, um ou dois repositórios grandes são escolhidos pela tabela, com o motivo registrado.
- [x] Na ingestão de cada um, no Compose com as travas, ficam medidos o tempo total e de cada etapa, os textos por segundo, o pico de RAM do worker e o disco da camada bruta e do Chroma, antes e depois das travas no repositório com blobs grandes. O comando e a saída ficam no relatório.
- [x] Com os índices grandes carregados, ficam medidas a latência do `responder` no modo agêntico, em ao menos 5 perguntas (`consultas`), e a RAM do app (RNF09).
- [x] O custo de uma sincronização sem mudanças e, se houver commit novo no período, o de uma com mudanças, é medido num dos grandes (RF03).
- [x] `docs/arquitetura/capacidade.md` explica como os dados ficam guardados (camadas, volumes, tabelas, collections), quanto cada um cresce por repositório e por chunk, responde se é preciso clonar todos os repositórios e projeta tempo, disco, RAM e custo diário da sincronização para os 46. Declara a máquina usada e, se houve falha, a saída real (RNF02).
- [x] `docs/processo/operacao-servidor.md` documenta o Docker (imagem, serviços, volumes, variáveis, travas, healthcheck, logs, atualização, backup e restauração do volume `dados`), a ordem da ingestão inicial pela fila, a janela da agenda de sincronização e os recursos mínimos e recomendados do servidor (RNF07).
- [x] O dado de RAM fica anotado na pendência "RAM do embedder local", sem decidi-la.

### Parte B: explicabilidade e documentação

- [x] Para cada papel (orquestrador, especialistas de código e mapa, documentação, porquê e autoria, compositor e verificador), `docs/arquitetura/rag-agentico.md` traz a função, a entrada, a saída, o papel e o modelo no mapa do perfil, as chamadas que consome dentro do teto de 9 e o motivo de existir. Cada item aponta o arquivo e a função do código (conferência lado a lado na Verificação).
- [x] A divisão dos especialistas por classe da taxonomia (classes A1, A2, A3, A5) fica justificada como instanciação do constructo, com a ligação a cada CBB (KM B5, A2 e B4).
- [x] As escolhas finas têm o motivo e a origem (ADR, spec ou consulta do passo manual): o teto de 9 chamadas, as k vagas por especialista, a escalada única do verificador, `[n]` e `[geral]`, as duas vias de abstenção, o mapa como contexto fixo, a linha do tempo, a busca em duas etapas dos ramos, o ramo nomeado, o fallback só na sobrecarga e sem fallback na avaliação, e a queda para o modo simples com plano inválido.
- [x] Um diagrama mermaid mostra o caminho de uma pergunta no modo agêntico, do `Perguntar` ao registro em `consultas` e `consultas_etapas`.
- [x] Cada afirmação de ganho de desempenho aponta uma referência candidata da literatura marcada "a conferir". Nenhuma referência é inventada: sem fonte conhecida, o item fica como "procurar referência".
- [x] Uma tabela de rastreio CBB → requisito → funcionalidade → métrica cobre os seis CBBs que o artefato instrumenta ou apoia (KM B2, B3, B5, A2, B4 e A4) e aponta a spec de avaliação que mede cada métrica.
- [x] Uma seção reúne as delimitações que as pendências mandam "declarar no texto", cada uma com o link para a pendência, e outra reúne os trabalhos futuros (as specs abandonadas no roadmap de 2026-10-30, segundo, e as sugestões das specs).
- [x] A documentação geral foi conferida contra o código e corrigida onde divergia: `README.md`, `AGENTS.md` (Comandos e Stack), `docs/README.md`, `docs/arquitetura/visao-geral.md` e os `README.md` dos pacotes de `src/rag_fabrica/`. Cada divergência achada e a correção ficam listadas em "Desvios e notas"; a que exige mudar código vira sugestão ou pendência, não correção.
- [x] `visao-geral.md`, `docs/README.md` e o `README.md` apontam para os documentos novos (`rag-agentico.md`, `capacidade.md`, `operacao-servidor.md`).

## Plano

### Parte A: travas (KM A4; RNF02, RNF07)

| Peça | Onde | O que muda | Teste |
| --- | --- | --- | --- |
| Clone sem checkout | `adaptadores/git.py` (`capturar`) | `git clone --no-checkout --quiet`. Os clones antigos ficam como estão; o guia traz o comando que apaga a cópia de trabalho de um clone antigo | `tests/adaptadores/` com repositório git real: captura igual com e sem checkout |
| Blobs com teto | `adaptadores/git.py` (`_versoes`, `_blobs`) | `ls-tree -r -l -z` dá o tamanho; blob acima do teto não é lido (fica na árvore do padrão, não vira `Arquivo`). O teto entra no construtor de `ColetorGit`, e a composição passa o `TAMANHO_MAXIMO` de `aplicacao/selecao.py` | Blob acima do teto: fora dos arquivos e dentro da árvore; inventário e chunks iguais aos de antes |
| Threads do embedder | `adaptadores/local.py`, `composicao.py`, `.env.example` | `torch.set_num_threads(n)` na carga, com `n` de `RAG_EMBEDDER_THREADS`; sem a variável, nada muda | Carregador falso registra as threads; composição rejeita valor não inteiro ou menor que 1 |
| Limites do Compose | `docker/compose.yaml` | `cpus` e `mem_limit` por serviço, com padrão; `RAG_EMBEDDER_THREADS` do worker igual a `RAG_WORKER_CPUS`. Os padrões saem das medidas (tarefa 6) | `docker compose config`; passo manual do OOM |

Antes de fixar o teto de blob, a tarefa confere se um texto acima de 200 KB entra hoje em alguma contagem do inventário (`levantamento.py`). Se entrar, o coletor devolve o arquivo grande com o tamanho e sem conteúdo, e a seleção o descarta como hoje; o critério "contagens iguais" decide.

Sem ADR: as quatro peças não mudam o índice nem o que é guardado de histórico. O clone continua completo no histórico (ADR-0011) e a camada bruta continua em disco (ADR-0009). Sem dependência nova. Nenhum contrato novo do import-linter: a composição já importa `aplicacao.selecao`, e o adaptador só recebe um inteiro.

### Parte A: medidas (KM B2 e A4; RNF02, RNF07, RNF09; RF03)

- **Estimativa nos 46:** um script no scratchpad roda `rag-worker ingerir <repo> --estimar` em cada repositório do inventário e junta a saída com o `du` do `.git` e do checkout. Precisa de rede (discussões e identidades); os 4 repositórios vazios aparecem como falha, com a mensagem.
- **Tempo por etapa sem mudar código:** a CLI já imprime `[progresso]` no stderr a cada etapa e lote; a medida põe a hora em cada linha no shell. Os jobs da fila guardam só o último progresso, então a medida pela CLI é a fonte do tempo por etapa.
- **Pico de RAM:** no Compose, `memory.peak` do cgroup do contêiner (ou `docker stats` amostrado), com `docker compose run --rm worker rag-worker ingerir <repo>`; no host, `/usr/bin/time -v`. O Painel é refeito com `--reprocessar` (sem rede) para ganhar pico e etapas.
- **Antes e depois das travas:** o repositório com blobs grandes (provavelmente `fabricaWeather`) é medido no commit de antes da tarefa 2 e depois dela.
- **Latência:** 5 perguntas no chat do Compose sobre os repositórios grandes, lidas de `consultas` (latência e etapas em `consultas_etapas`). O modo simples não é medido: desde 2026-10-30 é só a queda do agêntico.
- **Sincronização:** `rag-worker ingerir` sem `--reprocessar` num repositório já indexado mede o custo diário sem mudanças; com commit novo no período, mede-se também a diferença.
- **Crescimento do Chroma:** bytes por chunk a partir do tamanho da collection (pasta HNSW e linhas no `chroma.sqlite3`) e do número de chunks.

A máquina da medida é a do humano (8 núcleos, 7,5 GB de RAM), da mesma classe da que caiu na SPEC-032. As travas vêm antes das medidas para que a medida não derrube a máquina.

Documentos da Parte A: `docs/arquitetura/capacidade.md` e `docs/processo/operacao-servidor.md` (novos; o `README.md` e o `AGENTS.md`, em Comandos, apontam para o guia); `pendencias.md` (dado de RAM e, se couber, uma pendência de clone parcial ou de apagar o clone, com o número); `aprendizados.md` (checkout que ninguém lê, blobs na memória, threads do PyTorch sob limite de CPU).

### Parte B: explicabilidade e documentação (KM B5, A2 e B4; objetivos 2 e 4)

Só documentos; nenhum módulo, porta, tabela ou contrato do import-linter muda.

| Parte | Fonte no código | Serve a |
| --- | --- | --- |
| Papéis, entrada, saída, modelo e chamadas | `aplicacao/multiagente/` (`orquestrador.py`, `especialistas.py`, `ferramentas.py`, `compositor.py`, `verificador.py`, `fluxo.py`, `prompts.py`), `aplicacao/chamadas.py`, `dominio/agentes.py` (`ESFORCO_POR_PAPEL`), `aplicacao/modelos.py` | Objetivo 4; RF06, RF12, RF14; KM B5 |
| Divisão por classe da taxonomia | `ferramentas.py` (tipos por especialista), `dominio/taxonomia.py` | Constructo (classes A1 a A5); KM B2, B3 |
| Escolhas finas | ADR-0018, 0025, 0026, 0027, 0028; SPEC-025, 038, 039, 042, 043, 044; consultas dos passos manuais | Objetivo 2 (rastreio) |
| Caminho de uma pergunta (mermaid) | `aplicacao/conversas.py` (`Perguntar`), `aplicacao/responder.py`, registro em `consultas` e `consultas_etapas` | RF16, RNF09; KM B4 |
| Rastreio CBB → requisito → funcionalidade → métrica | `docs/requisitos/`, SPEC-004, 010, 011, 012, 031, a tradução KAM → KM da skill (para as specs finalizadas) | Objetivo 2 |
| Delimitações e trabalhos futuros | `pendencias.md` ("declarar no texto"), `abandonadas/`, sugestões das specs | Cap. 4 e conclusão |
| Revisão da documentação | Comandos do `pyproject.toml` e da CLI, `.env.example`, `composicao.py`, árvore de `src/` | RNF07 (subir e operar sem ler o código) |

O documento novo é `docs/arquitetura/rag-agentico.md`. As referências candidatas saem da skill (`references/contexto-academico.md`, `references/escrita.md`) e do que já está citado nos ADRs; o que não tiver fonte conhecida fica "procurar referência". A tabela de rastreio traz duas colunas de CBB, KAM (como o repositório fala) e KM (como o texto vai falar), enquanto o ADR-0030 não for aceito.

### Riscos

- A máquina de 7,5 GB pode não aguentar um repositório grande mesmo com as travas: a falha é resultado e entra no relatório com a saída real.
- O limite de memória do Compose mata o worker por OOM no meio do job; o `recuperar_interrompidos` marca o job como erro no reinício. Se o contêiner reiniciar em laço, o guia diz como pausar o repositório.
- `torch.set_num_threads` é global ao processo; no app, vale para todas as sessões, o que é o desejado.
- A medida começa antes da SPEC-048. A 048 mexe em citação, linha do tempo e trechos da abstenção, não no custo da ingestão; a diferença, se houver, fica declarada.
- O `rag-agentico.md` envelhece se a SPEC-034 mudar caminhos de arquivo; o `/plano` da 034 atualiza os apontamentos.
- Citar referência inexistente: mitigado pela marca "a conferir" e pela regra de não inventar.

## Tarefas

Cada tarefa é um commit. As tarefas 1 a 4 têm teste. A Parte B vem depois do código da Parte A, para a revisão da documentação já ver as variáveis novas.

Parte A:

- [x] 1. Clone com `--no-checkout` e teste de captura igual com e sem checkout (`fix:`)
- [x] 2. Teto de tamanho na leitura dos blobs, passado pela composição, com teste de contagens iguais (`fix:`)
- [x] 3. `RAG_EMBEDDER_THREADS` no embedder local, na composição e no `.env.example` (`feat:`)
- [x] 4. Limites de CPU e memória no `compose.yaml`, com padrões provisórios (`feat:`)
- [x] 5. Passo manual do OOM no Compose: job em erro com motivo, app de pé (`docs/testes-manuais/049-capacidade.md`)
- [x] 6. Estimativa nos 46, disco dos clones e escolha dos grandes (o ajuste dos padrões dos limites passou para a 7)
- [x] 7. Ingestões medidas (Painel refeito, um ou dois grandes, antes e depois das travas), latência e sincronização; padrões dos limites ajustados pelas medidas
- [x] 8. `docs/arquitetura/capacidade.md`
- [x] 9. `docs/processo/operacao-servidor.md`, com links no `README.md` e no `AGENTS.md`
- [x] 10. Pendências e aprendizados da Parte A (o dado de RAM do worker na ingestão real entra quando a 7 terminar)
- [x] 16. Limite de execuções simultâneas e de tamanho da fila, RAM do worker no progresso e teto de memória que para o job com erro legível (`feat:`; pedido do humano, feita antes da 1)
- [x] 17. Caso de uso `EstadoDaIngestao` (fila, jobs em execução, sem sinal, falhas recentes) para o painel (`feat:`)
- [x] 18. Admin › Repositórios reorganizada: painel de ingestão ao vivo no topo, ações, tabela, detalhe e histórico (`feat:`)
- [x] 19. Pedido de inventário e de ingestão tratam `FilaCheia` na interface e na agenda (`fix:`)

Parte B (commits `docs:`):

- [x] 11. Papéis, divisão por classe e escolhas finas em `docs/arquitetura/rag-agentico.md`
- [x] 12. Diagrama do caminho de uma pergunta e referências candidatas, marcadas "a conferir"
- [x] 13. Rastreio CBB → requisito → funcionalidade → métrica, delimitações e trabalhos futuros
- [x] 14. Revisão da documentação geral contra o código, com a lista de divergências em "Desvios e notas"
- [x] 15. Links em `visao-geral.md`, `docs/README.md` e `README.md`
- [x] 20. Transição KAM → KM: atualização do ADR-0030, convenção e levantamento na skill (`km-itcmf.md`, seção 5), glossário, pendências, `AGENTS.md`, commands e template (pedido do humano no `/implementar` da Parte B)
- [x] 21. Códigos do KM nos documentos vivos: requisitos, roadmap, specs do backlog e ativas
- [x] 22. Códigos do KM nas docstrings e comentários de `src/` e `tests/`

Da revisão acadêmica de 2026-11-01:

- [x] 23. `rag-agentico.md` alinhado ao guia de conceitos: "instrumenta", "apoia" ou "dá insumo" no lugar de "implementa" (seções 3 e 7) e coluna "Na KAM" do rastreio refeita pela correspondência do guia, seção 2.2 (KAM B2 → KM A4; KAM C3 e C4 sem equivalente direto); o mesmo verbo no critério da spec (`docs:`)
- [x] 24. Seção 8 do `rag-agentico.md`: um link com âncora para cada pendência citada (`docs:`)

## Verificação

**2026-11-01, commit `2310451`** (segunda rodada, depois das tarefas 23 e 24 da revisão acadêmica; a primeira foi no `e6a078c`). Todos os critérios passaram. Os critérios de medida e o do OOM foram conferidos em 2026-10-31; desde então só mudaram documentos e docstrings, e o humano aceitou esses resultados.

| Critério | Como | Resultado |
| --- | --- | --- |
| Clone com `--no-checkout`; clone antigo igual | `tests/adaptadores/test_git.py` (`test_clone_novo_nao_faz_checkout_da_copia_de_trabalho`, `test_clone_antigo_com_checkout_continua_funcionando_com_a_mesma_captura`, `test_captura_le_todos_os_ramos_sem_checkout`), repositório git real | Passou |
| Teto de blob, árvore e contagens iguais | `test_git.py` (`test_blob_acima_do_teto_nao_e_lido_e_continua_na_arvore`, `test_teto_nao_muda_o_resto_da_captura`, `test_arquivo_no_teto_exato_ainda_e_lido`) | Passou |
| `RAG_EMBEDDER_THREADS` | `tests/adaptadores/test_local.py` (threads com e sem a variável), `tests/test_composicao.py` (lida do `.env` e do ambiente; inválidas recusadas) | Passou |
| Limites no `compose.yaml` | `docker compose config`: app `cpus: 2`, `mem_limit` 2,5 GB, threads 2; worker `cpus: 4`, `mem_limit` 3,5 GB, threads 4 | Passou |
| OOM: job em erro com motivo, app de pé | Passo manual de 2026-10-31 em [`testes-manuais/049-capacidade.md`](../../testes-manuais/049-capacidade.md), aceito nesta rodada | Passou |
| Execuções simultâneas | `tests/adaptadores/test_fila_limites.py` (SQLite e fake); a vaga é reservada no mesmo `UPDATE` do job (`adaptadores/sqlite/__init__.py`, subconsulta `COUNT(*)` no `WHERE`) | Passou |
| Fila cheia como pedido pulado | `test_fila_limites.py` (`test_fila_cheia_recusa_o_pedido`), `tests/test_worker.py` (`test_fila_cheia_pula_os_pedidos_em_excesso_sem_falhar`, `test_agenda_com_fila_cheia_registra_os_pulados`), `tests/app/test_repositorios.py` (`test_inventario_com_fila_cheia_avisa_em_vez_de_quebrar`) | Passou |
| RAM no progresso e teto com erro legível | `test_worker.py` (`test_progresso_do_job_carrega_a_memoria_do_worker`, `test_job_para_com_erro_legivel_acima_do_teto_de_memoria`, `test_sem_teto_a_memoria_so_e_registrada`) | Passou |
| Painel ao vivo em Admin › Repositórios | `tests/aplicacao/test_painel_ingestao.py` e `tests/app/test_repositorios.py` (fila e limites, RAM e tempo, sem sinal, falha por memória inteira, falhas recentes) | Passou |
| Estimativa nos 46, escolha dos grandes, ingestões, latência, sincronização, `capacidade.md`, dado de RAM | Medidas de 2026-10-31 em [`capacidade.md`](../../arquitetura/capacidade.md), aceitas nesta rodada | Passou |
| `operacao-servidor.md` | Leitura: imagem e serviços, volumes, variáveis, travas em camadas, healthcheck, logs, atualização, backup e restauração, primeira ingestão em ordem, janela da agenda, recursos mínimos (4 vCPU, 8 GB) e recomendados (8 vCPU, 16 GB) | Passou |
| Papéis no `rag-agentico.md`, lado a lado com o código | As 26 referências de arquivo e função da seção 2 e da 4 conferidas por busca no `src/`: todas existem | Passou |
| Divisão por classe e CBBs | Seção 3: tabela classe → tipos → especialista → CBB, e ligação a KM B5, A2 e B4 (mais B3) | Passou |
| Escolhas finas com motivo e origem | Seção 4: as 12 escolhas do critério, mais três, cada uma com ADR, spec ou consulta | Passou |
| Diagrama mermaid | Seção 5, do `Perguntar` a `consultas` e `consultas_etapas` | Passou |
| Referências "a conferir" | Seção 6: 11 marcas "a conferir", 2 "procurar referência"; só Lewis et al. (2020) e Li et al. (2025) dadas como no `.bib` | Passou |
| Rastreio CBB → métrica | Seção 7: seis CBBs implementados, cada um com a spec que mede | Passou |
| Delimitações e trabalhos futuros | Seções 8 e 9: cada pendência tem link para a seção de `pendencias.md` que a traz (13 linhas com link), e os trabalhos futuros apontam as specs abandonadas (tarefa 24) | Passou |
| Rastreio alinhado ao guia de conceitos | `rag-agentico.md`: sem "CBB implementado" (busca sem achados), coluna "Origem na KAM" nas duas tabelas e relação de cada CBB do KM na seção 3 (tarefa 23) | Passou |
| Documentação geral e links | Conferidos em 2026-10-31 (tarefas 14 e 15) | Passou |
| Suíte e fronteiras | `uv run pytest`, `uv run lint-imports` | Passou |

Saída real:

```
1484 passed, 4 deselected, 5 warnings in 73.18s (0:01:13)

Contracts: 9 kept, 0 broken.
```

## Revisão acadêmica

**2026-11-01, commit `9b3eb47`; segunda rodada em `3d094f7`, depois das tarefas 23 e 24.**

**CBBs e objetivo.** A Parte A instrumenta o KM A4, porque o artefato é uma ferramenta de KM, e cobre o RNF02, o RNF07 e o RNF09 com travas, medidas e o guia de operação. A Parte B documenta como o modo agêntico instrumenta o KM B5 e o B3, apoia o KM A2 e alimenta o KM B4 (provisório). Avança o objetivo 2 (rastreio) e a etapa de demonstração da DSR. Não muda o `responder`, o fluxo agêntico, a classe A3, o registro de consultas nem a avaliação (RF19 intacto).

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| `rag-agentico.md` diz "CBB implementado" e a coluna "Na KAM" do rastreio usa correspondências que o guia de conceitos marca como erradas (KAM B2 → KM B5, C3 → A4, C4 → B4) | Ajustar nesta entrega | Tarefa 23 |
| Delimitações da seção 8 com um link só para `pendencias.md` (ressalva da verificação) | Ajustar nesta entrega | Tarefa 24 |
| Linha do KM B4 do rastreio ainda lista log, painel e votos (RF16, RF17), que o guia põe como insumo do KM B6 e do B1 | Registrar como pendência | "Definição de KM B4" em `pendencias.md` (nota acrescentada; a linha não muda até a decisão) |
| Rastreio, métrica, teto de 9 chamadas, taxonomia, avaliação honesta, segredos, escopo e prazo | Sem ressalva | — |

**Para o texto.**
- **Cap. 4 (artefato):** os papéis, a divisão por classe como instanciação do constructo, as escolhas finas com origem e o diagrama do caminho de uma pergunta, todos do `rag-agentico.md`; as referências candidatas "a conferir", que justificam o desenho pela literatura, sem comparar os modos.
- **Cap. 4 (implantação, RNF07):** perfil mínimo de 4 vCPU e 8 GB e recomendado de 8 vCPU e 16 GB; ingestão inicial dos 46 repositórios estimada em cerca de 6 h com 4 threads (22.256 textos); sincronização sem mudanças de 5 a 7 s por repositório; mediana de 57,8 s por pergunta no modo agêntico.
- **Cap. 5 (delimitações):** a seção 8 do `rag-agentico.md` e as limitações da ingestão pela CLI.
- **Pergunta da banca:** "por que um RAG agêntico se não há comparação com o simples?" A resposta é a seção 6, com a literatura, e a latência medida como custo assumido.

## Desvios e notas

- Criada no roadmap de 2026-10-30 (segundo). Cabe enquanto o humano monta o golden (SPEC-004).
- **`/plano` de 2026-10-31, pedido do humano:** a SPEC-047 foi absorvida aqui como Parte B ("junta num documento só"), e o arquivo dela foi para `abandonadas/` com a nota. A entrega vem antes da SPEC-048 e ganhou sentido mais largo: além de medir, pôr travas de recursos, explicar o armazenamento, documentar o Docker, planejar os recursos mínimos do servidor e rever a documentação. Por isso o Tipo passou de `test` para `feat`, e a Natureza no roadmap, de M para F2 (não muda as respostas avaliadas). A medida do Painel feita à mão pelo humano (job 13) entra como primeira medida.
- **`/implementar` de 2026-10-31, pedido do humano:** foco em limitar ingestões simultâneas e o crescimento da fila, ver na interface, em tempo de execução, travas por memória e erros, e reorganizar o painel de ingestão. Entraram os critérios "limites da fila e visibilidade" e as tarefas 16 a 19, executadas antes das 1 a 4. O limite de execuções fica no `UPDATE` da fila (atômico, vale para mais de um worker) e o de tamanho no `INSERT`, sem tabela nem migração nova. O teto de memória é um teto "suave" do próprio worker (confere a cada etapa e lote embeddado); o `mem_limit` do Compose (tarefa 4) continua sendo a trava dura. Sem ADR: não muda stack, índice nem portas além de `Fila.contar` e do parâmetro de construtor da fila.
- **Revisão do humano (2026-10-31):** a primeira reorganização ficou ruim. Saiu a seleção múltipla "Repositórios para ingerir" (redundante com o seletor "Repositório"); o seletor subiu para acima da tabela; os disponíveis para ingerir ganharam destaque de cor na tabela, com o texto "disponível para ingerir" na Situação; entrou a métrica "No índice". A ingestão passa a ser pelo cartão, um repositório por vez, coerente com o limite de 1 execução. Revisada com as skills `ui-ux-pro-max` e `frontend-design`: o aviso de fila cheia saiu de dentro da linha de botões. Segunda revisão: o seletor e o cartão voltam a ficar juntos, logo abaixo dos KPIs e acima da tabela; a tabela pinta as linhas em verde (no índice), amarelo (disponível) e cinza (fora do índice); as falhas recentes foram para o fim da página.
- **Limitações que ficam, a declarar no guia:** (1) `rag-worker ingerir` direto na CLI não passa pela fila e, por isso, não conta no limite de simultâneas nem tem o teto de memória; (2) o `recuperar_interrompidos` do início do worker marca como erro todo job em execução, o que mata o job de um segundo worker em pé; com `RAG_INGESTOES_SIMULTANEAS` maior que 1 e vários workers isso precisa de batimento por worker, sugestão para depois da avaliação; (3) os jobs de documento e de inventário contam no limite da fila, mas a página de Documentos não trata `FilaCheia`.
- **`/implementar` de 2026-10-31 (segundo), pedido do humano:** exploração da Parte A sem implementar e sem carga na máquina: leitura do código, `du`, `git cat-file --batch-check` e `SELECT` nos dados que já existem. O resultado é o rascunho exploratório de [`capacidade.md`](../../arquitetura/capacidade.md), com o armazenamento, a memória por etapa, quatro perfis de infraestrutura e 15 riscos. A tarefa 8 segue desmarcada, porque depende das medidas da tarefa 7. Achados:
  - A RAM é o gargalo; o disco e a fila não são.
  - O problema dos blobs se concentra no `fabricaWeather`: três arquivos `ALL.csv`/`ALL.txt` de 60 MB **em texto**. Eles passam no `decode`, viram `str` e ficam presos na `Captura` durante o embedding. Nos outros repositórios, os blobs somam menos de 30 MB.
  - Três riscos que a spec não previa:
    - **R4:** o teto suave lê a RSS, que não cai entre jobs, e pode parar jobs em falso.
    - **R7:** o Chroma `PersistentClient` fica aberto pelo app e pelo worker no mesmo diretório. A confirmar com um passo leve; se confirmar, vira ADR Proposto.
    - **R8:** os logs do Docker não têm rotação.
  - Ordem sugerida, a confirmar com o humano: tarefas 4 e 3, depois 2, e a 1 por último, porque só poupa disco.
  - Sugestões fora das tarefas, para o humano decidir:
    - rotação de logs no `compose.yaml`;
    - motivo de OOM no erro do job interrompido (R6);
    - worker que sai depois de um job acima do teto (R4).
- **`/implementar` de 2026-10-31 (terceiro), pedido do humano ("pode seguir"):** a tarefa 3 foi feita antes da 4, porque a composição só lê do processo as chaves de `CHAVES` e o `RAG_EMBEDDER_THREADS` do Compose não valeria sem ela. A tarefa 4 trouxe, além dos limites: `memswap_limit` igual ao `mem_limit` (sem isso o contêiner paginaria no swap do host em vez de parar), `RAG_EMBEDDER_THREADS` também no app, `RAG_WORKER_MEMORIA_MAX_MB` com padrão de 3000 no worker (uns 15% abaixo dos 3.500 MB) e rotação dos logs (R8 de `capacidade.md`). O ambiente comum virou o anchor `x-ambiente`, porque o `environment` do serviço substitui o do `x-rag`. Padrões provisórios, para 8 GB: app 2 CPUs e 2.500 MB; worker 4 CPUs e 3.500 MB. A tarefa 6 os ajusta pelas medidas. R4, R6 e R7 seguem como sugestão. A SPEC-051 (copiar resposta), trabalho paralelo do humano, foi movida para `ativas/` e vai na mesma branch; ficou fora dos meus commits.
- **`/implementar` de 2026-10-31 (quarto):** a tarefa 9 foi escrita antes das medidas, porque é só documentação e não carrega a máquina. Os recursos mínimo (4 vCPU e 8 GB) e recomendado (8 vCPU e 16 GB) e os padrões dos limites são estimativas de `capacidade.md`, marcados como tais no guia; a tarefa 6 os confirma ou corrige. A tarefa 5 (OOM no Compose) e as medidas (6 e 7) seguem pendentes porque carregam imagem e modelo e você pediu para evitar carga no notebook. O guia traz o comando que apaga a cópia de trabalho dos clones antigos; ele deixa os `<repo>.discussoes.json` e `.autores.json`, que ficam ao lado da pasta do clone. Verificado só por leitura do código, não executado.
- Critérios ajustados no `/plano`: a latência só no modo agêntico (o simples é só a queda desde 2026-10-30); a sincronização mede o caso sem mudanças, que é o custo diário, porque o token é somente leitura e não há como criar um commit para a medida.
- **`/implementar` de 2026-10-31 (Parte B), pedido do humano:** "KM é a evolução do KAM e trocamos a abordagem para trabalhar com isso. Por tanto, além de registrar, precisamos ajustar o sistema para refletir isso, a documentação registrar que houve a transição, e o que vier a partir de agora trabalhar com o KM." Entraram as tarefas 20 a 22, feitas antes das 11 a 15, para que o `rag-agentico.md` e o rastreio já nasçam no KM. O ADR-0030 continua Proposto, com uma seção "Atualização" que registra a decisão; marcá-lo como Aceito é do humano. Levantamento pedido em seguida ("inclusive nos dados, gráficos, respostas"): a interface, os gráficos do painel, os prompts, as respostas, as 17 tabelas do SQLite e os metadados do Chroma não têm código de CBB; os 89 acertos de "kam" e "cbb" no Chroma são texto dos repositórios da Fábrica. A troca no código fica em 16 docstrings e comentários; os 3 comentários de migrações já aplicadas ficam como registro. Sem migração de dados nem reindexação. Regras de escrita e o que é histórico: skill, `km-itcmf.md`, seção 5.
- **Mesma sessão, pedido do humano:** o humano trouxe `temp/kam-e-km.md` (fora do Git) para entrar na skill. Foi movido para `.claude/skills/tcc-rag-fabrica/references/kam-e-km.md` e ajustado à decisão do dia: as seções 4 (regras), 5 (reflexo no projeto) e 8 (pendências) diziam "manter a KAM até o aceite" e agora descrevem a migração feita, com o levantamento do sistema em execução. Ele passou a ser a fonte da tabela lado a lado e da armadilha dos códigos; a seção 5.3 de `km-itcmf.md` aponta para ele, para não haver duas tabelas, e o `SKILL.md`, o `AGENTS.md`, o glossário e os documentos que citavam a tradução apontam para ele. A revisão da documentação geral (tarefa 14) parou nesse ponto, a pedido do humano.
- **`/implementar` de 2026-10-31 (quinto), tarefas 14 e 15:** a revisão da documentação geral contra o código (comandos do `worker.py`, `CHAVES` da composição, `.env.example`, módulos de cada pacote, portas, migrações) achou estas divergências, todas corrigidas só no texto. As tarefas 14 e 15 saíram num commit só, porque os links novos e as correções caíram nos mesmos arquivos.
  - `README.md`: a tabela da stack ainda dizia `gemini-embedding-2` (ADR-0020) e "Gemini Flash (versão a definir)"; hoje é o EmbeddingGemma 2 local (ADR-0023) e a geração tem Gemini, Groq e Ollama. Faltava `rag-worker reindexar` nos comandos; o `pytest -m integracao` também carrega os pesos dos embedders locais; a CLI de avaliação aparecia como existente (é da SPEC-010).
  - `adaptadores/README.md`: o `git.py` dizia "clone completo" (agora sem checkout e com teto de blob) e faltava `memoria.py`.
  - `dominio/README.md`: faltavam `diferenca.py`, `ramos.py` e `sincronizacao.py`; `aplicacao/README.md`: faltavam `ramos.py`, `sincronizacao.py` e o `PainelDaIngestao`; `portas/README.md`: faltava `Agenda`; `app/README.md`: faltavam `copiar.py` (SPEC-051) e a página `sincronizacao.py`; `sqlite/README.md`: dizia migrações até a 022, a última é a 023.
  - `visao-geral.md`: sem as travas do Compose e da fila e sem a camada bruta sem checkout; ganhou também os links para `rag-agentico.md`, `capacidade.md` e `operacao-servidor.md`. `docs/README.md` ganhou os mesmos três na ordem de leitura.
  - `AGENTS.md` (Comandos e Stack) já estava coerente com o código; nada mudou.
  - Nota de nome: a tarefa 17 e os critérios falam em `EstadoDaIngestao`; o caso de uso no código é `PainelDaIngestao` (`aplicacao/jobs.py`). Não renomeei.
- **`/implementar` de 2026-10-31 (sexto), tarefa 5:** o humano liberou a máquina ("Pode seguir") e escolheu o projeto Compose isolado (`-p rag-oom`), para não escrever no índice real. Resultado em [`testes-manuais/049-capacidade.md`](../../testes-manuais/049-capacidade.md): com o worker em 600 MB, o kernel o matou ao carregar o modelo (exit 137, evento `oom`), o `restart` o subiu, o job virou `erro` e o app seguiu saudável. O critério passou, mas o motivo do erro é genérico ("o worker parou durante a execução"), o que confirma o R6 de `capacidade.md`; fica como sugestão. A imagem local `rag-fabrica:latest` foi reconstruída com o código da branch. O download dos pesos num volume novo levou cerca de 25 minutos, dado útil para o guia de operação. O teto suave (`RAG_WORKER_MEMORIA_MAX_MB`) não foi exercitado.
- **`/implementar` de 2026-10-31 (sétimo), tarefa 6:** o `--estimar` nos 46 está em [`capacidade.md`](../../arquitetura/capacidade.md) e no CSV ao lado. Três repositórios falharam por estarem vazios, não quatro como o `/plano` previu. Escolhidos para a tarefa 7: `fabricaWeather` (blobs de 60 MB, antes e depois do teto) e `fabriCatraca_backEnd` (o maior em textos, 1.612). O `--estimar` com `atualizar` fez `git fetch` e baixou issues e PRs dos 46 para a camada bruta real (`dados/bruto` foi de 369 para 372 MB, e todos passaram a ter `discussoes.json`; antes só 4 tinham). Isso não toca no índice nem no catálogo. O ajuste dos padrões dos limites, que era da tarefa 6, depende da RAM medida na 7 e foi para ela.
- **`/implementar` de 2026-10-31 (oitavo), tarefa 7, parte feita:** a máquina seguia com o Airflow e o Postgres no ar (cerca de 2 GB disponíveis) e o embedder precisa de uns 2 GB, então a ingestão completa no Compose ficou para quando a máquina estiver livre. Fiz o que não carrega o modelo: o pico de RAM do `--estimar --reprocessar` antes e depois do teto de blob (`fabricaWeather`: 563 MB para 137 MB; `fabriCatraca_backEnd`, controle: 153 e 152 MB), em `capacidade.md`. A tarefa 7 continua desmarcada: faltam tempo por etapa, textos por segundo, pico de RAM do worker e disco do Chroma na ingestão real, a latência das 5 perguntas e a sincronização, que dependem do embedder e do Compose.
- **`/implementar` de 2026-10-31 (nono), tarefa 10:** feita antes da 7 e da 8, porque o que ela pede já existe: quatro armadilhas em `aprendizados.md` (cópia de trabalho que ninguém lê, blobs na RAM, threads do PyTorch sob limite de CPU, `--estimar` que baixa pela rede), o dado de RAM na pendência "RAM do embedder local" e uma pendência nova para R4, R6 e R7. O dado de RAM é parcial (OOM a 600 MB e o ganho do teto de blob); a medida do worker na ingestão real completa a pendência quando a 7 rodar. Não abri pendência de clone parcial ou de apagar o clone: o `.git` dos 46 soma 171 MB, e o disco não é gargalo. A frase sobre as threads do PyTorch não foi medida.
- **`/implementar` de 2026-10-31 (décimo), tarefa 7 concluída:** o humano mandou parar o Airflow e os outros contêineres e a RAM subiu; com 3,4 GB disponíveis rodei tudo num projeto Compose isolado (`rag-med`), com os pesos copiados do volume `modelos`. Resultados em [`capacidade.md`](../../arquitetura/capacidade.md), seção "Medidas da ingestão e da resposta". Desvios e achados:
  - O "Painel refeito com `--reprocessar`" do critério não foi feito: o `fabricaPainel_frontEnd` não está no volume isolado, e o 1.365 textos em 18 min 40 s do job 13 já é a medida dele; o `--estimar` o reproduziu (1.365 textos).
  - A "medida antes das travas" só tem as travas 1 e 2 juntas (imagem do `0d9db63`), não cada uma separada.
  - A medida com commit novo na sincronização não foi feita (token somente leitura).
  - Os padrões do Compose (worker 3.500 MiB, app 2.500 MiB) foram **confirmados**: nenhuma mudança de código. O teto suave de 3.000 MB deixa só 210 MiB sobre o maior pico (2.790 MiB); é o R4, e a sugestão de subir o teto fica para o humano decidir.
  - A projeção da ingestão inicial subiu para cerca de 6 h 13 min (1,0 texto por segundo com 4 threads), contra 3 h 26 min a 5 h 9 min estimadas com 8 núcleos.
  - Eu errei uma frase no commit anterior ("a economia de 426 MB vale também na ingestão real"); a medida completa deu 147 MB. Corrigi o texto.
  - **Defeito achado, fora do escopo:** na pergunta 4 o verificador devolveu JSON com escape inválido e a resposta saiu `nao-verificada`. Sugestão: leitura mais tolerante do veredito (`aplicacao/multiagente/verificador.py`), ou um `/hotfix`. Não mexi em código.
  - A latência é de 5 perguntas, todas sobre um único repositório; o compositor responde por quase toda ela.
- **`/implementar` de 2026-10-31 (décimo primeiro), tarefa 8:** o `capacidade.md` virou o relatório final: status "medido", a máquina declarada, as estimativas trocadas por medidas (15 para 23,6 KB por chunk; ingestão 2 vezes mais lenta para 1,2 a 1,8 vez; R3 e R14), as falhas com a saída real, a projeção para os 46 e o estado de R1 a R3 e R8. O guia [`operacao-servidor.md`](../../processo/operacao-servidor.md) foi conferido na mesma sessão: o status, o piso de RAM, a primeira ingestão e a sincronização agora citam os números medidos.
- Rende para o texto: a viabilidade operacional do artefato (RNF07), a justificativa da collection por repositório (ADR-0003) e do limite de ramos pela poupança medida (pendência "Limite de 5 ramos e relatório da rodada"), o custo de manter a memória organizacional atualizada (KM B2) e, da Parte B, a base do Cap. 4 (papéis, escolhas finas, rastreio CBB → métrica, delimitações e trabalhos futuros).
- **`/implementar` de 2026-11-01 (tarefas 23 e 24):** o rastreio do `rag-agentico.md` passou a dizer o tipo de relação de cada CBB do KM (instrumenta, apoia) e a coluna "Na KAM" virou "Origem na KAM", refeita pelo guia (seção 2.2): KM B5 e B4 são novos, o KAM C3 e o C4 não têm equivalente direto e o KM A4 vem do KAM B2. Os links da seção 8 abrem a seção de `pendencias.md` que traz cada pendência, porque os itens de lá são listas sem título próprio, e não têm âncora. **Divergência que fica para a SPEC-052:** o guia (seção 2.3) põe o log de consultas, o painel de uso e os votos como insumo do KM B6 e do B1, e a linha do KM B4 do rastreio ainda os lista como funcionalidade (RF16, RF17); como o KM B4 é padrão provisório e "a conferir", não mexi na linha.
