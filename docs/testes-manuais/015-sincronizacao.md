# SPEC-015: sincronização incremental e agendada

Adiado pelo humano em 2026-10-30. A verificação automática passou em `34a499d`.

## Passos

1. Suba o worker (`uv run rag-worker executar`) e o app.
2. Num repositório pequeno já indexado, faça um commit que altere um arquivo e dê push.
3. Em Admin › Sincronização, clique em "Sincronizar agora".
4. Com o job concluído, confira na tabela que Novos e Removidos são poucos (só os chunks do arquivo alterado) e que um repositório sem mudança mostra "sem mudanças".
5. Pergunte no chat algo sobre a mudança e confira a citação.
6. Opcional: ligue a agenda a cada hora e confira, depois de vencer, um job com "Pedido por: agenda".

## Resultado

Pendente.
