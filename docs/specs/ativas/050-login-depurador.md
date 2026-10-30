# SPEC-050: Apresentação do login e disposição do depurador

- **Status:** Em andamento (2026-10-30)
- **Tipo:** feat
- **Requisitos:** RF06, RF11, RNF01, RNF06, RNF08; preserva RF12, RF14, RF18
- **CBBs:** KAM B2 (KM B5), Suporte (KM A4); apoio à inspeção do artefato, sem nova métrica de KM
- **ADRs relacionados:** ADR-0001, ADR-0002, ADR-0005, ADR-0014, ADR-0025, ADR-0026, ADR-0031 (Proposto)
- **Depende de:** SPEC-014, SPEC-030 e SPEC-039 (finalizadas)
- **Marco:** Complementos; abertura antecipada por pedido do humano em 2026-10-30
- **Branch:** feat/050-login-depurador
- **PR:** [#51](https://github.com/gabriel04alves/rag-fabrica/pull/51), em rascunho

## Objetivo

Dar ao login uma apresentação de produto de tecnologia, coerente com o restante do app, e melhorar a disposição do chat ao ativar o depurador. Tudo continua dentro do app Streamlit, sem outro frontend, módulo de serviço ou dependência nova.

## Fora do escopo

- Redesenhar páginas de administração, consentimento ou acesso negado.
- Trocar autenticação, autorização, navegação geral, tema global ou stack.
- Alterar prompts, agentes, recuperação, eventos de depuração, persistência ou avaliação.
- Criar landing pública separada, JavaScript personalizado, biblioteca de componentes, serviço ou pipeline de frontend.
- Exibir dados reais de projetos ou consultas antes do login.
- Medir ganho de usabilidade ou aceitar ADRs pelo agente.

## Pronto quando

- [x] Login apresenta identidade do produto, descrição curta, exemplo explicitamente ilustrativo e ação de entrada destacada, mantendo o azul e os tons neutros atuais; revisão visual com capturas.
- [x] O botão nativo continua chamando `st.login` com o provedor existente; consentimento, recusa de acesso e modo local continuam funcionando (testes de sessão e passo manual).
- [x] HTML/CSS ficam restritos à apresentação do login; ao entrar, sair ou trocar de página não alteram chat e administração (inspeção nos temas claro e escuro).
- [x] Em 390, 768 e 1440 px, login e chat com depurador têm textos e ações acessíveis, sem sobreposição nem rolagem horizontal da página; blocos de código podem ter sua própria rolagem.
- [x] Teclado alcança entrada e controles, foco é visível, hierarquia de títulos é coerente e contraste de texto normal é de ao menos 4,5:1 nos dois temas (inspeção e testes de tema aplicáveis).
- [x] Convenções de interface atualizadas e evidências antes/depois registradas em `docs/capturas/050/`, sem dados pessoais ou conteúdo privado.
- [x] `uv run pytest` e `uv run lint-imports` passam na etapa `/verificar`.

## Plano

### Direção aprovada e base da exploração

O humano pediu uma landing dentro do Streamlit, com estética de produto de tecnologia próxima do sistema existente, e melhoria do chat ao ligar o debugging. Autorizou fechar a spec e abrir a entrega, sem exigir um protótipo prévio. A aprovação cobre esse recorte; a composição visual será refinada na implementação com as skills e verificada no navegador.

O login atual, em `app/sessao.py::_tela_entrar`, concentra título, parágrafo e botão num bloco pequeno. A captura `docs/capturas/030/depois/01-entrar.jpg` confirma esse desenho, mas é evidência histórica: a implementação começa com capturas atuais. O tema usa azul `#2563EB`, branco/slate no claro e fundos escuros no escuro.

No `app/app_pages/chat.py`, ativar o depurador troca o layout para amplo e cria colunas 3:2, enquanto `st.chat_input` fica fora delas. É uma hipótese concreta para a desconexão visual relatada, ainda sem reprodução no navegador. `app/depurador.py` já oferece rastros por conversa, etapas ao vivo e abas para conteúdo bruto; esses recursos serão reaproveitados.

### Login

- Trabalhar em `app/sessao.py`, preservando `entrar`, a checagem de identidade e os casos de uso. Manter a entrada Google como widget nativo, sem simular OAuth em HTML.
- Usar `st.html` para apresentação estática, com estilos sob classes próprias do login. CSS não deve depender de classes geradas pelo Streamlit nem esconder globalmente elementos do app.
- Composição proposta: identidade e promessa curta, ação de entrada e orientação de acesso; ao lado, demonstração visual de uma pergunta e suas fontes. Em largura estreita, a entrada precede a demonstração. Título candidato: “Entenda o código. Encontre o contexto.”
- O exemplo é fictício e rotulado como ilustrativo, sem links inventados que aparentem ser fontes reais, sem chamada ao LLM e sem consultar o índice. Não promete resposta com evidência quando o sistema precisa se abster.
- HTML/CSS estáticos podem ficar em arquivos locais dentro de `app/`, se facilitar manutenção, incluídos no pacote e imagem existentes. Sem novo pacote Python, serviço, fonte remota ou dependência. Conferir o empacotamento antes de escolher arquivo externo em vez de constante local.
- Registrar em `docs/arquitetura/interface.md` a exceção à convenção de elementos nativos, restrita ao login e explicitamente pedida pelo humano. As demais telas mantêm a convenção.

### Chat e depurador

- Trabalhar em `app/app_pages/chat.py`, `app/depurador.py` e, só se necessário para a configuração de largura, `app/main.py`. Reaproveitar os componentes nativos.
- Priorizar a conversa e apresentar depuração como painel auxiliar com cabeçalho estável, estado vazio claro e detalhes longos recolhidos. Preservar seleção de pergunta, abas e acompanhamento ao vivo.
- Validar na versão instalada como posicionar `st.chat_input` junto à conversa sem prejudicar o envio ou o rerun. Preferir entrada dentro da coluna da conversa e painel ao lado em telas amplas; documentar eventual mudança do comportamento fixo no rodapé.
- Em telas estreitas, garantir composição empilhada legível com painel recolhível e entrada próxima da conversa. A implementação pode ajustar proporção e agrupamento com elementos nativos; não pode introduzir um componente ou JavaScript para detectar largura.
- Manter chaves dos widgets e isolamento por conversa. Alternar o modo não refaz a pergunta, não chama provedores e não apaga rastros. Não alterar threads, fila de eventos, teto de chamadas ou autorização do núcleo.

- Antes de fechar o layout, validar no navegador a preservação do texto ainda não enviado. Manter estrutura estável para a entrada nos dois modos; apenas repetir a chave pode não bastar quando o widget muda de posição.
- O empilhamento depende do comportamento responsivo nativo da versão instalada. Se as colunas não passarem nos critérios sem CSS externo ao login, usar o painel recolhível abaixo da conversa em todas as larguras. Essa alternativa está dentro do recorte e deve ser registrada nas evidências.

### Rastreio e limites acadêmicos

| Parte | Requisito e CBB | Evidência |
| --- | --- | --- |
| Entrada no app | RF11, Suporte / KM A4 | Autenticação e permissões preservadas; fluxo verificado |
| Conversa com depurador | RF06, KAM B2 / KM B5 | Envio único, histórico preservado e inspeção visual |
| Coerência e manutenção | RNF01, RNF06, RNF08 | Import-linter, textos em português e convenções |

É refinamento da instanciação na DSR. Não muda o método nem os indicadores da rodada. A pendência “Medida de usabilidade da interface” continua aberta; capturas e testes não sustentam uma alegação de ganho de usabilidade ou de qualidade do RAG. O ADR-0030 segue Proposto, por isso o rastreio explicita KAM e KM.

### Contratos, dados e riscos

Não há portas, adaptadores, tabelas, migrações ou contratos novos. O contrato que impede o app de importar o `Responder` e as demais fronteiras permanecem.

Riscos: CSS vazar entre páginas; HTML divergir do tema; entrada dentro da coluna deixar de ser fixa; rerun perder estado; painel comprimir a conversa; modo local pular o login na inspeção; testes AppTest não provarem o aspecto visual. Mitigar com estilos próprios, verificação de ambos os temas, sessão simulada sem credenciais reais, testes de comportamento e navegador. Testar saída do login, alternância do modo e navegação de ida e volta.

Skills: `developing-with-streamlit` para APIs e layout; `impeccable` e `ui-ux-pro-max` para crítica visual e acessibilidade; `agent-browser` para inspeção renderizada; `python-patterns` nos ajustes Python; `tcc-rag-fabrica` para rastreio e revisão acadêmica. Não instalar ferramentas ou dependências só para a auditoria. O motor de contexto do Impeccable não estava instalado no planejamento; a leitura direta das instruções, convenções e captura histórica foi usada.

## Tarefas

Cada tarefa de implementação gera um commit, com atualização dos testes de comportamento afetados. O registro de planejamento é separado.

- [x] 1. Registrar a exploração atual e implementar a apresentação do login em `sessao.py`, com HTML/CSS locais e ação nativa. Atualizar `tests/app/test_sessao.py` para preservar entrada, recusa, consentimento e modo local; incluir arquivos estáticos no empacotamento existente se usados.
- [x] 2. Ajustar a disposição da conversa, entrada e depurador. Atualizar `tests/app/test_chat.py`, `test_depurador.py` e `test_disposicao.py` onde o comportamento muda; cobrir alternância, envio único e rastros por conversa. *Desfeita na tarefa 5, a pedido do humano.*
- [x] 3. Revisar acabamento, estados, teclado, larguras e temas com as skills de UI. Corrigir problemas encontrados dentro do recorte e ajustar testes de tema quando houver novas combinações de cor.
- [x] 4. Atualizar `docs/arquitetura/interface.md` e escrever o roteiro em `docs/testes-manuais/050-login-depurador.md`, com capturas antes/depois e limitações observadas, sem antecipar `/verificar` ou `/revisar`.
- [x] 5. Refazer o login com as skills de UI (`ui-ux-pro-max`, `impeccable`, `developing-with-streamlit`), desfazer chat e depurador e atualizar contraste, capturas, `interface.md` e o roteiro manual.
- [x] 6. Segunda passada no login (palco de fontes, nota de rodapé, robô), troca de tema pelo menu nativo e cores por `light-dark()`.
- [x] 7. Recolher as Configurações do admin num expansor no chat, aberto fora dele, para as conversas e a conta caberem na tela; ajustar `test_sessao.py` e `test_repositorios.py`.

## Verificação

2026-10-30, commit `48810de`.

| Critério | Como | Resultado |
| --- | --- | --- |
| 1. Apresentação do login | Passo manual (roteiro `testes-manuais/050-login-depurador.md`) | Passou |
| 2. `st.login`, consentimento, recusa, modo local | Testes de sessão e passo manual | Passou |
| 3. HTML/CSS restritos ao login | Passo manual nos dois temas | Passou |
| 4. 390, 768 e 1440 px | Passo manual | Passou |
| Disposição e estados do depurador | Fora da entrega desde a refação (ver Desvios e notas) | Retirados dos critérios na `/revisar`; viram pendência para spec futura |
| 7. Teclado, foco, títulos e contraste | Passo manual e testes de tema | Passou |
| 8. Convenções e capturas | `docs/arquitetura/interface.md` e `docs/capturas/050/` presentes | Passou |
| 9. `uv run pytest` e `uv run lint-imports` | Comandos | Passou |

```
1413 passed, 4 deselected, 5 warnings in 93.97s (0:01:33)
Contracts: 9 kept, 0 broken.
```

## Revisão acadêmica

2026-10-30, commit `b2fb8a8`.

- **CBBs:** KAM B2 (KM B5) e Suporte (KM A4). A entrega é apoio de interface (login e navegação), sem métrica de KM nova.
- **Requisitos:** RF06, RF11, RNF01, RNF06, RNF08; `responder`, agentes, índice e avaliação não foram tocados.
- **Objetivo e DSR:** objetivo 5 (interface) e etapa de demonstração.

| Ponto | Decisão | Onde ficou |
| --- | --- | --- |
| Critérios do depurador (disposição e estados) fora da entrega | Registrar como pendência | Critérios retirados da spec; pendência em `pendencias.md` |
| `toolbarMode` de `minimal` para `viewer` (tema global, fora do escopo original) | Aceito, por pedido do humano | Desvios e notas |
| Título e Objetivo ainda citam a disposição do depurador | Aceito como está | Histórico da spec preservado |
| ADR-0031 (Codex) diverge de `AGENTS.md` e da skill (ADR-0013) | Manter a pendência | `pendencias.md` |
| Polimento do login fora do caminho crítico | Aceito: pedido direto do humano | Este registro |

**Para o texto:** uma linha no Cap. 4 de que o login é Suporte (KM A4), sem métrica própria; a usabilidade segue na pendência de 2026-10-22 (objetivo 5).

## Desvios e notas

- Entrega nova solicitada diretamente nesta conversa, com autorização para escrever o plano e abrir a entrega; inclusão pontual no roadmap sem reordenar as outras entregas. A spec é criada em backlog e movida por `git mv` para ativas nesta abertura.
- O humano autorizou levar a alteração preexistente `.agents/` no `.gitignore` nesta entrega como entrada do Codex no apoio ao desenvolvimento. Ela exclui skills locais, não instala nem versiona ferramentas. O ADR-0031 registra a proposta; nenhum ADR anterior é marcado como substituído pelo agente.
- “Fechar a spec” nesta conversa significa concluir seu planejamento. O status não é Concluída e a pasta não é finalizadas: isso cabe ao `/pr` após implementação, verificação e revisão.

- Implementação: entrada inline na primeira coluna nos dois modos, com chave `pergunta`. Perde o rodapé fixo, mas mantém a associação com o histórico e o rascunho ao alternar (confirmado no navegador). Colunas nativas empilham em 390 px; não foi necessário adotar o painel abaixo em todas as larguras.
- O resumo do rastro com falha aparecia como concluído após rerun. A apresentação agora guarda a situação na sessão (`Rastro.falhou`); eventos, chamadas e persistência continuam iguais.

- **2026-10-30, refação do login a pedido do humano.** A primeira implementação, feita com apoio do Codex, foi considerada ruim. O humano autorizou desfazer as mudanças do chat e do depurador e pediu um login melhor, com as skills de UI. O chat, o depurador e seus testes voltam ao estado de `ea8efa4`; a parte de depurador desta spec fica sem entrega e os critérios dela (disposição com depurador, estados do depurador) passam a ser sugestão para uma spec futura. O login foi redesenhado: marca com glifo, o que o assistente consulta, ação de largura contida, exemplo que imita o chat e cores por `prefers-color-scheme`. O `st.html` remove `svg` e descarta um `<style>` que contenha texto parecido com tag; os ícones são máscaras CSS. Tarefa 5 registra a refação.
- **2026-10-30, tema e segunda passada no login.** O humano pediu um login mais ousado e um botão para trocar o tema. O menu ⋮ nativo volta com `toolbarMode = "viewer"` (Sistema, Claro, Escuro), sem as opções de desenvolvedor. Isso muda a configuração global que a SPEC-030 fixou em `minimal` e toca "tema global", fora do escopo original; entra por pedido explícito do humano. As cores do login usam `light-dark()` para seguir o tema escolhido; navegador sem suporte fica com o claro. O glifo de colchetes virou o robô, como no restante do app. As skills `frontend-design` e `modern-css` entram no repositório a pedido do humano.
