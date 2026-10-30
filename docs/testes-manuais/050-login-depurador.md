# Roteiro manual: SPEC-050

**Etapa:** implementação. Executar na etapa `/verificar`; não marcar como feito a partir deste roteiro.

## Preparação

1. Usar conta de teste já liberada como admin e, se possível, outra como usuário comum. Não gravar nomes, e-mails, tokens, conteúdo privado ou capturas de projeto real.
2. Subir o app pelo lançador `uv run streamlit run src/rag_fabrica/app/servidor.py`. Para ver o login sem Google, usar apenas o cenário falso local de inspeção descrito em [`../capturas/050/README.md`](../capturas/050/README.md); o modo `RAG_LOGIN=local` pula a tela de entrada.
3. Em ambos os temas, usar janelas de 390, 768 e 1440 px. Separar dados reais da inspeção: o depurador pode expor entradas e saídas da consulta. Fazer as capturas apenas no cenário falso.

## Entrada e permissões

- [ ] Na tela inicial, conferir marca, título, ação principal e texto “Exemplo ilustrativo · projeto fictício”. O exemplo não deve ser clicável nem parecer fonte real.
- [ ] Chegar ao botão pelo teclado; conferir foco visível e ativação por Enter. No fluxo real, o botão abre o provedor Google já configurado.
- [ ] Entrar com conta liberada: seguir para o chat sem a apresentação estática. Navegar por Admin › Projetos, voltar ao chat e sair. Repetir o login; o HTML/CSS do login não aparece nas outras páginas.
- [ ] Tentar conta não cadastrada ou inativa, se houver conta de teste; conferir recusa sem chat. No primeiro acesso de teste, conferir consentimento antes do chat.
- [ ] Repetir no modo local separado: sem tela Google, com aviso “Sem login”. Usuário comum não recebe interruptor nem painel do depurador.

## Conversa e depuração

- [ ] Sem modo desenvolvedor, abrir conversa nova, escolher projeto e conferir entrada junto à conversa.
- [ ] Digitar um rascunho sem enviar. Ligar, desligar e ligar o modo; o texto deve permanecer no campo e nenhuma consulta deve ter sido criada.
- [ ] Com o modo ligado, enviar uma pergunta uma vez. Verificar rastro ao vivo, mensagem única, fontes e rastro concluído. O cabeçalho “Depurador” deve permanecer visível. Recolher e abrir o painel por teclado.
- [ ] Fazer segunda pergunta, escolher a primeira no seletor, abrir outra conversa e voltar. Cada conversa deve mostrar apenas seus rastros, até dez por conversa na sessão.
- [ ] Em cenário falso com falha do gerador, conferir aviso no chat e resumo “falha ao responder” no depurador; alternar o modo e verificar que o estado persiste sem reenviar a pergunta.
- [ ] Em 390, 768 e 1440 px e nos dois temas, conferir textos, entrada e painel sem sobreposição nem rolagem horizontal da página. Um bloco de código longo pode rolar dentro do próprio bloco. Em 390 px, conferir entrada antes do painel empilhado.
- [ ] Conferir contraste, foco visível e ordem de Tab. Em leitor de tela, verificar nomes de botão, entrada, seletor da pergunta e expander.

## Evidência já produzida na implementação

As capturas de antes/depois, cenários falsos, resultados dos testes afetados e limitações estão em [`../capturas/050/README.md`](../capturas/050/README.md). A entrada deixa de ficar fixa no rodapé nos dois modos para permanecer junto da conversa e preservar o rascunho ao alternar.

A etapa `/verificar` deve registrar o commit, as saídas reais de `uv run pytest` e `uv run lint-imports`, além do resultado de cada item manual. Esta página é um roteiro, não uma aprovação.
