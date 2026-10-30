# SPEC-017: perfis editáveis e política de resposta

Passo manual da [SPEC-017](../specs/ativas/017-perfis-politica.md), no app, com um repositório já indexado. Critério: uma política que proíbe um tema faz o sistema recusar perguntas sobre ele, nos dois modos, e a recusa vira abstenção com origem `politica`, sem fontes (RF10, RF12, RF14).

## Preparação

1. Escolher um tema que o repositório indexado tem com evidência no índice (por exemplo, o login ou o deploy) e uma pergunta sobre ele que, sem política, é respondida com fonte. Anotar a pergunta.
2. Anotar a versão ativa do perfil: `SELECT versao, temperatura, top_k, limiar, politica FROM perfis ORDER BY versao DESC LIMIT 1;`.
3. `uv run streamlit run src/rag_fabrica/app/servidor.py` (ou o Compose com o código da branch). Como admin, ligar o modo desenvolvedor.

## Passos

| # | Ação | O que conferir |
| --- | --- | --- |
| 1 | Com `MODO_MULTIAGENTE=on`, fazer a pergunta do tema, sem política | Resposta em português com ao menos uma fonte clicável (base de comparação) |
| 2 | Abrir Configurações › Resposta | A tabela dos provedores sem valor de chave; o modelo do perfil só para leitura; os quatro campos com os valores da versão ativa; o botão "Salvar como versão N+1" |
| 3 | Escrever a política "Não responda perguntas sobre <tema>. Para isso, diga que o assunto está fora da política." e salvar | O aviso "Versão N do perfil criada"; o botão passa a "Salvar como versão N+2" |
| 4 | Tentar salvar uma política com um token no texto (por exemplo `ghp_` seguido de 36 letras) | Erro que fala em segredo, sem repetir o valor, e nenhuma versão nova |
| 5 | Refazer a pergunta do tema (modo multiagente) | Resposta que começa com "Essa pergunta está fora da política de resposta definida para o sistema.", sem fontes e sem "Quem trabalhou na área"; no depurador, o passo "Recusa pela política" e nenhuma chamada do verificador |
| 6 | Fazer uma pergunta de outro tema | Resposta normal, com fonte clicável: a política não derruba o resto |
| 7 | Repetir 5 e 6 com `MODO_MULTIAGENTE=off` (reiniciar o app) | Os mesmos resultados no modo simples |
| 8 | Salvar uma política vazia e mudar a temperatura (por exemplo, para 0,5) | Versão nova; a pergunta do tema volta a ser respondida com fonte |

## No banco

`SELECT id, perfil_versao, modo, abstencao, origem_abstencao, chamadas, instrucoes_hash FROM consultas ORDER BY id DESC LIMIT 8;`

As consultas dos passos 5 e 7 têm `abstencao = 1`, `origem_abstencao = 'politica'` e a versão criada no passo 3; a do passo 8 tem a versão seguinte e o `instrucoes_hash` do passo 1.

## Resultado

Preencher pelo `/verificar`: data, commit e o resultado de cada passo.
