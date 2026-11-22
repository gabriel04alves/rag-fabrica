"""Conversas: o filtro por título e projeto, sem acento e sem caixa, a faixa de data da barra lateral (SPEC-030)
e o endereço do link compartilhado (RF20)."""

import unicodedata
from datetime import datetime
from urllib.parse import urlsplit

from rag_fabrica.dominio import Conversa


def filtrar_conversas(conversas: list[Conversa], termo: str) -> list[Conversa]:
    """As conversas cujo título ou projeto contém o termo, sem acento e sem caixa."""
    busca = _sem_acento(termo.strip())
    return [c for c in conversas if busca in _sem_acento(f"{c.titulo} {c.projeto}")]


def faixa_de_data(quando: datetime, agora: datetime) -> str:
    """O cabeçalho da conversa na barra lateral, pelo dia no fuso de `agora` (SPEC-030)."""
    dias = (agora.date() - quando.astimezone(agora.tzinfo).date()).days
    if dias <= 0:
        return "Hoje"
    if dias == 1:
        return "Ontem"
    return "Últimos 7 dias" if dias <= 7 else "Mais antigas"


ROTA_COMPARTILHADA = "compartilhada"  # a página fora do menu que abre o link (RF20)


def link_da_conversa(url: str | None, token: str) -> str:
    """O link da conversa compartilhada na origem da URL que o navegador vê; sem ela, o caminho."""
    partes = urlsplit(url or "")
    origem = f"{partes.scheme}://{partes.netloc}" if partes.scheme and partes.netloc else ""
    return f"{origem}/{ROTA_COMPARTILHADA}?t={token}"


def _sem_acento(texto: str) -> str:
    decomposto = unicodedata.normalize("NFKD", texto.casefold())
    return "".join(c for c in decomposto if not unicodedata.combining(c))
