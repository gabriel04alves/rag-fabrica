# `app`

A interface Streamlit. Só chama casos de uso (RNF01), e o trabalho longo vai para a fila `jobs` (RF02).

| Arquivo | O que faz |
| --- | --- |
| `servidor.py` | Lançador: `uv run streamlit run src/rag_fabrica/app/servidor.py`, que entrega a configuração do login |
| `main.py` | Entrada, consentimento e navegação por papel (RF11) |
| `servicos.py` | Os casos de uso montados uma vez pela composição (`st.cache_resource`) |
| `sessao.py` | Quem está usando o app nesta execução |
| `components/` | Peças reutilizáveis do Streamlit: ícones, campos, navegação, tabela e estados da tela, e o selo "conhecimento geral" |
| `depurador.py` | Modo desenvolvedor: todo admin vê o rastro recolhido abaixo de cada resposta, ao vivo (SPEC-039) |
| `formatters/` | Entidades em linhas de tabela e rótulos de exibição, sem Streamlit |
| `menu_conversa.py` | Três pontos ao lado de cada conversa na barra lateral, que abrem o diálogo "Opções da conversa" com compartilhar e exportar (RF20) |
| `compartilhar.py` | Seção do diálogo que gera, copia e revoga o link só leitura (RF20) |
| `exportar.py` | Seção do diálogo que baixa a conversa em `.json`, com as fontes e sem o pseudônimo nem os votos (RF20) |
| `copiar.py` | Botão de copiar a resposta, um componente que roda só no navegador (SPEC-051) |
| `app_pages/` | As páginas: `chat.py`, `documento.py` (citação de documento), `compartilhada.py` (link de conversa compartilhada), `conta.py` e as de admin (`repositorios.py`, `sincronizacao.py`, `projetos.py`, `documentos.py`, `usuarios.py`, `modelos.py`, `resposta.py`, `painel.py`) |
| `.streamlit/config.toml` | Tema claro e escuro (SPEC-030) |

As convenções de tela estão em [`docs/arquitetura/interface.md`](../../../docs/arquitetura/interface.md).
