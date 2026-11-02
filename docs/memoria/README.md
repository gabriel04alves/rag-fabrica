# Memória de trabalho

Memória compartilhada entre sessões do agente (Claude Code). O agente lê no início da sessão e atualiza no fim; o humano revisa.

| Arquivo | Para quê | Quando atualizar |
| --- | --- | --- |
| [`conceitos.md`](conceitos.md) | Guia canônico de conceitos do TCC: IT-CMF, KAM e KM, relação de cada CBB com o artefato, taxonomia, condições de avaliação e convenções de escrita. Prevalece sobre os demais documentos, exceto no que marca como aberto | Só por decisão do Gabriel; o agente aponta erros, não reescreve |
| [`estado.md`](estado.md) | Onde o projeto está, o que está em andamento e o próximo passo | Ao fim de toda sessão que mudou algo |
| [`pendencias.md`](pendencias.md) | Decisões abertas e perguntas para o humano ou o orientador | Ao abrir ou fechar uma decisão |
| [`aprendizados.md`](aprendizados.md) | Armadilhas, comportamentos inesperados de bibliotecas e APIs, convenções descobertas | Ao descobrir algo que custaria tempo de novo |
| [`glossario.md`](glossario.md) | Termos do domínio e siglas do projeto | Ao usar um termo novo |

## Regras

- Escreva fatos curtos e datados (`AAAA-MM-DD`), não narrativas de sessão.
- Não duplique o que está em ADR, spec ou código; aponte para lá.
- Apague ou corrija o que ficou falso. Memória desatualizada é pior que nenhuma.
- Nunca grave segredos, tokens, e-mails ou dados pessoais aqui.
