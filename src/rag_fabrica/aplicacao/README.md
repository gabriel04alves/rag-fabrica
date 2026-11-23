# `aplicacao`

Os casos de uso. Só usam `dominio` e `portas`; quem monta as dependências é a composição. A pasta tem os mesmos sete contextos do domínio (SPEC-034, R16); o contexto diz que capacidade do sistema o módulo atende.

| Módulo ou contexto | Responsabilidade |
| --- | --- |
| `acesso.py` | `exigir_admin`, `exigir_permissao` e `conversa_da_pessoa`, chamados em cada caso de uso (RF11, ADR-0016). Transversal. |
| `segredos.py` | Máscara e conferência de segredos (RF18). Transversal. |
| [`ingestao/`](ingestao/README.md) | Do repositório e do documento ao índice: só o worker os executa (RF02). |
| [`resposta/`](resposta/README.md) | Da pergunta à resposta registrada: o `Responder`, o modo simples e o multiagente. |
| [`chat/`](chat/README.md) | A conversa do usuário: `Perguntar` e o feedback. |
| [`gestao/`](gestao/README.md) | O que o admin opera: repositórios, projetos, inventário, jobs, sincronização, documentos e painel. |
| [`contas/`](contas/README.md) | Entrada, consentimento e usuários. |
| [`perfil/`](perfil/README.md) | Perfil versionado e mapa de modelos por papel. |
| [`avaliacao/`](avaliacao/README.md) | Golden, rodada pelo mesmo `Responder`, métricas e relatórios (RF19, SPEC-057). Só lê o índice. |

A ordem entre os contextos é conferida pelo import-linter: `chat` e `avaliacao` importam dos demais; `resposta`, `ingestao`, `gestao`, `contas` e `perfil` são independentes entre si. A flag `MODO_MULTIAGENTE` escolhe a estratégia dentro do `Responder`. O `observador`, opcional, é o modo desenvolvedor e só aceita admin.
