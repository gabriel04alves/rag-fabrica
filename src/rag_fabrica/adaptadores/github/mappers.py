"""Conversão dos nós GraphQL em discussões e comentários com autoria pelo handle."""

from datetime import datetime
from typing import Any
from rag_fabrica.dominio import Comentario, Discussao, TipoFonte


def comentarios_do_pr(no: dict[str, Any]) -> int:
    revisao = sum(t["comments"]["totalCount"] for t in no["reviewThreads"]["nodes"])
    return no["comments"]["totalCount"] + revisao



def _data(texto: str) -> datetime:
    return datetime.fromisoformat(texto)



def _login(no: dict[str, Any]) -> str | None:
    """Login de quem escreveu; nulo se a conta foi apagada ou o bruto é anterior à SPEC-008."""
    return (no.get("author") or {}).get("login")



def _completa(*conexoes: dict[str, Any]) -> bool:
    return all(c["totalCount"] <= len(c["nodes"]) for c in conexoes)



def _comentarios(conexao: dict[str, Any], caminho: str | None = None) -> list[Comentario]:
    """Comentários com texto; uma revisão só de aprovação não tem o que dizer."""
    return [
        Comentario(no["body"], _data(no["createdAt"]), caminho, _login(no))
        for no in conexao["nodes"]
        if (no.get("body") or "").strip()
    ]



def _data_opcional(no: dict[str, Any], campo: str) -> datetime | None:
    """Nula se a discussão segue aberta ou o bruto é anterior à SPEC-025."""
    valor = no.get(campo)
    return _data(valor) if valor else None



def issue(no: dict[str, Any]) -> Discussao:
    return Discussao(
        tipo=TipoFonte.ISSUE,
        numero=no["number"],
        titulo=no["title"],
        corpo=no.get("body") or "",
        estado=no["state"].lower(),
        criada_em=_data(no["createdAt"]),
        comentarios=_comentarios(no["comments"]),
        completa=_completa(no["comments"]),
        autor=_login(no),
        fechada_em=_data_opcional(no, "closedAt"),
    )



def pr(no: dict[str, Any]) -> Discussao:
    threads = no["reviewThreads"]
    comentarios = _comentarios(no["comments"]) + _comentarios(no["reviews"])
    for thread in threads["nodes"]:
        comentarios += _comentarios(thread["comments"], thread["path"])
    return Discussao(
        tipo=TipoFonte.PR,
        numero=no["number"],
        titulo=no["title"],
        corpo=no.get("body") or "",
        estado="merged" if no.get("merged") else no["state"].lower(),
        criada_em=_data(no["createdAt"]),
        comentarios=sorted(comentarios, key=lambda c: c.criado_em),
        completa=_completa(
            no["comments"], no["reviews"], threads, *(t["comments"] for t in threads["nodes"])
        ),
        autor=_login(no),
        fechada_em=_data_opcional(no, "closedAt"),
        integrada_em=_data_opcional(no, "mergedAt"),
        # O bruto anterior à SPEC-043 não tem os ramos: o PR fica sem ramo.
        ramos=tuple(dict.fromkeys(r for r in (no.get("headRefName"), no.get("baseRefName")) if r)),
    )
