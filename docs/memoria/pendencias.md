# Pendências

Decisões abertas. Ao fechar uma, marque `[x]`, anote a data e o ADR ou documento onde ficou registrada.

## Bloqueiam a primeira indexação

- [ ] **Nome das classes da taxonomia:** A1–A5 colide com os CBBs A1–A3. Decidir antes da primeira indexação.
- [ ] **Repositórios privados:** ingerir só o que todos os membros já veem, em vez de construir permissão por projeto.
- [ ] **Escolhas assumidas:** confirmar Python 3.13 com uv, SQLite WAL, camada bruta em disco, `gemini-embedding-001`, token do GitHub somente leitura e Docker Compose (ADRs 0007 a 0012).

## Bloqueiam a avaliação

- [ ] **Gerador:** escolher a versão do Gemini Flash e congelá-la. A POC usa o 2.5 Flash, e a API já anuncia o 3.8 Flash.
- [ ] **Juiz do RAGAS:** escolher o modelo, diferente do gerador.
- [ ] **Golden:** trocar "50 perguntas em 3 repositórios" por "50 perguntas em 3 projetos".
- [ ] **RF08:** confirmar a leitura "tipos de pergunta da taxonomia".

## Escopo

- [ ] **RF05:** confirmar que os livros saem do escopo.
- [ ] **RF04:** upload só de documentação deliberada (A2) ou também de atas e planos (A4)? A recomendação é só A2.
- [ ] **Com o Fábio:** a avaliação com bolsistas entra e é dispensada de CEP? Isso define o RF11 e o RNF10.

## Lacunas de documentação

- [ ] **ADR-0013:** aceitar o desenvolvimento só com Claude Code e marcar o ADR-0006 como substituído.
- [ ] **ADR-0014:** aceitar o fluxo de entrega por commands, com GitFlow e status da spec por pasta. Ao aceitar, ajustar a regra 9 da skill `tcc-rag-fabrica`, que ainda pede commits em português.
- [ ] **Skill `tcc-rag-fabrica`:** a tabela de stack da skill ainda cita "Claude Code e Codex", superado pelo ADR-0013.
- [ ] Recuperar os links dos dois Docs de análise e do guia de stack citados na especificação.
- [ ] Trazer a definição dos códigos de CBB (B2, B3, B4, C1, C2, C4) para `glossario.md`.
