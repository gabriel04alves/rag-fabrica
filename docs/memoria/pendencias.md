# Pendências

Decisões abertas. Ao fechar uma, marque `[x]`, anote a data e o ADR ou documento onde ficou registrada.

## Bloqueiam a primeira indexação

- [x] **Nome das classes da taxonomia:** A1–A5 colide com os CBBs A1–A3. Fechada em 2026-10-18: nomes descritivos no `Enum`, A1–A5 só no texto ([ADR-0015](../adr/0015-nomes-das-classes-da-taxonomia.md)).
- [x] **Repositórios privados:** ingerir só o que todos os membros já veem, em vez de construir permissão por projeto. Fechada em 2026-10-18 contra a recomendação: privados podem ser ingeridos, com permissão por projeto aberto ou restrito atribuída pelo admin ([ADR-0016](../adr/0016-permissao-por-projeto.md)). A spec é a [SPEC-022](../specs/backlog/022-permissao-projeto.md), criada no roadmap de 2026-10-18.
- [x] **Escolhas assumidas:** confirmar Python 3.13 com uv, SQLite WAL, camada bruta em disco, `gemini-embedding-001`, token do GitHub somente leitura e Docker Compose (ADRs 0007 a 0012). Fechada em 2026-10-18: os seis ADRs aceitos.

## Cronograma

- [x] **Marco Fatia vertical:** não fechou em 2026-10-18. A "pergunta de por quê" depende da classe A3, que só chega na SPEC-003. Replanejar o marco com `/roadmap`, com nova data e as SPEC-002 e SPEC-003 dentro dele (revisão da SPEC-001). Fechada em 2026-10-18 pelo roadmap revisado: a SPEC-003 vem antes da SPEC-002, e o marco passa para 2026-10-21.

## Bloqueiam a avaliação

- [ ] **Meta de latência (RNF09):** a fatia mediu 5,0 s e 8,2 s por consulta com `gemini-3.8-flash` e uma só chamada ao LLM. Fixar a meta depois da SPEC-007, que acrescenta a reescrita da pergunta (revisão da SPEC-001).

- [ ] **Gerador:** escolher a versão do Gemini Flash e congelá-la. A POC usa o 2.5 Flash, e a API já anuncia o 3.8 Flash.
- [ ] **Juiz do RAGAS:** escolher o modelo, diferente do gerador.
- [ ] **Golden:** trocar "50 perguntas em 3 repositórios" por "50 perguntas em 3 projetos". **Revisão da SPEC-024 (2026-10-18), decidido pelo humano:** o ativo de referência de arquivo é identificado pelo caminho, e qualquer versão dele (de qualquer ramo) conta como acerto no Recall@k e no MRR.
- [ ] **Escopo do golden e da rodada (revisão da SPEC-028):** o projeto agora pode ser renomeado, ter a composição trocada ou ser removido. O golden (SPEC-004) e a rodada de avaliação (SPEC-010) devem guardar os repositórios do escopo de cada pergunta, além do projeto, para que uma edição não mude o escopo sem rastro (RNF03, RF19).
- [ ] **RF08:** confirmar a leitura "tipos de pergunta da taxonomia".

- [ ] **Data de coleta das discussões (RNF03, RF19):** o JSON bruto de issues e PRs não guarda quando foi coletado, e o resultado da ingestão só registra o SHA do código. Issues e PRs mudam com o tempo e não têm SHA. Registrar a data de coleta (no JSON bruto, no resultado e no relatório da rodada) até a SPEC-010, que congela o índice (revisão da SPEC-003).
- [ ] **Cota diária de embeddings:** a cota gratuita do `gemini-embedding-001` é de 100 textos por minuto; o `fabricaTransparencia` (195 chunks) levou 4 min 17 s. A cota diária não foi medida, e a SPEC-024 (todos os ramos) multiplica os chunks. Medir a cota e decidir entre o plano gratuito e o pago antes da SPEC-024 (revisão da SPEC-003). **Dado novo (SPEC-024, 2026-10-18):** com todos os ramos, o `FabricaAD_backend` pede 472 textos e o `fabricaHackathon_frontEnd`, 625 (`rag-worker ingerir --estimar`). **Medida na verificação da SPEC-024:** a cota diária gratuita é de 1.000 textos por dia, por projeto e modelo. No plano gratuito, cabem um ou dois repositórios por dia; os 46 não cabem. Falta decidir entre o plano pago e ingerir em lotes diários. **Roadmap de 2026-10-18:** a SPEC-027 torna o provedor trocável (ADR-0019). Falta escolher o embedder que gera o índice avaliado e congelá-lo antes da SPEC-010.

- [ ] **Congelar o índice na avaliação (revisão da SPEC-005):** a pausa da SPEC-005 é manual, por repositório; não bloqueia a remoção e não vale para o `rag-worker ingerir` direto. Na SPEC-010, o modo avaliação (RF19) precisa pausar todo o escopo da rodada, recusar remoção e reingestão durante ela e conferir no relatório que os SHAs do índice são os registrados.
- [ ] **Versões quase iguais no top-k (revisão da SPEC-024):** com todos os ramos, a busca "Onde está definido o model de usuário no Django?" no `FabricaAD_backend` trouxe 4 versões do mesmo `usuario/models.py` entre os 5 primeiros. Decidir na SPEC-007 se a recuperação mantém só a versão mais próxima de cada caminho, antes do golden e da SPEC-010, porque muda o Recall@k.
- [ ] **Ramo na citação (revisão da SPEC-024):** o rótulo da fonte não mostra o ramo, e o código de um ramo de feature antigo parece ser o atual. Decidir na SPEC-007 se o rótulo e o prompt mostram o ramo quando ele não é o padrão (RF12).
- [x] **Ordem de corte:** `docs/specs/README.md` ainda citava reduzir a SPEC-024 num atraso; ela foi entregue inteira. Fechada em 2026-10-18 no `/pr` da SPEC-024: o passo saiu da ordem de corte. A skill (`references/decisoes.md`) não citava a SPEC-024.

## Escopo

- [ ] **RF05:** confirmar que os livros saem do escopo.
- [ ] **RF04:** upload só de documentação deliberada (A2) ou também de atas e planos (A4)? A recomendação é só A2.
- [ ] **Com o Fábio:** a avaliação com bolsistas entra e é dispensada de CEP? Isso define o RF11 e o RNF10.
- [ ] **Com o Fábio, classe A3 fraca:** o levantamento real (SPEC-002, 2026-10-18) achou só 2 issues e 25 PRs com 3 ou mais comentários nos 46 repositórios. Pela tabela do levantamento, menos de 10 nos três projetos escolhidos pede aviso ao orientador, e o diferencial migra para mensagens de commit e proveniência (B4). Levar a tabela do inventário. Antes, fazer o teste decisivo: escolher os três projetos e ler as melhores threads. Bloqueia a distribuição do golden (SPEC-004). **Dado novo (revisão da SPEC-003, 2026-10-18):** a classe A3 real é dominada por mensagens de commit. No `fabricaTransparencia` são 155 ativos A3: 121 commits, 8 issues e 26 PRs. No `fabricaNews_backEnd`, 77 commits e 78 discussões. Perguntar se o resultado central ("RAG sem A3") também deve sair por tipo de fonte, com discussões de um lado e commits do outro. O metadado `tipo_fonte` já permite isso na SPEC-010 ou na SPEC-012.
- [x] **Ingerir todos os ramos:** o humano quer ingerir sempre todos os ramos e commits. Sem isso, os repositórios que trabalham em `dev` entram quase vazios no índice. Fechada em 2026-10-18: [ADR-0017](../adr/0017-ingerir-todos-os-ramos.md) aceito; commits de todos os ramos na SPEC-003 e arquivos de todos os ramos na [SPEC-024](../specs/backlog/024-todos-os-ramos.md), logo depois dela. Se o Núcleo apertar, a SPEC-024 se reduz ao ramo padrão mais o ramo mais recente, antes de cortar a autoria.
- [ ] **Repositórios privados no token:** o inventário só achou repositórios públicos, e o humano acredita que tem acesso a alguns privados. Conferir o *Repository access* do token (*All repositories*) e se a organização aprovou o token, e rodar o inventário de novo. Se não houver privados, a SPEC-022 entra na ordem de corte.

- [x] **Chunking configurável e guia de chunking:** o humano quer o chunking flexível no app, mas só para contas de admin: a página fica no menu de admin, e o núcleo confere o papel no caso de uso (RF11). Seria um perfil de indexação versionado, em que trocar o chunking cria outra collection e reindexa por job. Por depender da fila (SPEC-005) e do perfil (SPEC-006), o `/roadmap` encaixa a spec depois delas. Ao final, um guia indica a melhor abordagem para esta arquitetura, com foco em repositórios grandes. O guia se baseia na literatura e nas restrições do projeto (limite de 2.048 tokens, collection por repositório, RAM), sem experimento comparativo: comparar chunkings continua fora do escopo (revisão da SPEC-001). Fechada em 2026-10-18: virou a [SPEC-023](../specs/backlog/023-chunking-configuravel.md).

- [ ] **Acompanhar a indexação em tempo real (verificação da SPEC-005, 2026-10-18):** o humano quer uma tela ou interface para acompanhar a indexação e o status em tempo de execução. Hoje o job só grava o resultado no fim, e a página mostra pendente, executando e concluído. Pede que o worker grave o progresso (etapa, ramos, textos embeddados sobre o total) durante o job (RF02, RNF02). O `/roadmap` cria a spec e a encaixa na ordem; perto da SPEC-015 é o lugar natural. **Revisão da SPEC-005 (2026-10-18), decidido pelo humano:** entra no marco Núcleo (2026-10-25), não em Complementos.

## Lacunas de documentação

- [ ] **ADR-0013:** aceitar o desenvolvimento só com Claude Code e marcar o ADR-0006 como substituído.
- [ ] **ADR-0018:** aceitar a geração por cadeia de modelos configurável no admin, com a Groq como segundo provedor. Bloqueia a [SPEC-026](../specs/backlog/026-gestao-modelos.md). Motivo: o limite de geração da Gemini foi atingido no chat (roadmap de 2026-10-18).
- [ ] **ADR-0019:** aceitar o embedder trocável por perfil de indexação, com Mistral e Ollama (`bge-m3`) como alternativas ao `gemini-embedding-001`. Ao aceitar, marcar o ADR-0010 como substituído e ajustar o ADR-0003. Bloqueia a [SPEC-027](../specs/backlog/027-provedor-embeddings.md). Motivo: o limite de embeddings da Gemini foi atingido (roadmap de 2026-10-18).
- [x] **ADR-0020:** aceitar o `gemini-embedding-2` a 768 dimensões, com a tarefa em prefixo no texto. O humano pediu a troca em 2026-10-18, quando a cota diária do `gemini-embedding-001` acabou na verificação da SPEC-024; o código já usa o modelo novo. Ao aceitar, marcar o ADR-0010 como substituído e trocar o `gemini-embedding-001` pelo 2 como opção Gemini no ADR-0019. Fechada em 2026-10-18: aceito pelo humano na revisão da SPEC-024.
- [x] **ADR-0021:** aceitar a regra de não acoplar a aplicação a modelo ou provedor de embedding e geração (troca por interface: provedor é adaptador, modelo é configuração). Pedido do humano em 2026-10-18; já está no `AGENTS.md`. As lacunas (modelo de embedding em constante, composição só com a Gemini) ficam para as SPEC-026 e SPEC-027. Fechada em 2026-10-18: aceito pelo humano na revisão da SPEC-024.
- [ ] **ADR-0014:** aceitar o fluxo de entrega por commands, com GitFlow e status da spec por pasta. Ao aceitar, ajustar a regra 9 da skill `tcc-rag-fabrica`, que ainda pede commits em português.
- [ ] **Skill `tcc-rag-fabrica`:** a tabela de stack da skill ainda cita "Claude Code e Codex", superado pelo ADR-0013.
- [ ] Recuperar os links dos dois Docs de análise e do guia de stack citados na especificação.
- [ ] **Skill `tcc-rag-fabrica`:** `references/decisoes.md` e `references/requisitos.md` (RF11) ainda dizem que não há permissão por projeto, superado pelo ADR-0016.
- [ ] **Skill `tcc-rag-fabrica`, camada prata:** `references/arquitetura.md` e o vocabulário põem a prata ("ativos no catálogo") no SQLite; o repositório a mantém em memória no worker (`visao-geral.md`, SPEC-003). Alinhar a skill antes do Cap. 4.
- [ ] **Skill `tcc-rag-fabrica`, RF02:** `references/requisitos.md` diz "último SHA ingerido"; desde o ADR-0017, a página mostra a ponta de cada ramo na última ingestão (SPEC-005). Alinhar a skill antes do Cap. 4.
- [ ] Trazer a definição dos códigos de CBB (B2, B3, B4, C1, C2, C4) para `glossario.md`.
