# SPEC-016: Documentos técnicos por upload

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF04, RF12, RF15
- **CBBs:** C1, C2
- **ADRs relacionados:** ADR-0009, ADR-0010
- **Depende de:** SPEC-002, SPEC-007, `pendência: RF04`
- **Marco:** Complementos
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

O admin envia documentos técnicos (PDF com texto, DOCX e Markdown) na página do projeto. O texto vira ativo, guardado uma vez e vinculado a vários projetos, e passa a ser citado nas respostas do escopo.

## Fora do escopo

- OCR de PDF escaneado.
- Classe A4 (atas e planos), enquanto a pendência do RF04 não decidir o contrário.
- Livros e base técnica externa (RF05).

## Pronto quando

- [ ] O upload aceita PDF com camada de texto, DOCX e Markdown e recusa os demais com mensagem clara.
- [ ] O original vai para o disco, e o texto, mascarado pelo filtro de segredos, vai para a collection de documentos pelo worker (RF18, teste).
- [ ] O admin escolhe a classe no upload, entre as permitidas pela pendência do RF04 (RF15).
- [ ] Um documento é guardado uma vez e pode ser vinculado a vários projetos; a busca filtra pelos documentos do projeto da conversa (teste).
- [ ] Uma pergunta no escopo do projeto cita o documento enviado, com nome e página (RF04, RF12; passo manual).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Upload na página do projeto e job de ingestão
- [ ] Extração de texto de PDF, DOCX e Markdown
- [ ] Collection de documentos e filtro por projeto
- [ ] Citação de documento com nome e página

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
