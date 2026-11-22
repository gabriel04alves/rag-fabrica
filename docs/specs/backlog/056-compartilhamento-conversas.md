# SPEC-056: Compartilhamento de conversas por link interno, só leitura, revogável e com continuação

- **Status:** Rascunho
- **Tipo:** feat
- **Requisitos:** RF20 (novo, escrito nesta entrega); toca RF06, RF11, RF12, RF16, RF18, RNF01, RNF04
- **CBBs (KM):** B5
- **ADRs relacionados:** ADR-0016; ADR-0034 (a propor nesta entrega, status Proposto)
- **Depende de:** SPEC-007, SPEC-014, SPEC-022 (concluídas)
- **Marco:** Complementos; antecipada pelo humano (2026-11-22), antes do fluxo de avaliação
- **Branch:** preenchida pelo `/plano`
- **PR:** preenchido pelo `/implementar`

## Objetivo

Responde ao feedback dos usuários, que pediram um jeito de compartilhar conversas entre si. O dono de uma conversa gera um link interno. Quem abre o link precisa estar logado e ter permissão no projeto, e vê a conversa só para leitura, como estava no momento do compartilhamento, com as citações. Se quiser, copia a conversa para uma conversa própria e continua perguntando. O dono pode revogar o link.

## Fora do escopo

- Compartilhar com pessoas escolhidas pelo e-mail ou ter uma lista "Compartilhadas comigo" (opção B do roadmap de 2026-11-22). Mostraria os e-mails dos usuários a quem não é admin e ligaria o pseudônimo a um e-mail (RNF04).
- Exportar a conversa em Markdown ou PDF (opção C). Fica como sugestão; a SPEC-051 já copia uma resposta de cada vez.
- Link público, sem login. O app tem repositórios privados e projetos restritos.
- Expiração automática do link. Depende da pendência "Retenção dos dados pessoais".
- Contar compartilhamentos e aberturas no painel de uso. Fica como sugestão: seria insumo para o KM B6.
- Editar a conversa compartilhada ou colaborar nela em tempo real.
- Copiar para quem recebe os votos (RF17) ou o depurador do modo desenvolvedor.
- Qualquer mudança no `responder`, no prompt, no índice ou na avaliação (RF19).

## Pronto quando

- [ ] Só o dono gera o link de compartilhamento de uma conversa, e a interface deixa copiá-lo. O núcleo confere o dono (teste do caso de uso).
- [ ] Quem abre o link e passa pela entrada (`Entrar`) com permissão no projeto vê a conversa só para leitura. As citações clicáveis, o mermaid e as fontes aparecem como no chat; os votos e o depurador não (teste e passo manual no navegador).
- [ ] A vista mostra a conversa como estava no momento do compartilhamento: mensagens gravadas depois não aparecem (teste).
- [ ] O link mostra uma mensagem em português e nenhum conteúdo quando a pessoa não tem permissão no projeto restrito, quando o projeto foi removido, quando o link foi revogado e quando o token é inválido. A conferência fica no núcleo, não na interface (teste).
- [ ] O dono revoga o link, e a abertura seguinte já falha (teste).
- [ ] "Continuar numa conversa minha" cria, para quem recebeu, uma conversa nova com o projeto e os repositórios que seguem no projeto e no índice, e com o histórico copiado. A pergunta seguinte usa esse histórico, como no aceite do RF06 ("e no frontend?") (teste e passo manual).
- [ ] Nada liga quem recebe a quem compartilhou. A tabela nova não guarda e-mail nem quem recebeu, e a vista não mostra quem compartilhou. O token é aleatório e não sai de ids. Abrir o link não grava em `consultas`. As perguntas feitas na conversa continuada vão para `consultas` com o pseudônimo de quem pergunta (RNF04, RF16; teste).
- [ ] O RF20 está em `docs/requisitos/funcionais.md` e o ADR-0034 está em `docs/adr/` como Proposto. `docs/arquitetura/dados.md`, `docs/arquitetura/visao-geral.md` e `docs/memoria/glossario.md` registram a tabela nova e o termo "conversa compartilhada".
- [ ] `uv run lint-imports` e `uv run pytest tests/arquitetura -v` passam (RNF01).
- [ ] Testes passam.

## Plano

Como o agente pretende implementar: módulos tocados, portas e adaptadores novos, tabelas, migrações, e que RF, CBB e métrica cada parte serve. Preenchido pelo `/plano`, antes de codar, e aprovado pelo humano.

## Tarefas

Preliminares; o `/plano` refina.

- [ ] Escrever o RF20 em `docs/requisitos/funcionais.md` (origem: feedback de usuários; prioridade a confirmar com o humano) e o ADR-0034 Proposto. O ADR trata da regra de acesso à conversa compartilhada: link interno, conversa no estado do compartilhamento, permissão do projeto conferida no núcleo, e complementa o ADR-0016.
- [ ] Migração `024_compartilhamentos.sql`: o token guardado só como hash, a conversa, a última mensagem incluída, `criado_em` e `revogado_em`.
- [ ] Criar a porta e o adaptador SQLite dos compartilhamentos.
- [ ] Criar os casos de uso em `aplicacao/chat/`: compartilhar, revogar, abrir a compartilhada e continuar. Todos conferem o dono ou a permissão do projeto.
- [ ] Na interface: botão de compartilhar e de revogar na conversa, rota pelo parâmetro da URL, vista só leitura que reaproveita os formatters do chat e botão "Continuar numa conversa minha".
- [ ] Testes do núcleo, do adaptador e da página. Passo manual no navegador.
- [ ] Atualizar `dados.md`, `visao-geral.md` e o glossário.

## Verificação

Preenchida pelo `/verificar`: data, commit verificado, resultado de cada critério e um trecho da saída real.

## Revisão acadêmica

Preenchida pelo `/revisar`: data, commit revisado, CBBs e objetivo atendidos, pontos ponderados com o humano e a decisão de cada um, e o que a entrega rende para o texto.

## Desvios e notas

- **Roadmap de 2026-11-22:** o humano escolheu, entre quatro opções, o link interno com continuação (opção A). Também antecipou a entrega para antes do fluxo de avaliação. A entrega é F2: não muda as respostas avaliadas.
- **KM B5 sem métrica própria:** o compartilhamento instrumenta o KM B5 (Compartilhamento), mas nenhuma métrica da avaliação o mede, porque a rodada não exercita a interface. No texto, entra como descrição do mecanismo. A contagem no painel fica como sugestão.
- **Base da URL do link:** o endereço muda entre a máquina local e o Fabroku. O `/plano` decide entre ler do contexto do Streamlit ou de uma configuração em `composicao/settings.py`.
- **Pendências que a entrega toca, sem travar:** "Retenção dos dados pessoais" (a tabela nova também guarda dados) e "Bolsistas e repositórios privados no endereço público".
