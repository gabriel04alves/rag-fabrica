"""Admin › Projetos: cria, renomeia, compõe, define o acesso e remove projetos (RF01, B3).

Remover um projeto só desfaz as associações; o índice dos repositórios e os
documentos ficam. O projeto se compõe de repositórios já indexados e de documentos
já enviados, escolhidos do mesmo jeito; a ingestão fica em Admin › Repositórios e o
envio, em Admin › Documentos (RF04, SPEC-055).
O projeto é aberto ou restrito aos membros que o admin escolhe (ADR-0016).
"""

import streamlit as st

from rag_fabrica.app import sessao
from rag_fabrica.app.components import (
    ESCOLHA, ESCOLHAS, ICONES, confirmar_remocao, estado_vazio, rotulo, tabela,
)
from rag_fabrica.app.servicos import servicos
from rag_fabrica.app.formatters import ROTULO_VISIBILIDADE, tabela_projetos
from rag_fabrica.dominio import (
    AcessoNegado,
    Papel,
    Projeto,
    Repositorio,
    Visibilidade,
    expostos,
)

casos = servicos()
usuario = sessao.usuario_atual()

st.title("Projetos")

try:
    # O admin vê todos os projetos; membro só faz sentido para quem não é admin.
    CONTAS = [c.email for c in casos.listar_usuarios(usuario) if c.ativo and c.papel is Papel.USUARIO]
except AcessoNegado as erro:
    st.error(str(erro), title="Acesso negado")
    st.stop()

st.caption(
    "Um projeto agrupa repositórios e documentos e define quem pode consultá-los no chat. "
    "Remover um projeto não tira nada do índice."
)

# A ação da página: criar, numa linha.
with st.form("novo_projeto", clear_on_submit=True, border=False):
    with st.container(horizontal=True, vertical_alignment="bottom"):
        nome = st.text_input(rotulo("nome", "Nome do projeto novo"), placeholder="Ex.: Fábrica Transparência")
        criar = st.form_submit_button("Criar projeto", icon=ICONES["criar"])
if criar:
    try:
        novo = casos.criar_projeto(usuario, nome)
    except ValueError as erro:
        st.error(str(erro), icon=ICONES["erro"])
    else:
        st.session_state.projeto = novo.id  # o cartão já abre no projeto novo
        st.toast(f"Projeto {novo.nome} criado.", icon=ICONES["feito"])

# Só o que está no índice: o chat não consulta o que nunca foi ingerido (SPEC-055).
indexados = [r.repositorio.nome_completo for r in casos.listar_repositorios()]

projetos = casos.listar_projetos(usuario)
if not projetos:
    estado_vazio("Sem projetos", "Nenhum projeto criado. Dê um nome ao primeiro no campo acima.")
    st.stop()

documentos = {e.documento.id: e.documento for e in casos.listar_documentos(usuario)}
st.dataframe(
    **tabela(tabela_projetos(projetos, list(documentos.values()))),
    alt="Projetos com o acesso e a quantidade de repositórios e de documentos",
)

por_id = {p.id: p for p in projetos}
if st.session_state.get("projeto") not in por_id:
    st.session_state.pop("projeto", None)  # removido ou de outra sessão: volta ao primeiro
projeto_id = st.selectbox(
    rotulo("projeto", "Projeto"), list(por_id), format_func=lambda i: por_id[i].nome, key="projeto", placeholder=ESCOLHA
)
projeto: Projeto = por_id[projeto_id]


# Os campos gravam ao mudar, sem botão "Salvar" (SPEC-030, R7). O callback roda antes do
# script: grava, avisa num toast e, na recusa, devolve o campo ao valor gravado.


def _falhou(chave: str, valor, erro: Exception) -> None:
    st.session_state[chave] = valor
    st.session_state[f"erro-{chave}"] = str(erro)


def _erro_do_campo(chave: str) -> None:
    """O erro fica logo abaixo do campo que o causou."""
    if mensagem := st.session_state.pop(f"erro-{chave}", None):
        st.error(mensagem, icon=ICONES["erro"])


def _renomear(projeto: Projeto) -> None:
    chave = f"nome-{projeto.id}"
    try:
        casos.renomear_projeto(usuario, projeto.id, st.session_state[chave])
    except ValueError as erro:
        _falhou(chave, projeto.nome, erro)
        return
    st.toast(f"Projeto renomeado para {st.session_state[chave].strip()}.", icon=ICONES["feito"])


def _salvar_repositorios(projeto: Projeto) -> None:
    escolhidos = st.session_state[f"repos-{projeto.id}"]
    casos.associar_repositorios(usuario, projeto.id, [Repositorio.de_nome_completo(n) for n in escolhidos])
    st.toast(f"Repositórios de {projeto.nome} salvos.", icon=ICONES["feito"])


def _salvar_documentos(projeto: Projeto, vinculados: list[int]) -> None:
    marcados = st.session_state[f"documentos-{projeto.id}"]
    if novos := [i for i in marcados if i not in vinculados]:
        casos.vincular_documento(usuario, projeto.id, novos)
    if fora := [i for i in vinculados if i not in marcados]:
        casos.desvincular_documento(usuario, projeto.id, fora)
    st.toast(f"Documentos de {projeto.nome} salvos.", icon=ICONES["feito"])


def _salvar_acesso(projeto: Projeto) -> None:
    estado = st.session_state
    chave = f"membros-{projeto.id}"
    try:
        casos.definir_acesso_projeto(usuario, projeto.id, estado[f"visibilidade-{projeto.id}"], estado[chave])
    except ValueError as erro:
        _falhou(chave, sorted(projeto.membros), erro)
        return
    st.toast(f"Acesso de {projeto.nome} salvo.", icon=ICONES["feito"])


def acesso_do_projeto(projeto: Projeto) -> None:
    st.segmented_control(
        rotulo("visibilidade", "Visibilidade"),
        list(Visibilidade),
        default=projeto.visibilidade,
        format_func=ROTULO_VISIBILIDADE.get,
        required=True,
        key=f"visibilidade-{projeto.id}",
        on_change=_salvar_acesso,
        args=(projeto,),
    )
    restrito = st.session_state[f"visibilidade-{projeto.id}"] is Visibilidade.RESTRITO
    # Sem `default=`: na recusa, o callback devolve o campo pelo estado.
    st.session_state.setdefault(f"membros-{projeto.id}", sorted(projeto.membros))
    st.multiselect(
        rotulo("membros", "Membros"),
        # Quem foi desativado continua listado enquanto for membro.
        sorted(set(CONTAS) | projeto.membros),
        disabled=not restrito,
        key=f"membros-{projeto.id}",
        placeholder=ESCOLHAS,
        help="Quem vê o projeto restrito. Num projeto aberto, a lista fica guardada sem efeito.",
        on_change=_salvar_acesso,
        args=(projeto,),
    )
    _erro_do_campo(f"membros-{projeto.id}")


atuais = [r.nome_completo for r in projeto.repositorios]
vinculados = [d.id for d in documentos.values() if projeto.id in d.projetos]

with st.container(border=True):
    st.subheader(projeto.nome, anchor=False)
    if projeto.visibilidade is Visibilidade.RESTRITO:
        n = len(projeto.membros)
        st.badge(f"Restrito · {n} {'membro' if n == 1 else 'membros'}", icon=ICONES["acesso"], color="orange")
    # A permissão é do projeto: pelo projeto aberto, o repositório fica à vista de todos.
    if comuns := expostos(projetos).get(projeto.id):
        st.warning(
            f"Também em projeto aberto, à vista de todos: {', '.join(r.nome_completo for r in comuns)}.",
            icon=":material/visibility:",
        )

    st.session_state.setdefault(f"nome-{projeto.id}", projeto.nome)
    st.text_input(
        rotulo("nome", "Nome"), key=f"nome-{projeto.id}", on_change=_renomear, args=(projeto,),
        help="Enter ou sair do campo grava o nome novo.",
    )
    _erro_do_campo(f"nome-{projeto.id}")

    st.multiselect(
        rotulo("repositorio", "Repositórios"),
        # O vinculado que saiu do índice fica no campo, para não ser desvinculado sem aviso.
        sorted(set(indexados) | set(atuais)),
        default=atuais,
        key=f"repos-{projeto.id}",
        placeholder=ESCOLHAS,
        help="Só os repositórios já no índice. Para ingerir um novo, use Admin › Repositórios.",
        on_change=_salvar_repositorios,
        args=(projeto,),
    )
    st.multiselect(
        rotulo("documento", "Documentos"),
        list(documentos),
        default=vinculados,
        format_func=lambda i: documentos[i].nome,
        key=f"documentos-{projeto.id}",
        placeholder=ESCOLHAS,
        help="Dos documentos já enviados. Para enviar um novo, use Configurações › Documentos.",
        on_change=_salvar_documentos,
        args=(projeto, vinculados),
    )

    with st.expander("Acesso", icon=ICONES["acesso"]):
        acesso_do_projeto(projeto)

    if confirmar_remocao(
        "projeto",
        projeto.nome,
        "Desfaz o projeto e os vínculos. Os repositórios e os documentos continuam no índice.",
        str(projeto.id),
    ):
        casos.remover_projeto(usuario, projeto.id)
        st.toast(f"Projeto {projeto.nome} removido.", icon=ICONES["feito"])
        st.rerun()
