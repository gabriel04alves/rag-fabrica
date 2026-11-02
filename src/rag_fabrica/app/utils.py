"""Funções genéricas da interface, sem domínio: duração, faixa de data e texto sem acento."""

import unicodedata
from datetime import datetime, timedelta


def duracao(valor: timedelta) -> str:
    """Uma duração curta para o painel de ingestão: segundos, minutos ou horas."""
    segundos = max(int(valor.total_seconds()), 0)
    horas, resto = divmod(segundos, 3600)
    minutos, segundos = divmod(resto, 60)
    if horas:
        return f"{horas} h {minutos} min"
    if minutos:
        return f"{minutos} min {segundos} s"
    return f"{segundos} s"


def faixa_de_data(quando: datetime, agora: datetime) -> str:
    """O cabeçalho da conversa na barra lateral, pelo dia no fuso de `agora` (SPEC-030)."""
    dias = (agora.date() - quando.astimezone(agora.tzinfo).date()).days
    if dias <= 0:
        return "Hoje"
    if dias == 1:
        return "Ontem"
    return "Últimos 7 dias" if dias <= 7 else "Mais antigas"


def sem_acento(texto: str) -> str:
    decomposto = unicodedata.normalize("NFKD", texto.casefold())
    return "".join(c for c in decomposto if not unicodedata.combining(c))
