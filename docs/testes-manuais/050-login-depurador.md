# Roteiro manual: SPEC-050

**Etapa:** implementação. Executar na etapa `/verificar`; não marcar como feito a partir deste roteiro.

## Preparação

1. Usar conta de teste já liberada como admin e, se possível, outra como usuário comum. Não gravar nomes, e-mails, tokens, conteúdo privado ou capturas de projeto real.
2. Subir o app pelo lançador `uv run streamlit run src/rag_fabrica/app/servidor.py`. Para ver o login sem Google, usar apenas o cenário falso local de inspeção descrito em [`../capturas/050/README.md`](../capturas/050/README.md); o modo `RAG_LOGIN=local` pula a tela de entrada.
3. Em ambos os temas, usar janelas de 390, 768 e 1440 px, sem rolagem horizontal. Fazer as capturas apenas no cenário falso.

## Entrada e permissões

- [ ] Na tela inicial, conferir marca, título, o que o assistente consulta, ação principal e os rótulos “Exemplo ilustrativo” e “projeto fictício”. O exemplo não deve ser clicável nem parecer fonte real.
- [ ] No menu ⋮, escolher Claro, Escuro e Sistema; o login inteiro acompanha a escolha, com texto legível, e o menu não mostra Deploy nem opções de desenvolvedor.
- [ ] Com redução de movimento ligada no sistema, as folhas do exemplo aparecem sem animação.
- [ ] Chegar ao botão pelo teclado; conferir foco visível e ativação por Enter. No fluxo real, o botão abre o provedor Google já configurado.
- [ ] Entrar com conta liberada: seguir para o chat sem a apresentação estática. Navegar por Admin › Projetos, voltar ao chat e sair. Repetir o login; o HTML/CSS do login não aparece nas outras páginas.
- [ ] Tentar conta não cadastrada ou inativa, se houver conta de teste; conferir recusa sem chat. No primeiro acesso de teste, conferir consentimento antes do chat.
- [ ] Repetir no modo local separado: sem tela Google, com aviso “Sem login”. 

## Evidência já produzida na implementação

As capturas de antes/depois, cenários falsos, resultados dos testes afetados e limitações estão em [`../capturas/050/README.md`](../capturas/050/README.md).

A etapa `/verificar` deve registrar o commit, as saídas reais de `uv run pytest` e `uv run lint-imports`, além do resultado de cada item manual. Esta página é um roteiro, não uma aprovação.
