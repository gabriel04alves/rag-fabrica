# `app/formatters`

Entidades em linhas de tabela e rótulos de exibição, **sem Streamlit** (RNF06, SPEC-030). Os valores crus do domínio (`codigo`, `concluido`, `publico`) ganham aqui o rótulo da tela, com acento. A API raiz reexporta o que as páginas usam.

| Módulo | Responsabilidade |
| --- | --- |
| `rotulos.py` | Rótulos de papel, visibilidade, classe (com o código da tese), etapa da resposta e status do job. |
| `jobs.py` | Pedidos ao worker e sincronizações em linhas; o erro do worker em uma linha; a duração do job em texto; a CPU do worker contra as threads. |
| `repositorios.py` | A organização, a situação no índice e os ramos de cada repositório. |
| `documentos.py` | Os documentos enviados, sem o texto (RF18), e a situação de cada um. |
| `projetos.py` | O resumo de cada projeto: acesso, repositórios e documentos. |
| `painel.py` | As séries do painel de uso e as consultas sem resposta, sem o texto da pergunta (RNF04). |
| `usuarios.py` | Os usuários e o consentimento em texto. |
| `provedores.py` | Os provedores de geração: a variável da chave e se ela existe, nunca o valor (RNF05). |
| `conversas.py` | O filtro das conversas por título e projeto, sem acento, a faixa de data da barra lateral, o link compartilhado e a conversa em JSON, sem o pseudônimo nem os votos (RF20). |
