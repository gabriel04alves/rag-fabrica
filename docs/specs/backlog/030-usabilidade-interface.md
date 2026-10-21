# SPEC-030: Revisão de estilo e usabilidade da interface

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF06, RF12, RF13, RF14, RF02, RF16, RNF06
- **CBBs:** B2, Suporte
- **ADRs relacionados:** ADR-0001, ADR-0005
- **Depende de:** SPEC-007, SPEC-008, SPEC-013, SPEC-029
- **Marco:** Complementos
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

As cinco páginas do app (Chat, Inventário, Projetos, Repositórios e Painel) passam por uma revisão de estilo e usabilidade: tema único, estados vazios que dizem o que fazer, retorno de carregamento e de erro, rótulos acessíveis e vocabulário consistente. Serve a quem usa o chat e a quem administra, às capturas do Cap. 4 e à utilidade percebida do objetivo 5. Pedido do humano no roadmap de 2026-10-20.

## Fora do escopo

- CSS ou HTML customizado, fontes externas e animações; o `unsafe_allow_html` segue desligado. O estilo vem do tema em `.streamlit/config.toml` e dos elementos nativos.
- Funcionalidade nova: feedback (SPEC-018), mermaid (SPEC-019), página de configuração (SPEC-017), modelos (SPEC-026) e login (SPEC-014).
- Mudança no núcleo, nos casos de uso ou no prompt. Uma melhoria que pedir dado novo do núcleo vira sugestão nesta spec.
- Teste de usabilidade com bolsistas (pendência "Com o Fábio").
- Páginas que ainda não existem: elas seguem as convenções que esta spec registra.

## Pronto quando

- [ ] A auditoria das cinco páginas, com as skills `ui-ux-pro-max` e `developing-with-streamlit`, fica registrada nesta spec; cada achado está marcado como corrigido, sugestão ou fora do escopo (passo descrito na Verificação).
- [ ] O tema fica em `.streamlit/config.toml`, e o texto principal tem contraste de ao menos 4,5:1 sobre o fundo (WCAG AA), com o cálculo registrado na Verificação.
- [ ] Cada página sem dados (sem projetos, sem repositórios, sem consultas, chat sem escopo) diz o que fazer a seguir e onde (teste `AppTest`).
- [ ] As ações que esperam o worker ou o LLM mostram retorno de carregamento, e os erros aparecem em português, sem traceback nem o texto cru da exceção (teste `AppTest`; RF18, RNF06).
- [ ] Todo widget tem rótulo acessível, e as ações destrutivas (remover projeto, remover repositório) pedem confirmação (teste `AppTest`).
- [ ] No chat, cada fonte mostra rótulo clicável, classe e autores pelo handle, e a abstenção fica visualmente distinta de uma resposta (teste `AppTest`; RF12, RF13, RF14).
- [ ] As convenções de interface (títulos, ícones, vocabulário, estados vazios, mensagens) ficam em `docs/arquitetura/interface.md`, e as cinco páginas as seguem.
- [ ] Capturas das cinco páginas, antes e depois, ficam registradas para o Cap. 4 (passo manual descrito na Verificação).
- [ ] `uv run lint-imports` passa (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Auditoria das cinco páginas e capturas de antes
- [ ] Convenções em `docs/arquitetura/interface.md`
- [ ] Tema em `.streamlit/config.toml`
- [ ] Chat: fontes, abstenção, carregamento e erros
- [ ] Páginas de admin: estados vazios, confirmações e mensagens
- [ ] Testes `AppTest` e capturas de depois

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

Registro do que mudou em relação ao plano, e por quê. Decisão de arquitetura vira ADR. Ideia fora do escopo entra aqui como sugestão.
