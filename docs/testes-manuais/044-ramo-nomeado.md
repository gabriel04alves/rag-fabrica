# SPEC-044: ramo nomeado na pergunta

Passo manual da [SPEC-044](../specs/ativas/044-ramo-nomeado-na-pergunta.md), no app, com o `fabricaTransparencia` já indexado (o `dev` está entre os ramos ingeridos). Repetir nos dois modos: `MODO_MULTIAGENTE=off` e `on`.

## Preparação

1. `uv run streamlit run src/rag_fabrica/app/servidor.py`, ou o Compose com o código da branch (`restart app worker` depois de mudar o `.env`).
2. Conversa nova com o projeto do `fabricaTransparencia`. Como admin, ligar o modo desenvolvedor para ver o evento "Ramo".

## Perguntas

| # | Pergunta | O que conferir |
| --- | --- | --- |
| 1 | "O que já tem desenvolvido na dev do repo?" | Descreve o conteúdo do `dev`, com citações; os links de código levam à ponta do `dev` e o rótulo diz "(ramo dev)"; evento "Ramo" com `dev · no_ramo` |
| 2 | "Desenhe um diagrama do projeto com base no que está rodando na dev" | Diagrama só com o que os trechos do `dev` mostram, sem o mapa do ramo padrão; citações do `dev` |
| 3 | Em seguida, na mesma conversa: "e na main?" | A reescrita mantém o ramo, e a resposta fala do `main` |
| 4 | "O que tem na develop?" | Abre com "O ramo develop não existe nos repositórios do escopo." e lista os ramos; a resposta segue sem o filtro; `inexistente` |
| 5 | Uma pergunta sobre algo que só existe no ramo padrão, nomeando o `dev` | Abstenção que diz em que ramo o conteúdo aparece; `em_outro_ramo` |

## No banco

`SELECT id, modo, abstencao, ramo, ramo_situacao, pergunta_reescrita FROM consultas ORDER BY id DESC LIMIT 5;`

## Resultado

Pendente (`/verificar`).
