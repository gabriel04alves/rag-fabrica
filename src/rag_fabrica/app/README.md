# `app`

A interface Streamlit. Só chama casos de uso (RNF01), e o trabalho longo vai para a fila `jobs` (RF02).

| Arquivo | O que faz |
| --- | --- |
| `servidor.py` | Lançador: `uv run streamlit run src/rag_fabrica/app/servidor.py`, que entrega a configuração do login |
| `main.py` | Entrada, consentimento e navegação por papel (RF11) |
| `servicos.py` | Os casos de uso montados uma vez pela composição (`st.cache_resource`) |
| `sessao.py` | Quem está usando o app nesta execução |
| `interface.py` | Peças comuns: ícones, estado vazio, Configurações, menu da conta e o selo "conhecimento geral" |
| `depurador.py` | Modo desenvolvedor: todo admin vê o rastro recolhido abaixo de cada resposta, ao vivo (SPEC-039) |
| `tabelas.py` | Entidades em linhas de tabela, sem Streamlit |
| `copiar.py` | Botão de copiar a resposta, um componente que roda só no navegador (SPEC-051) |
| `app_pages/` | As páginas: `chat.py`, `documento.py` (citação de documento), `conta.py` e as de admin (`repositorios.py`, `sincronizacao.py`, `projetos.py`, `documentos.py`, `usuarios.py`, `modelos.py`, `resposta.py`, `painel.py`) |
| `.streamlit/config.toml` | Tema claro e escuro (SPEC-030) |

As convenções de tela estão em [`docs/arquitetura/interface.md`](../../../docs/arquitetura/interface.md).
