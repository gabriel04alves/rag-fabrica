"""Peças que se repetem nas telas: ícones, estado vazio, falha e remoção (SPEC-030).

As convenções que elas seguem estão em `docs/arquitetura/interface.md`. Aqui não
há regra de negócio: quem confere papel, permissão e dado é o núcleo (RNF01).
"""

import re
from collections.abc import Callable

import streamlit as st

from rag_fabrica.app import depurador
from rag_fabrica.composicao import FUSO

# Material Symbols por ação; o mesmo ícone para a mesma ação em todas as telas.
ICONES = {
    "criar": ":material/add:",
    "salvar": ":material/save:",
    "renomear": ":material/edit:",
    "remover": ":material/delete:",
    "sincronizar": ":material/sync:",
    "reindexar": ":material/refresh:",
    "pausar": ":material/pause:",
    "retomar": ":material/play_arrow:",
    "enviar": ":material/upload_file:",
    "baixar": ":material/download:",
    "ingerir": ":material/upload:",
    "vincular": ":material/link:",
    "acesso": ":material/lock:",
    "feito": ":material/check:",
    "na_fila": ":material/schedule:",
    "erro": ":material/error:",
    "vazio": ":material/inbox:",
    "ir": ":material/arrow_forward:",
}

# A marca de conhecimento do modelo vira um selo, diferente das citações, que são
# números com link: não é fonte da Fábrica (ADR-0026, SPEC-039).
SELO_GERAL = ":gray-badge[:material/school: conhecimento geral]"
_MARCA_GERAL = re.compile(r"\[geral\]", re.IGNORECASE)


def com_selos(texto: str) -> str:
    return _MARCA_GERAL.sub(SELO_GERAL, texto)


# Material Symbols por campo, no começo do rótulo: dizem do que o campo trata (SPEC-030, R8).
CAMPOS = {
    "projeto": ":material/folder:",
    "repositorio": ":material/database:",
    "documento": ":material/description:",
    "parte": ":material/bookmark:",
    "nome": ":material/badge:",
    "membros": ":material/group:",
    "visibilidade": ":material/visibility:",
    "email": ":material/mail:",
    "papel": ":material/shield_person:",
    "ativo": ":material/toggle_on:",
    "conta": ":material/account_circle:",
    "classe": ":material/category:",
    "arquivos": ":material/attach_file:",
    "descricao": ":material/notes:",
    "comentario": ":material/chat:",
    "periodo": ":material/date_range:",
    "confirmar": ":material/warning:",
    "termo": ":material/policy:",
    "modelo": ":material/psychology:",
    "temperatura": ":material/thermostat:",
    "frequencia": ":material/event_repeat:",
    "top_k": ":material/format_list_numbered:",
    "limiar": ":material/straighten:",
    "politica": ":material/gavel:",
}


def rotulo(campo: str, texto: str) -> str:
    """O rótulo visível do campo com o ícone dele; o texto continua sendo o nome do campo."""
    return f"{CAMPOS[campo]} {texto}"


# As páginas de admin, no menu "Configurações", na ordem do caminho do admin (SPEC-030).
PAGINAS_ADMIN = [
    ("app_pages/repositorios.py", "Repositórios", ":material/database:"),
    ("app_pages/sincronizacao.py", "Sincronização", ":material/event_repeat:"),
    ("app_pages/projetos.py", "Projetos", ":material/folder:"),
    ("app_pages/documentos.py", "Documentos", ":material/description:"),
    ("app_pages/usuarios.py", "Usuários", ":material/group:"),
    ("app_pages/modelos.py", "Modelos", ":material/psychology:"),
    ("app_pages/resposta.py", "Resposta", ":material/tune:"),
    ("app_pages/painel.py", "Painel", ":material/monitoring:"),
]
CHAT = "app_pages/chat.py"
PERFIL = "app_pages/conta.py"

# O placeholder padrão dos campos de escolha vem em inglês (RNF06).
ESCOLHA = "Escolha uma opção"
ESCOLHAS = "Escolha uma ou mais opções"


def colunas_de_data(*nomes: str) -> dict:
    """Datas em dd/mm/aaaa hh:mm, no fuso da Fábrica, em vez de UTC com o deslocamento."""
    return {n: st.column_config.DatetimeColumn(format="DD/MM/YYYY HH:mm", timezone=str(FUSO)) for n in nomes}


VAZIO = "—"


def tabela(linhas: list[dict], *datas: str) -> dict:
    """Os argumentos do `st.dataframe`: sem índice, com "—" no vazio e as datas no fuso da Fábrica.

    O `st.dataframe` mostra "None" no vazio, em inglês, e não tem opção para outro texto
    (SPEC-030, R11). A coluna de data sem vazio segue tipada, com a ordenação de data; a que
    tem vazio vira texto já formatado.
    """
    colunas = {c for linha in linhas for c in linha}
    com_vazio = {c for c in colunas if any(l.get(c) is None for l in linhas)}
    # Número com vazio vira texto de propósito, alinhado à direita como número.
    numeros = {
        c for c in com_vazio - set(datas)
        if any(isinstance(l.get(c), int | float) and not isinstance(l.get(c), bool) for l in linhas)
    }

    def celula(coluna: str, valor):
        if valor is None:
            return VAZIO
        if coluna in datas and coluna in com_vazio:
            return f"{valor.astimezone(FUSO):%d/%m/%Y %H:%M}"
        return str(valor) if coluna in numeros else valor

    config = colunas_de_data(*(c for c in datas if c not in com_vazio))
    config |= {c: st.column_config.TextColumn(alignment="right") for c in numeros}
    return {
        "data": [{c: celula(c, v) for c, v in linha.items()} for linha in linhas],
        "hide_index": True,
        "column_config": config,
    }


# Cor da linha pela situação no índice (SPEC-049). Fundo translúcido: lê bem no tema claro e no escuro,
# e a coluna Situação repete o sinal em texto (a cor nunca é o único sinal).
COR_NO_INDICE = "background-color: rgba(33, 195, 84, 0.16)"
COR_DISPONIVEL = "background-color: rgba(255, 189, 69, 0.22)"
COR_FORA = "background-color: rgba(128, 132, 149, 0.16)"
DISPONIVEL = "disponível para ingerir"
FORA_DO_INDICE = "fora do índice"


def cor_da_situacao(situacao: str) -> str:
    if situacao == DISPONIVEL:
        return COR_DISPONIVEL
    if situacao == FORA_DO_INDICE:
        return COR_FORA
    return COR_NO_INDICE


def colorir_situacao(argumentos: dict) -> dict:
    """Os argumentos de `tabela` com cada linha na cor da coluna Situação."""
    import pandas as pd

    quadro = pd.DataFrame(argumentos["data"])
    if quadro.empty or "Situação" not in quadro:
        return argumentos
    estilo = quadro.style.apply(lambda linha: [cor_da_situacao(linha["Situação"])] * len(linha), axis=1)
    return argumentos | {"data": estilo}


def falha(acao: str) -> str:
    """A falha inesperada, sem o nome nem o texto da exceção (RF18, RNF06)."""
    return f"Não consegui {acao} agora. Tente de novo em instantes; se continuar, avise um admin."


def estado_vazio(titulo: str, texto: str, pagina: str | None = None, destino: str | None = None) -> None:
    """O que falta e o que fazer; com `pagina`, o link para onde se resolve.

    Só passe `pagina` quando quem vê pode abri-la: uma página de admin não
    existe na navegação de quem não é admin.
    """
    st.info(texto, title=titulo, icon=ICONES["vazio"])
    if pagina:
        st.page_link(pagina, label=f"Ir para {destino}", icon=ICONES["ir"])


def confirmar_remocao(
    objeto: str,
    nome: str,
    efeito: str,
    chave: str,
    *,
    bloqueado: bool = False,
    on_click: Callable | None = None,
    args: tuple = (),
) -> bool:
    """A remoção no fim do cartão: o efeito, a confirmação e o botão, recolhidos."""
    with st.expander(f"Remover {objeto}", icon=ICONES["remover"]):
        st.caption(efeito)
        confirmado = st.checkbox(rotulo("confirmar", f"Confirmo a remoção de {nome}"), key=f"confirmar-{chave}")
        return st.button(
            f"Remover {objeto}",
            icon=ICONES["remover"],
            key=f"remover-{chave}",
            disabled=bloqueado or not confirmado,
            on_click=on_click,
            args=args,
        )


def aviso_modo_local() -> None:
    """Legenda leve no topo de cada página, no lugar de um aviso amarelo."""
    st.caption(
        ":orange-badge[:material/lock_open: Modo local] "
        "Sem login: todo acesso entra como o admin local. Use só nesta máquina."
    )


def configuracoes(aberta: bool) -> None:
    """As páginas de gestão na barra lateral, só para admin (SPEC-030, R15).

    No chat, a seção fica recolhida numa linha, para as conversas e a conta caberem
    na tela; fora dele, é a navegação e vem aberta (SPEC-050). O `st.page_link` da
    página aberta já sai destacado: a barra mostra onde se está.
    """
    with st.expander("Configurações", icon=":material/settings:", expanded=aberta):
        for caminho, titulo, icone in PAGINAS_ADMIN:
            st.page_link(caminho, label=titulo, icon=icone)
        depurador.interruptor()  # o modo desenvolvedor, para a sessão (SPEC-039)


def menu_da_conta(nome: str, pode_sair: bool) -> None:
    """O fim da barra lateral, como nas interfaces de chat conhecidas: o perfil e a saída (SPEC-030).

    Quem chama desenha antes de qualquer `st.stop()`, que descartaria o que viesse depois.
    """
    st.divider()
    opcoes = {"Perfil": ":material/account_circle:"} | ({"Sair": ":material/logout:"} if pode_sair else {})
    escolha = st.menu_button(
        nome, list(opcoes), key="menu-conta", icon=":material/account_circle:",
        type="tertiary", format_func=lambda o: f"{opcoes[o]} {o}",
    )
    if escolha == "Perfil":
        st.switch_page(PERFIL)
    elif escolha == "Sair":
        st.logout()
