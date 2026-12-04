# Golden da avaliação

`golden.jsonl` tem as perguntas da avaliação técnica, uma por linha, escritas pelo autor (SPEC-057). O esquema fica no núcleo (`dominio/avaliacao/golden.py`), e a leitura recusa a linha fora dele apontando o número dela. Confira contra o índice com `uv run rag-avaliacao validar`.

```json
{"id": "painel-a3-001", "projeto": "Painel", "repositorios": ["fabricadesoftware-ifc/fabricaPainel_backEnd"], "categoria": "A3", "pergunta": "Por que ...?", "resposta_referencia": "...", "ativos_referencia": [{"tipo": "pr", "repositorio": "fabricadesoftware-ifc/fabricaPainel_backEnd", "numero": 39}]}
```

## Campos da pergunta

| Campo | Obrigatório | Valores |
| --- | --- | --- |
| `id` | sim | Único no arquivo; `<projeto>-<categoria>-<nnn>` |
| `projeto` | sim | Nome do projeto |
| `repositorios` | sim | Escopo da pergunta, `owner/nome` |
| `categoria` | sim | `A1` (Código), `A2` (Documentação), `A3` (Decisão, inclui o histórico), `A5` (Autoria) ou `abstencao` |
| `pergunta` | sim | Em português |
| `resposta_referencia` | sim | Em português; vazia só na `abstencao` |
| `ativos_referencia` | sim | Lista de ativos, abaixo; vazia só na `abstencao` |
| `ramo` | não | Ramo que a pergunta nomeia |
| `esperado` | não | `fora_do_indice` ou `em_andamento`, quando a pergunta mira o aviso ou o rótulo do ramo; prevalece sobre a categoria na pontuação |

## Ativos de referência

Todo ativo com `repositorio` precisa estar no escopo da pergunta.

| `tipo` | Campos | Acerto na recuperação |
| --- | --- | --- |
| `arquivo` | `repositorio`, `caminho`, `linhas` opcional `[início, fim]` | Qualquer ramo e versão do caminho |
| `mapa` | `repositorio` | O mapa do repositório |
| `issue`, `pr` | `repositorio`, `numero` | O ativo da issue ou do PR |
| `commit` | `repositorio`, `sha` curto ou completo | O commit; o prefixo é resolvido contra o catálogo e recusado se for ambíguo |
| `linha-do-tempo` | `repositorio`, `inicio` e `fim` (`AAAA-MM`) | Presença da linha do tempo no contexto fixo |
| `autoria` | `repositorio`, `diretorio` opcional | Algum ativo de autoria do repositório ou, com `diretorio`, do diretório |
| `documento` | `nome`, `pagina` ou `secao` opcional | O documento enviado |

A rodada, as saídas e os relatórios ficam fora daqui, no volume de dados (`RAG_DIR_DADOS/avaliacao/<rodada>/`); o registro e o relatório da rodada real são versionados pela SPEC-058.
