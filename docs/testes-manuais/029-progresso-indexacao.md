# SPEC-029: passos manuais pendentes

- **Spec:** [`029-progresso-indexacao.md`](../specs/finalizadas/029-progresso-indexacao.md)
- **Registrado em:** 2026-10-20, no `/verificar` do commit `1f9d892`
- **Parte automática:** passou (`AppTest` da página e teste da CLI com `capsys`)

Os dois passos gastam cota de embedding. Use o menor repositório indexado. Se aparecer um 429, a barra parada com a hora da última atualização é o esperado.

## A. Página Admin › Repositórios com o worker real

1. Terminal 1: `uv run rag-worker executar`
2. Terminal 2: `uv run streamlit run src/rag_fabrica/app/servidor.py`
3. Em Admin › Repositórios, clique em **Reindexar** no `fabricadesoftware-ifc/fabricaNeeds_backEnd`.
4. Confira:
   - a coluna "Progresso" e a barra mudam de etapa (discussões, ramos, histórico, ativos, embedding, índice);
   - no embedding, "N/total textos" sobe a cada ~5 s, com "atualizado às HH:MM:SS";
   - a página continua respondendo enquanto o job roda.

**Resultado:** pendente.

## B. `rag-worker ingerir` no terminal

1. `uv run rag-worker ingerir fabricadesoftware-ifc/fabricaNeeds_backEnd --reprocessar`
2. Confira que as linhas de progresso aparecem durante a execução e que o resumo final sai no fim.
3. Repita com `2>/dev/null`: só o resumo deve aparecer, o que confirma que o progresso vai para o stderr.

**Resultado:** pendente.
