# SPEC-008: passo manual pendente

- **Spec:** [`008-autoria.md`](../specs/finalizadas/008-autoria.md)
- **Registrado em:** 2026-10-20 (pendência "Passo manual da SPEC-008" em [`pendencias.md`](../memoria/pendencias.md))
- **Prazo:** antes da SPEC-012, que mede o acerto nas perguntas de autoria (B4)

## "Quem trabalhou em X?" confere com o `git log`

1. `uv run rag-worker ingerir fabricadesoftware-ifc/fabricaTransparencia`
2. No chat, pergunte: "Quem trabalhou em components/charts?"
3. Compare os handles citados com o `git log -- components/charts` do clone, mapeado pelo `fabricaTransparencia.autores.json`.

**Resultado:** pendente.
