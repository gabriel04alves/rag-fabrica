"""Ícones por campo e o rótulo que os usa; o placeholder dos campos de escolha em português (SPEC-030, RNF06)."""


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


# O placeholder padrão dos campos de escolha vem em inglês (RNF06).
ESCOLHA = "Escolha uma opção"


ESCOLHAS = "Escolha uma ou mais opções"
