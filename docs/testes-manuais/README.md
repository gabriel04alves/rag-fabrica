# Testes manuais pendentes

Passos manuais de critérios de "Pronto quando" que ficaram para depois, por decisão do humano, em funcionalidades não críticas. A verificação automática da entrega passou; o que falta é conferir à mão com o sistema real.

Um arquivo por spec, com os passos, o que conferir e o resultado. Ao executar, preencha o resultado no arquivo, marque o critério na spec (em `finalizadas/`, se já tiver fechado) e mova a linha abaixo para "Feitos".

## Pendentes

| Spec | Passo | Registrado em | Arquivo |
| --- | --- | --- | --- |
| SPEC-014 | Login com Google e HTTPS no endereço público (RNF10), quando houver servidor | 2026-10-20 | [014-acesso-bolsistas.md](014-acesso-bolsistas.md) |
| SPEC-029 | Barra de progresso na página com o worker real | 2026-10-20 | [029-progresso-indexacao.md](029-progresso-indexacao.md) |
| SPEC-029 | Progresso do `rag-worker ingerir` no terminal | 2026-10-20 | [029-progresso-indexacao.md](029-progresso-indexacao.md) |
| SPEC-008 | "Quem trabalhou em X?" confere com o `git log` | 2026-10-20 | [008-autoria.md](008-autoria.md) |
| SPEC-039 | Modo multiagente no app com modelos gratuitos: seis perguntas, registro e impressão do humano | 2026-10-25 | [039-modo-multiagente.md](039-modo-multiagente.md) |
| SPEC-043 | Ramos no índice: estimativa, reindexação, página de repositórios e quatro perguntas nos dois modos | pendente | [043-ramos.md](043-ramos.md) |
| SPEC-015 | Commit novo aparece no índice depois do "Sincronizar agora", com só os chunks novos | 2026-10-30 | [015-sincronizacao.md](015-sincronizacao.md) |

## Feitos

| Spec | Passo | Executado em | Resultado |
| --- | --- | --- | --- |
| SPEC-049 | Worker morto por falta de memória: job em erro e app de pé | 2026-10-31 | Passou ([049-capacidade.md](049-capacidade.md)) |
| SPEC-016 | Envio real, indexação pelo worker e citação com nome e página no chat | 2026-10-21 | Passou ([016-documentos-upload.md](016-documentos-upload.md)) |
| SPEC-016 | Vários arquivos, versão nova citada no chat e remoção | 2026-10-21 | Passou ([016-documentos-upload.md](016-documentos-upload.md)) |
