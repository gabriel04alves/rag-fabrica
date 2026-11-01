# `portas`

O que o núcleo espera do mundo externo (ADR-0005). Cada porta é um `Protocol`: os adaptadores a implementam, e os testes usam fakes em memória (`tests/fakes.py`).

| Grupo | Portas |
| --- | --- |
| Ingestão | `Coletor` (git), `Historico`, `Organizacao`, `Rastreador` (issues e PRs), `Identidades` (handles) |
| Busca e geração | `Embedder`, `IndiceVetorial`, `Gerador`, `ProvedoresGeracao` (o gerador de cada `provedor:modelo` do mapa do perfil, com `ModeloEscolhido`) |
| Depuração | `Observador`: recebe os passos de uma pergunta no modo desenvolvedor, de várias threads |
| Dados | `Catalogo`, `Fila`, `Agenda` (a agenda da sincronização), `Conversas`, `Feedbacks`, `Perfis`, `Usuarios`, `Documentos`, `ArmazemDocumentos`, `Extrator` |
| Utilidades | `Pseudonimizador` (RNF04), `Relogio` |

Nenhuma porta conhece nome de modelo ou de provedor (ADR-0021).
