# `aplicacao/avaliacao`

A avaliação do artefato: a rodada chama o mesmo `Responder` do chat, com histórico vazio e índice congelado (RF19), e só lê o índice.

| Módulo | Responsabilidade |
| --- | --- |
| `golden.py` | `carregar_golden` e `catalogo_do_indice`: o golden lido pela porta e o catálogo dos repositórios dele, montado dos chunks do índice. |
| `validacao.py` | `ValidarGolden`: confere cada ativo de referência e cada ramo do golden contra o catálogo (RF08). |
| `congelamento.py` | A fila parada, o perfil com o compositor, a fotografia do índice (`fotografar`), o hash das instruções de cada configuração e o `RegistroRodada` (RF19, RNF03). |
| `rodada.py` | `RodarAvaliacao`: as quatro configurações pelo `Responder.rastrear`, com o escopo e os documentos de cada uma, as saídas guardadas, a pendência por cota e a conferência do congelamento no fim (RF19). |
| `estimativa.py` | `EstimarRodada`: as chamadas previstas e máximas por modelo, só das perguntas pendentes, sem chamar o LLM (`rodar --estimar`). |
| `relatorio.py` | `GerarRelatorio`: o relatório da rodada em Markdown e JSON, das saídas guardadas, sem chamar o LLM nem o Chroma. |
| `julgamento.py` | `JulgarRodada`: a recusa do juiz que é modelo da rodada, os itens que faltam no cache, o juiz chamado pela porta e o `--estimar` com as chamadas e os tokens (ADR-0035). |
| `uso.py` | `RelatorioDeUso`: o relatório de uso do estudo naturalístico, de uma cópia do banco só para leitura, em Markdown e sem texto (RNF04). |
