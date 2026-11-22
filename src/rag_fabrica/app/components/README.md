# `app/components`

As peças reutilizáveis do Streamlit, as mesmas em todas as telas (SPEC-030). Aqui não há regra de negócio: quem confere papel, permissão e dado é o núcleo (RNF01). A API raiz reexporta tudo o que as páginas usam; as convenções de tela estão em [`docs/arquitetura/interface.md`](../../../../docs/arquitetura/interface.md).

| Módulo | Responsabilidade |
| --- | --- |
| `icones.py` | `ICONES`, o ícone de cada ação, e o selo "conhecimento geral" que troca a marca `[geral]` (ADR-0026). |
| `campos.py` | `CAMPOS`, o ícone de cada campo, `rotulo` e o placeholder dos campos de escolha em português (RNF06). |
| `navegacao.py` | As páginas de admin, `configuracoes` e `menu_da_conta` na barra lateral. |
| `tabela.py` | `tabela`: os argumentos do `st.dataframe` com "—" no vazio e datas no fuso da Fábrica; as cores da situação no índice. |
| `mensagens.py` | `corpo_da_mensagem`: texto com mermaid, abstenção e fontes recolhidas, no chat e na conversa compartilhada (RF20). |
| `estados.py` | `falha`, `estado_vazio`, `confirmar_remocao` e `aviso_modo_local`. |

Como `tabela` é também o nome da função, `components.tabela` é a função, e não o módulo.
