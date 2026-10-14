# Requisitos não funcionais

São dez, cada um com um jeito objetivo de verificar.

Fonte: [especificação de 2026-10-04](../contexto/2026-10-04-especificacao-artefato-rag.md).

| ID | Requisito | Como verificar |
| --- | --- | --- |
| RNF01 | Interface e CLIs só chamam casos de uso; SDK externo só nos adaptadores | O import-linter falha o build se a regra quebrar |
| RNF02 | Nenhuma falha silenciosa na ingestão | Toda execução registra status, contagens e erros em `jobs` |
| RNF03 | Reprodutibilidade | Cada consulta e cada rodada registram modelo, versão do perfil e SHAs |
| RNF04 | Privacidade (LGPD) | Log com id pseudônimo, autoria por handle e consentimento se houver bolsistas |
| RNF05 | Credenciais protegidas | Token do GitHub somente leitura; chaves só no `.env` |
| RNF06 | Respostas em português, mesmo com código e issues em inglês | Regra no prompt, conferida nas respostas do golden |
| RNF07 | Roda localmente via Docker Compose | Sobe numa máquina limpa com um comando |
| RNF08 | Python 3.13 e Streamlit 1.59 ou superior, fixados no lock | Na primeira entrega, todas as bibliotecas críticas importam |
| RNF09 | Latência medida por consulta | Meta definida depois da fatia vertical, medida em `consultas` |
| RNF10 | Com bolsistas, hospedagem com HTTPS | O login com Google funciona no endereço público, que exige HTTPS |
