# SPEC-026: gestão dos modelos no Admin

Passo manual da [SPEC-026](../specs/finalizadas/026-gestao-modelos.md), no app, com um repositório já indexado e o modo multiagente ligado (`MODO_MULTIAGENTE=on`). Critério: trocar pela página o modelo do compositor para outro provedor e responder uma pergunta com ao menos uma fonte clicável, em português (RF12, RNF06).

## Preparação

1. Anotar a versão ativa do perfil: `SELECT versao, modelos FROM perfis ORDER BY versao DESC LIMIT 1;`. Na primeira subida depois da migração 021, se o `.env` tem `RAG_MODELO_*`, a semente cria uma versão nova com o mapa dele.
2. `uv run streamlit run src/rag_fabrica/app/servidor.py`, ou o Compose com o código da branch (`restart app worker` depois de mudar o `.env`).
3. Como admin, abrir Configurações › Modelos e ligar o modo desenvolvedor.

## Passos

| # | Ação | O que conferir |
| --- | --- | --- |
| 1 | Olhar a tabela de provedores | Gemini, Groq e Ollama, com a variável da chave e "definida", "falta ..." ou "sem chave"; nenhum valor de chave na tela |
| 2 | Olhar os campos | Um campo por papel, na ordem do fluxo, com a cadeia da versão ativa; o vazio mostra o modelo do perfil |
| 3 | Pôr no Compositor um modelo de outro provedor que o atual (por exemplo, `gemini:<modelo flash>` se hoje é `groq:`), com o atual depois da vírgula, e salvar | O aviso "Versão N do perfil criada" e o botão passa a "Salvar como versão N+1" |
| 4 | Se a `GROQ_API_KEY` não está no `.env`, tentar salvar um `groq:` | Erro que cita `GROQ_API_KEY`, sem criar versão |
| 5 | No chat, fazer uma pergunta sobre o repositório | Resposta em português com ao menos uma fonte clicável; no depurador, a etapa do compositor com o `provedor:modelo` novo |
| 6 | Mudar um `RAG_MODELO_*` no `.env` e reiniciar o app | Nada muda no mapa da página nem na versão ativa |

## No banco

`SELECT c.id, c.perfil_versao, e.papel, e.modelo, e.situacao FROM consultas c JOIN consultas_etapas e ON e.consulta_id = c.id ORDER BY c.id DESC, e.ordem LIMIT 10;`

A consulta do passo 5 tem a versão criada no passo 3, e a etapa `compositor` tem o modelo novo.

## Resultado

Passou em 2026-10-28, no commit `e2510e5`, nos seis passos (resultado dado pelo humano).
