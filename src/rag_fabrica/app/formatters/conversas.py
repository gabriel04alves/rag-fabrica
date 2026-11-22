"""Conversas: o filtro por título e projeto, sem acento e sem caixa, a faixa de data da barra lateral (SPEC-030),
o endereço do link compartilhado e a exportação em JSON (RF20)."""

import json
import re
import unicodedata
from datetime import datetime
from urllib.parse import urlsplit

from rag_fabrica.app.formatters.rotulos import NOME_CLASSE
from rag_fabrica.dominio import Conversa, Fonte, Mensagem, PapelMensagem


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
    return f"{_origem(url)}/{ROTA_COMPARTILHADA}?t={token}"


FORMATO_EXPORTACAO = "rag-fabrica/conversa"
VERSAO_EXPORTACAO = 1
_PAPEL = {PapelMensagem.USUARIO: "usuario", PapelMensagem.ASSISTENTE: "assistente"}


def conversa_em_json(conversa: Conversa, mensagens: list[Mensagem], url: str | None, agora: datetime) -> str:
    """A conversa exportada em JSON, com as mensagens e as fontes clicáveis (RF12, RF20).

    Fica de fora o que liga a conversa a uma pessoa ou a uma consulta: o id pseudônimo do dono,
    o `consulta_id` e os votos (RNF04). A autoria vai pelo handle do GitHub (RF13).
    """
    dados = {
        "formato": FORMATO_EXPORTACAO,
        "versao": VERSAO_EXPORTACAO,
        "exportada_em": agora.isoformat(timespec="seconds"),
        "conversa": {
            "titulo": conversa.titulo,
            "projeto": conversa.projeto,
            "repositorios": [r.nome_completo for r in conversa.repositorios],
            "criada_em": conversa.criada_em.isoformat(timespec="seconds"),
        },
        "mensagens": [_mensagem(m, _origem(url)) for m in mensagens],
    }
    return json.dumps(dados, ensure_ascii=False, indent=2)


def nome_do_arquivo(conversa: Conversa) -> str:
    """`conversa-<título sem acento>.json`, com no máximo 40 caracteres do título."""
    titulo = re.sub(r"[^a-z0-9]+", "-", _sem_acento(conversa.titulo)).strip("-")[:40].rstrip("-")
    return f"conversa-{titulo or conversa.id}.json"


def _mensagem(mensagem: Mensagem, origem: str) -> dict:
    dados: dict = {
        "papel": _PAPEL[mensagem.papel],
        "texto": mensagem.texto,
        "criada_em": mensagem.criada_em.isoformat(timespec="seconds"),
    }
    if (resposta := mensagem.resposta) is not None:
        dados["abstencao"] = resposta.abstencao
        dados["fontes"] = [_fonte(f, origem) for f in resposta.fontes]
        if resposta.autores_sugeridos:
            dados["autores_sugeridos"] = list(resposta.autores_sugeridos)
    return dados


def _fonte(fonte: Fonte, origem: str) -> dict:
    link = fonte.permalink()
    if not link.startswith(("http://", "https://")):
        link = f"{origem}/{link}"  # o documento enviado abre numa página do app
    return {
        "origem": fonte.origem,
        "rotulo": fonte.rotulo(),
        "classe": NOME_CLASSE[fonte.classe],
        "link": link,
        "autores": list(fonte.autores),
    }


def _origem(url: str | None) -> str:
    partes = urlsplit(url or "")
    return f"{partes.scheme}://{partes.netloc}" if partes.scheme and partes.netloc else ""


def _sem_acento(texto: str) -> str:
    decomposto = unicodedata.normalize("NFKD", texto.casefold())
    return "".join(c for c in decomposto if not unicodedata.combining(c))
