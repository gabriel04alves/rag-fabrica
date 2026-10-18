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
- [ ] **Golden:** trocar "50 perguntas em 3 repositórios" por "50 perguntas em 3 projetos".
- [ ] **RF08:** confirmar a leitura "tipos de pergunta da taxonomia".

## Escopo

- [ ] **RF05:** confirmar que os livros saem do escopo.
- [ ] **RF04:** upload só de documentação deliberada (A2) ou também de atas e planos (A4)? A recomendação é só A2.
- [ ] **Com o Fábio:** a avaliação com bolsistas entra e é dispensada de CEP? Isso define o RF11 e o RNF10.

- [x] **Chunking configurável e guia de chunking:** o humano quer o chunking flexível no app, mas só para contas de admin: a página fica no menu de admin, e o núcleo confere o papel no caso de uso (RF11). Seria um perfil de indexação versionado, em que trocar o chunking cria outra collection e reindexa por job. Por depender da fila (SPEC-005) e do perfil (SPEC-006), o `/roadmap` encaixa a spec depois delas. Ao final, um guia indica a melhor abordagem para esta arquitetura, com foco em repositórios grandes. O guia se baseia na literatura e nas restrições do projeto (limite de 2.048 tokens, collection por repositório, RAM), sem experimento comparativo: comparar chunkings continua fora do escopo (revisão da SPEC-001). Fechada em 2026-10-18: virou a [SPEC-023](../specs/backlog/023-chunking-configuravel.md).

## Lacunas de documentação

- [ ] **ADR-0013:** aceitar o desenvolvimento só com Claude Code e marcar o ADR-0006 como substituído.
- [ ] **ADR-0014:** aceitar o fluxo de entrega por commands, com GitFlow e status da spec por pasta. Ao aceitar, ajustar a regra 9 da skill `tcc-rag-fabrica`, que ainda pede commits em português.
- [ ] **Skill `tcc-rag-fabrica`:** a tabela de stack da skill ainda cita "Claude Code e Codex", superado pelo ADR-0013.
- [ ] Recuperar os links dos dois Docs de análise e do guia de stack citados na especificação.
- [ ] **Skill `tcc-rag-fabrica`:** `references/decisoes.md` e `references/requisitos.md` (RF11) ainda dizem que não há permissão por projeto, superado pelo ADR-0016.
- [ ] Trazer a definição dos códigos de CBB (B2, B3, B4, C1, C2, C4) para `glossario.md`.
