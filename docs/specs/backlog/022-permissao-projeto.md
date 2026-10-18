# SPEC-022: Permissão por projeto

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF11 (ampliado pelo ADR-0016), RF01, RF06, RF13
- **CBBs:** Suporte, B3
- **ADRs relacionados:** ADR-0002, ADR-0003, ADR-0016
- **Depende de:** SPEC-002, SPEC-007, SPEC-008, SPEC-014
- **Marco:** Complementos
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Cada projeto passa a ser aberto ou restrito. Um usuário só vê e consulta os projetos restritos aos quais o admin o ligou, o que permite ingerir repositórios privados sem expor o conteúdo a quem não deveria vê-lo (ADR-0016).

## Fora do escopo

- Espelhar as permissões do GitHub (alternativa descartada no ADR-0016).
- Permissão por repositório ou por documento, dentro de um projeto.
- Aplicar a permissão na exposição via MCP (SPEC-021), que entra quando aquela spec for planejada.

## Pronto quando

- [ ] `projetos` ganha a visibilidade aberto ou restrito, e uma tabela liga usuários a projetos restritos. As duas são editadas só pelo admin, com o papel conferido no núcleo (RF11, teste).
- [ ] Na página Admin › Projetos, o admin marca um projeto como restrito e escolhe os usuários que o veem (passo manual).
- [ ] O seletor de escopo do chat lista só os projetos abertos e os restritos ligados ao usuário. O admin vê todos (teste com `AppTest`).
- [ ] O núcleo recusa uma pergunta cujo escopo inclua um projeto não permitido, mesmo que o escopo seja montado fora da interface (teste).
- [ ] "Quem sabe sobre X" considera só os projetos permitidos ao usuário (RF13, teste).
- [ ] A CLI de avaliação continua chamando o mesmo `responder`, sem usuário, com os projetos do golden (RF19, teste).
- [ ] Um repositório privado ingerido num projeto restrito não aparece para um usuário fora dele (passo manual com dois usuários).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Migração: visibilidade em `projetos` e tabela usuário × projeto
- [ ] Caso de uso que resolve os projetos permitidos e a checagem no núcleo antes do `responder`
- [ ] Filtro na busca de autoria (RF13)
- [ ] Edição da visibilidade e dos membros em Admin › Projetos
- [ ] Seletor de escopo filtrado

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
