"""Chat com conversas salvas e escopo fixo por conversa (RF06, RF12, RF14, RF17, B3)."""

from datetime import datetime

import streamlit as st

from rag_fabrica.app import depurador, sessao
from rag_fabrica.app.copiar import copiar_resposta
from rag_fabrica.app.components import (
    ESCOLHA,
    ESCOLHAS,
    ICONES,
    com_selos,
    configuracoes,
    estado_vazio,
    falha,
    menu_da_conta,
    rotulo,
)
from rag_fabrica.app.servicos import servicos
from rag_fabrica.app.formatters import NOME_CLASSE, filtrar_conversas
from rag_fabrica.app.formatters import faixa_de_data
from rag_fabrica.composicao import FUSO, ModoLogin
from rag_fabrica.dominio import (
    TAMANHO_COMENTARIO,
    AcessoNegado,
    Feedback,
    Fonte,
    PapelMensagem,
    Resposta,
    Voto,
    separar_diagramas,
)

casos = servicos()
usuario = sessao.usuario_atual()

if "conversa_id" not in st.session_state:
    st.session_state.conversa_id = None  # None: o escopo ainda vai ser escolhido


def _origem(fonte: Fonte) -> str:
    # A organização é uma só: o nome do repositório basta e encurta o link.
    return fonte.repositorio.nome if fonte.repositorio else fonte.origem


def fontes_em_markdown(resposta: Resposta) -> str:
    # A autoria vem pelo handle do GitHub, nunca pelo nome do git (RF13, RNF04).
    linhas = [
        f"{n}. [{_origem(f)} · {f.rotulo()}]({f.permalink()}) · {NOME_CLASSE[f.classe]}"
        + (f" · por {', '.join(f.autores)}" if f.autores else "")
        for n, f in enumerate(resposta.fontes, start=1)
    ]
    return "\n".join(linhas)


def avaliar(consulta_id: int, voto: Voto | None, comentario: str) -> None:
    try:
        casos.avaliar_resposta(usuario, consulta_id, voto, comentario)
    except (ValueError, AcessoNegado) as erro:
        st.toast(str(erro), icon=ICONES["erro"])
        return
    st.toast("Avaliação registrada." if voto is not None else "Avaliação retirada.", icon=ICONES["feito"])


def votar(consulta_id: int, comentario: str) -> None:
    # Votar de novo troca o voto e mantém o comentário; desmarcar retira os dois (RF17).
    avaliar(consulta_id, st.session_state[f"feedback-{consulta_id}"], comentario)


def avaliacao(consulta_id: int, feedback: Feedback | None) -> None:
    """Voto e comentário opcional da resposta, ligados à consulta (RF17)."""
    with st.container(horizontal=True, vertical_alignment="center"):
        st.feedback(
            "thumbs",
            key=f"feedback-{consulta_id}",
            default=feedback.voto if feedback else None,
            on_change=votar,
            args=(consulta_id, feedback.comentario if feedback else ""),
        )
        if feedback is None:
            return
        with st.popover("Comentar", icon=":material/chat:", type="tertiary"):
            with st.form(f"comentario-{consulta_id}", border=False):
                comentario = st.text_area(
                    rotulo("comentario", "Comentário (opcional)"),
                    value=feedback.comentario,
                    max_chars=TAMANHO_COMENTARIO,
                    placeholder="O que faltou ou ajudou nesta resposta?",
                )
                if st.form_submit_button("Enviar", icon=":material/send:"):
                    avaliar(consulta_id, feedback.voto, comentario)
                    st.rerun()


def texto_com_diagramas(texto: str) -> None:
    """Texto em markdown e diagramas mermaid; o inválido aparece como código (RF07)."""
    for segmento in separar_diagramas(texto):
        if not segmento.diagrama:
            if segmento.texto.strip():
                st.markdown(com_selos(segmento.texto))
        elif segmento.valido:
            st.mermaid_chart(segmento.texto, alt="Diagrama da resposta")
        else:
            st.caption("O diagrama veio com erro de sintaxe; este é o código dele.")
            st.code(segmento.texto, language="text")


# Ícones no tom do tema, no lugar do vermelho e do laranja padrão (SPEC-030).
AVATAR = {PapelMensagem.USUARIO.value: ":material/person:", PapelMensagem.ASSISTENTE.value: ":material/smart_toy:"}


def mostrar(
    papel: str, texto: str, resposta: Resposta | None = None, feedback: Feedback | None = None,
    *, chave: str = "mensagem",
) -> None:
    with st.chat_message(papel, avatar=AVATAR[papel]):
        if resposta and resposta.abstencao:
            # A abstenção não é resposta: aviso próprio, sem fontes (RF14).
            # No modo multiagente, ela pode ensinar o conceito geral, com o selo (ADR-0026).
            st.info(com_selos(texto), icon=":material/search_off:")
        else:
            texto_com_diagramas(texto)
            if resposta and resposta.fontes:
                # Recolhidas, sem pesar mais que a resposta; os links seguem clicáveis (RF12, SPEC-030).
                with st.expander(f"Fontes ({len(resposta.fontes)})", icon=":material/link:"):
                    if not resposta.fontes_citadas:
                        st.caption("O modelo não citou trechos; estas são as fontes consultadas.")
                    st.markdown(fontes_em_markdown(resposta))
        # A abstenção também se avalia; as respostas de antes da SPEC-018 não têm consulta.
        if papel == PapelMensagem.ASSISTENTE.value:
            esquerda, direita = st.columns([1, 1], vertical_alignment="center")
            with esquerda:
                if resposta and resposta.consulta_id is not None:
                    avaliacao(resposta.consulta_id, feedback)
            with direita:
                with st.container(horizontal=True, horizontal_alignment="right"):
                    copiar_resposta(texto, key=f"copiar-{chave}")
        if resposta and resposta.consulta_id is not None:
            # O rastro desta sessão, recolhido logo abaixo da resposta, só para admin (SPEC-039).
            if usuario.e_admin and (rastro := depurador.rastro(resposta.consulta_id)):
                depurador.painel(rastro)


def abrir(conversa_id: int | None) -> None:
    st.session_state.conversa_id = conversa_id


def perguntar(conversa_id: int, pergunta: str) -> None:
    """Responde e recarrega a página, que redesenha o histórico a partir do banco.

    No modo desenvolvedor, o depurador mostra cada passo, recolhido, enquanto a resposta é feita.
    """
    try:
        if usuario.e_admin:
            assistente = PapelMensagem.ASSISTENTE.value
            with principal, st.chat_message(assistente, avatar=AVATAR[assistente]):
                depurador.ao_vivo(
                    lambda observador: casos.perguntar(usuario, conversa_id, pergunta, observador=observador),
                    pergunta,
                )
        else:
            with st.spinner("Buscando nas fontes e escrevendo a resposta..."):
                casos.perguntar(usuario, conversa_id, pergunta)
    except (ValueError, AcessoNegado) as erro:
        # Recusa do núcleo, como índice de outro embedder: a mensagem orienta.
        st.error(str(erro), icon=ICONES["erro"])
        st.stop()
    except Exception:
        # A falha já ficou em `consultas` (SPEC-006); a tela não mostra a exceção (RF18).
        st.error(falha("responder"), icon=ICONES["erro"])
        st.stop()
    st.rerun()


def _pequeno(texto: str) -> str:
    """Texto menor na barra lateral; os colchetes da pergunta não fecham a diretiva."""
    return ":small[" + texto.replace("[", "\\[").replace("]", "\\]") + "]"


def lista_de_conversas() -> None:
    """As conversas, da mais recente, sob o cabeçalho da data, com a busca por título e projeto."""
    # A lupa fica dentro do campo (`type="search"`); o rótulo segue para leitores de tela.
    termo = st.text_input(
        "Buscar conversa", key="busca-conversas", type="search", placeholder="Buscar por título ou projeto",
        label_visibility="collapsed",
    )
    todas = casos.listar_conversas(usuario)
    conversas = filtrar_conversas(todas, termo)
    if not conversas:
        st.caption("Nenhuma conversa com esse termo." if todas else "As suas conversas aparecem aqui.")
        return
    agora, faixa = datetime.now(FUSO), None
    # Com rolagem própria, para a conta no fim da barra ficar à vista; o admin tem as
    # Configurações recolhidas em cima e uma lista um pouco mais baixa (SPEC-030, SPEC-050).
    lista = st.container(height=360 if usuario.e_admin else 420, border=False)
    for conversa in conversas:
        if (atual := faixa_de_data(conversa.criada_em, agora)) != faixa:
            faixa = atual
            lista.caption(faixa)
        # Uma linha por conversa, alinhada à esquerda; o título longo termina em reticências.
        lista.button(
            _pequeno(conversa.titulo),
            key=f"conversa-{conversa.id}",
            # O título inteiro na dica: o rótulo pode terminar em reticências.
            help=f"{conversa.titulo}  \n{conversa.projeto} · aberta em {conversa.criada_em.astimezone(FUSO):%d/%m/%Y %H:%M}",
            on_click=abrir,
            args=(conversa.id,),
            width="content",
            wrap=False,
            type="tertiary" if conversa.id != st.session_state.conversa_id else "secondary",
        )


# A caixa fica desligada enquanto a resposta é gerada: sem pergunta dupla.
PERGUNTA = {"placeholder": "Pergunte sobre o projeto", "submit_mode": "disable"}
FIXO = "O escopo fica fixo na conversa; para trocá-lo, abra uma conversa nova."

conversa = None
if st.session_state.conversa_id is not None:
    try:
        conversa, mensagens = casos.abrir_conversa(usuario, st.session_state.conversa_id)
    except (ValueError, AcessoNegado) as erro:
        st.session_state.conversa_id = None
        st.error(str(erro), icon=ICONES["erro"])

# A barra lateral, como nas interfaces de chat conhecidas: Configurações, nova conversa, busca,
# conversas e, no fim, a conta (SPEC-030). Fica antes de qualquer `st.stop()`.
with st.sidebar:
    if usuario.e_admin:
        configuracoes(aberta=False)
        st.divider()  # separa Configurações do chat
    st.button(
        "Nova conversa",
        icon=":material/add_comment:",
        on_click=abrir,
        args=(None,),
        width="stretch",
        type="primary" if conversa is None else "secondary",
    )
    lista_de_conversas()
    menu_da_conta(sessao.nome_atual(), casos.modo_login is ModoLogin.GOOGLE)

principal = st.container()

if conversa is not None:
    with principal:
        st.title(conversa.titulo)
        # O escopo é fixo: para trocar, abre-se outra conversa (B3).
        st.caption(
            f":material/folder: {conversa.projeto} · "
            + ", ".join(r.nome_completo for r in conversa.repositorios)
        )
        votos = casos.feedback_da_conversa(usuario, conversa.id)
        for posicao, mensagem in enumerate(mensagens):
            consulta_id = mensagem.resposta.consulta_id if mensagem.resposta else None
            mostrar(
                mensagem.papel.value, mensagem.texto, mensagem.resposta, votos.get(consulta_id),
                chave=f"{conversa.id}-{posicao}",
            )
    # Fora das colunas, a caixa fica presa ao pé da página.
    if pergunta := st.chat_input(**PERGUNTA):
        with principal:
            mostrar(PapelMensagem.USUARIO.value, pergunta)
        perguntar(conversa.id, pergunta)
    st.stop()

with principal:
    st.title("Nova conversa")

    projetos = {p.nome: p for p in casos.listar_projetos(usuario)}
    if not projetos:
        if usuario.e_admin:
            estado_vazio(
                "Sem projetos",
                "Nenhum projeto criado. Crie um projeto e escolha os repositórios dele.",
                "app_pages/projetos.py",
                "Configurações › Projetos",
            )
        else:
            estado_vazio("Sem projetos", "Nenhum projeto está liberado para você. Peça acesso a um admin.")
        st.stop()

    projeto = projetos[st.selectbox(rotulo("projeto", "Projeto"), list(projetos), placeholder=ESCOLHA)]
    por_nome = {r.repositorio.nome_completo: r for r in casos.escopo_do_projeto(usuario, projeto)}
    if not por_nome:
        if usuario.e_admin:
            estado_vazio(
                "Projeto sem índice",
                "Nenhum repositório deste projeto está no índice. Peça a ingestão em Configurações › Repositórios.",
                "app_pages/repositorios.py",
                "Configurações › Repositórios",
            )
        else:
            estado_vazio(
                "Projeto sem índice",
                "Nenhum repositório deste projeto está no índice ainda. Peça a um admin para ingeri-los.",
            )
        st.stop()

    escolhidos = st.multiselect(
        rotulo("repositorio", "Repositórios"), list(por_nome), default=list(por_nome), key=f"escopo-{projeto.id}",
        placeholder=ESCOLHAS,
    )
    st.caption(FIXO)
    if escolhidos:
        st.caption(
            ":material/lightbulb: Pergunte onde algo está, como fazer, por que foi decidido assim ou quem "
            "trabalhou nisso. A resposta cita as fontes; sem evidência, o assistente avisa que não encontrou."
        )
    else:
        st.caption(":material/info: Escolha ao menos um repositório para perguntar.")

if pergunta := st.chat_input(**PERGUNTA, disabled=not escolhidos):
    with principal:
        mostrar(PapelMensagem.USUARIO.value, pergunta)
        try:
            nova = casos.iniciar_conversa(
                usuario, projeto.id, [por_nome[n].repositorio for n in escolhidos], pergunta
            )
        except ValueError as erro:
            st.error(str(erro), icon=ICONES["erro"])
            st.stop()
    st.session_state.conversa_id = nova.id
    perguntar(nova.id, pergunta)
