# Registros de decisão de arquitetura (ADR)

Um ADR registra uma decisão que muda a estrutura do sistema, a stack ou uma regra de arquitetura, junto com o motivo. Serve para que humano e agente não refaçam a mesma discussão.

## Quando escrever um

- Escolher ou trocar uma tecnologia, biblioteca crítica ou modelo.
- Criar, mudar ou quebrar uma regra de [`arquitetura/visao-geral.md`](../arquitetura/visao-geral.md).
- Mudar o escopo ou a prioridade de um requisito.
- Fechar uma decisão de [`memoria/pendencias.md`](../memoria/pendencias.md).

Detalhe de implementação que cabe numa spec não precisa de ADR.

## Como escrever

1. Copie [`template.md`](template.md) para `NNNN-titulo-em-kebab-case.md`, com o próximo número livre.
2. Comece com status **Proposto**. Só o humano muda para **Aceito**.
3. Para mudar uma decisão aceita, escreva um ADR novo e marque o antigo como **Substituído por ADR-NNNN**. Não reescreva o conteúdo do antigo.
4. Atualize o índice abaixo e, se for o caso, `memoria/pendencias.md`.

## Índice

| ADR | Decisão | Status |
| --- | --- | --- |
| [0001](0001-interface-streamlit.md) | Streamlit 1.59 ou superior como interface | Aceito |
| [0002](0002-login-google-papeis-no-nucleo.md) | `st.login` com Google; papéis checados no núcleo | Aceito |
| [0003](0003-chromadb-collection-por-repositorio.md) | ChromaDB local, uma collection por repositório | Aceito |
| [0004](0004-ragas-versao-fixada.md) | RAGAS com versão fixada no lock | Aceito |
| [0005](0005-portas-e-adaptadores.md) | Portas e adaptadores, com import-linter | Aceito |
| [0006](0006-desenvolvimento-sdd-com-agentes.md) | Claude Code e Codex guiados por specs (SDD) | Aceito |
| [0007](0007-python-313-com-uv.md) | Python 3.13, fixado com uv | Aceito |
| [0008](0008-sqlite-wal.md) | SQLite em modo WAL | Aceito |
| [0009](0009-camada-bruta-em-disco.md) | Camada bruta em disco | Aceito |
| [0010](0010-embeddings-gemini-001.md) | `gemini-embedding-001` a 768 dimensões | Substituído por 0020 |
| [0011](0011-coleta-github-token-somente-leitura.md) | API do GitHub com token somente leitura, mais git | Aceito |
| [0012](0012-entrega-docker-compose.md) | Docker Compose | Aceito |
| [0013](0013-desenvolvimento-sdd-com-claude-code.md) | Só Claude Code, guiado por specs (SDD); substitui o 0006 | Proposto |
| [0014](0014-fluxo-de-entrega-gitflow.md) | Entregas por commands, com GitFlow, status da spec por pasta e revisão acadêmica | Proposto |
| [0015](0015-nomes-das-classes-da-taxonomia.md) | Classes da taxonomia com nomes descritivos no `Enum`; A1–A5 só no texto | Aceito |
| [0016](0016-permissao-por-projeto.md) | Permissão por projeto: aberto ou restrito, atribuída pelo admin e conferida no núcleo | Aceito |
| [0017](0017-ingerir-todos-os-ramos.md) | Ingerir todos os ramos e todos os commits de cada repositório | Substituído em parte por 0027 |
| [0018](0018-geracao-com-fallback-entre-provedores.md) | Geração por cadeia de modelos configurável no admin, com a Groq como segundo provedor | Aceito; alterado em parte por 0028 |
| [0019](0019-embedder-trocavel-por-perfil-de-indexacao.md) | Embedder trocável por perfil de indexação (Gemini, Mistral, Ollama), sem fallback automático; substitui o 0010 ao ser aceito | Proposto |
| [0020](0020-embeddings-gemini-2.md) | `gemini-embedding-2` a 768 dimensões, com a tarefa em prefixo no texto; substitui o 0010 | Substituído por 0023 |
| [0021](0021-sem-acoplamento-a-modelo-ou-provedor.md) | A aplicação não se acopla a um modelo nem a um provedor de embedding ou geração; a troca é por interface | Aceito |
| [0022](0022-classe-a4-pelo-upload.md) | Classe A4 (atas e planos) aceita no upload de documentos, só pelo envio do admin | Proposto |
| [0023](0023-embedder-local-embeddinggemma-2.md) | Embeddings locais em CPU com o EmbeddingGemma 2 (só texto, 768), Harrier-0.6b como alternativa e checagem de não regressão contra o Gemini; substitui o 0020 | Aceito |
| 0024 | API FastAPI do núcleo (reservado para o `/plano` da SPEC-035) | — |
| [0025](0025-modo-multiagente-implementacao-propria.md) | Modo multiagente com implementação própria atrás de portas (orquestrador, especialistas por classe, compositor e verificador, teto de 9 chamadas), esforço por papel e um adaptador compatível com a OpenAI (Groq, Ollama) | Proposto |
| [0026](0026-resposta-aberta-com-atribuicao-de-origem.md) | Resposta aberta para ensinar no modo multiagente, com a origem de cada afirmação marcada (`[n]` material da Fábrica, `[geral]` conhecimento do modelo); abstenção segue marcada no registro | Proposto |
| [0027](0027-ramos-principais-e-em-andamento.md) | Ramos principais e de integração sempre ingeridos; os demais, só os 5 mais recentes, com expurgo automático; altera em parte o 0017 | Aceito |
| [0028](0028-cadeia-de-modelos-por-papel.md) | Cadeia de modelos por papel no `.env`, acima do nível de esforço, com fallback só na sobrecarga (cada tentativa no teto) e nunca na avaliação; altera em parte o 0018 | Aceito |
| [0029](0029-credenciais-de-provedor-no-banco-cifradas.md) | Conexões com provedores de geração no SQLite, com a chave cifrada pela chave-mestra do `.env`; altera o RNF05 | Proposto |
| [0030](0030-km-no-lugar-da-kam.md) | Capacidade Knowledge Management (KM) do IT-CMF no lugar da KAM, com a correspondência entre os CBBs; os documentos vivos passaram ao KM em 2026-10-31, por decisão do humano | Proposto |
| [0031](0031-codex-apoio-desenvolvimento.md) | Codex como ferramenta adicional de apoio, sob o mesmo fluxo SDD; skills locais fora do Git | Proposto |
| [0032](0032-contextos-e-regras-de-projeto.md) | Núcleo em seis contextos com ordem fixa; regras de projeto R1 a R17 conferidas por 16 contratos do import-linter e por `tests/arquitetura/`, com catraca | Proposto |
| [0033](0033-implantacao-no-fabroku.md) | Implantação no Fabroku (Dokku) a partir da `main`, com volumes montados pelo admin e chaves nas variáveis do app; o Compose segue na máquina local; complementa o 0012 e desvia o RNF05 | Proposto |
| [0034](0034-conversa-compartilhada-por-link-interno.md) | Conversa compartilhada por link interno, só leitura e revogável, com a permissão do projeto conferida no núcleo e a continuação numa conversa própria; complementa o 0016 | Proposto |
| [0035](0035-juiz-ragas-llama-na-groq.md) | Juiz do RAGAS no `groq:openai/gpt-oss-120b` (o Llama 3.3 70B saiu da Groq; revisão de 2026-11-22), fora do mapa de papéis, com temperatura 0 e os prompts da versão fixada; plano B no `gemini-3.1-flash-lite`; complementa o 0004 | Proposto |

Os ADRs 0007 a 0012 correspondem às escolhas "Assumido, confirmar" da especificação.
