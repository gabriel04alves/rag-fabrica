"""O golden da avaliação: esquema, leitura do JSONL e resolução do SHA (RF08, SPEC-057).

Uma pergunta por linha. A leitura recusa a linha fora do esquema apontando o
número dela, para o autor corrigir o arquivo; a spec só lê e valida, não
escreve perguntas. O formato está em `avaliacao/README.md`.
"""

import json
import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from enum import StrEnum
from typing import Any


class Categoria(StrEnum):
    """A classe que a pergunta mira (ADR-0015); a A4 não tem pergunta no golden."""

    A1 = "A1"  # Código: onde está
    A2 = "A2"  # Documentação: como fazer
    A3 = "A3"  # Decisão: por que foi assim, inclui o histórico
    A5 = "A5"  # Autoria: quem trabalhou
    ABSTENCAO = "abstencao"  # projeto ou assunto que o índice não tem


class Esperado(StrEnum):
    """Quando a pergunta mira o aviso ou o rótulo do ramo; prevalece sobre a categoria na pontuação."""

    FORA_DO_INDICE = "fora_do_indice"
    EM_ANDAMENTO = "em_andamento"


class TipoReferencia(StrEnum):
    ARQUIVO = "arquivo"
    MAPA = "mapa"
    ISSUE = "issue"
    PR = "pr"
    COMMIT = "commit"
    LINHA_DO_TEMPO = "linha-do-tempo"
    AUTORIA = "autoria"
    DOCUMENTO = "documento"


# Os campos de cada tipo: obrigatórios e opcionais, além de `tipo`.
_CAMPOS: dict[TipoReferencia, tuple[frozenset[str], frozenset[str]]] = {
    TipoReferencia.ARQUIVO: (frozenset({"repositorio", "caminho"}), frozenset({"linhas"})),
    TipoReferencia.MAPA: (frozenset({"repositorio"}), frozenset()),
    TipoReferencia.ISSUE: (frozenset({"repositorio", "numero"}), frozenset()),
    TipoReferencia.PR: (frozenset({"repositorio", "numero"}), frozenset()),
    TipoReferencia.COMMIT: (frozenset({"repositorio", "sha"}), frozenset()),
    TipoReferencia.LINHA_DO_TEMPO: (frozenset({"repositorio", "inicio", "fim"}), frozenset()),
    TipoReferencia.AUTORIA: (frozenset({"repositorio"}), frozenset({"diretorio"})),
    TipoReferencia.DOCUMENTO: (frozenset({"nome"}), frozenset({"pagina", "secao"})),
}

_OBRIGATORIOS = ("id", "projeto", "repositorios", "categoria", "pergunta", "resposta_referencia", "ativos_referencia")
_OPCIONAIS = ("ramo", "esperado")
_SHA = re.compile(r"^[0-9a-f]{4,40}$")
_MES = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


class GoldenInvalido(ValueError):
    """Linha fora do esquema, com o número dela no arquivo (a partir de 1)."""

    def __init__(self, linha: int, motivo: str):
        super().__init__(f"golden, linha {linha}: {motivo}")
        self.linha = linha
        self.motivo = motivo


class ShaAmbiguo(ValueError):
    """O prefixo do commit casa com mais de um SHA do catálogo."""


@dataclass(frozen=True)
class AtivoReferencia:
    """Um ativo que a resposta deveria recuperar. Qualquer versão do caminho conta (SPEC-057)."""

    tipo: TipoReferencia
    repositorio: str | None = None  # `owner/nome`; o documento não tem
    caminho: str = ""
    linhas: tuple[int, int] | None = None
    numero: int | None = None  # issue e PR
    sha: str = ""  # curto no arquivo; completo depois de `resolver_shas`
    inicio: str = ""  # `AAAA-MM`, da linha do tempo
    fim: str = ""
    diretorio: str = ""  # da autoria; vazio é o repositório inteiro
    nome: str = ""  # do documento
    pagina: int | None = None
    secao: str = ""


@dataclass(frozen=True)
class PerguntaGolden:
    id: str
    projeto: str
    repositorios: tuple[str, ...]  # o escopo da pergunta
    categoria: Categoria
    pergunta: str
    resposta_referencia: str  # vazia só na abstenção
    ativos: tuple[AtivoReferencia, ...]
    ramo: str | None = None  # o ramo que a pergunta nomeia
    esperado: Esperado | None = None

    @property
    def respondivel(self) -> bool:
        """Tem resposta de referência: entra na correção factual."""
        return bool(self.resposta_referencia)


def ler_golden(linhas: Iterable[str]) -> list[PerguntaGolden]:
    """Lê o JSONL; linha em branco não conta como pergunta, mas conta na numeração."""
    perguntas: list[PerguntaGolden] = []
    vistos: set[str] = set()
    for numero, texto in enumerate(linhas, start=1):
        if not texto.strip():
            continue
        try:
            bruto = json.loads(texto)
        except json.JSONDecodeError as erro:
            raise GoldenInvalido(numero, f"não é JSON ({erro.msg})") from None
        try:
            pergunta = _pergunta(bruto)
        except ValueError as erro:
            raise GoldenInvalido(numero, str(erro)) from None
        if pergunta.id in vistos:
            raise GoldenInvalido(numero, f"id repetido: {pergunta.id}")
        vistos.add(pergunta.id)
        perguntas.append(pergunta)
    return perguntas


def resolver_sha(prefixo: str, shas: Iterable[str]) -> str:
    """O SHA completo do catálogo que começa pelo prefixo; recusa o ambíguo e o ausente."""
    casam = sorted({s for s in shas if s.startswith(prefixo)})
    if len(casam) > 1:
        raise ShaAmbiguo(f"o prefixo {prefixo} casa com {len(casam)} commits: {', '.join(c[:12] for c in casam)}")
    if not casam:
        raise LookupError(f"nenhum commit começa por {prefixo}")
    return casam[0]


def resolver_shas(
    perguntas: Sequence[PerguntaGolden], commits: Mapping[str, Iterable[str]]
) -> list[PerguntaGolden]:
    """Troca o SHA curto de cada commit pelo completo do catálogo, por repositório."""
    resolvidas = []
    for pergunta in perguntas:
        ativos = []
        for ativo in pergunta.ativos:
            if ativo.tipo is TipoReferencia.COMMIT:
                try:
                    ativo = replace(ativo, sha=resolver_sha(ativo.sha, commits.get(ativo.repositorio or "", ())))
                except (ShaAmbiguo, LookupError) as erro:
                    raise type(erro)(f"{pergunta.id}: {erro}") from None
            ativos.append(ativo)
        resolvidas.append(replace(pergunta, ativos=tuple(ativos)))
    return resolvidas


def _pergunta(bruto: Any) -> PerguntaGolden:
    if not isinstance(bruto, dict):
        raise ValueError("a linha precisa ser um objeto JSON")
    extras = set(bruto) - set(_OBRIGATORIOS) - set(_OPCIONAIS)
    if extras:
        raise ValueError(f"campo fora do esquema: {', '.join(sorted(extras))}")
    for campo in _OBRIGATORIOS:
        if campo not in bruto:
            raise ValueError(f"falta o campo {campo}")
    for campo in ("id", "projeto", "pergunta"):
        _texto(bruto, campo)
    categoria = _enum(Categoria, bruto["categoria"], "categoria")
    repositorios = bruto["repositorios"]
    if not isinstance(repositorios, list) or not repositorios or not all(_nome_completo(r) for r in repositorios):
        raise ValueError("repositorios precisa ser uma lista não vazia de 'owner/nome'")
    referencia = bruto["resposta_referencia"]
    if not isinstance(referencia, str):
        raise ValueError("resposta_referencia precisa ser texto")
    if not isinstance(bruto["ativos_referencia"], list):
        raise ValueError("ativos_referencia precisa ser uma lista")
    ativos = tuple(_ativo(a, repositorios) for a in bruto["ativos_referencia"])
    abstencao = categoria is Categoria.ABSTENCAO
    if abstencao and (referencia.strip() or ativos):
        raise ValueError("na categoria abstencao, a resposta_referencia e os ativos_referencia ficam vazios")
    if not abstencao and not referencia.strip():
        raise ValueError("resposta_referencia vazia fora da abstencao")
    if not abstencao and not ativos:
        raise ValueError("ativos_referencia vazio fora da abstencao")
    ramo = bruto.get("ramo")
    if ramo is not None and (not isinstance(ramo, str) or not ramo.strip()):
        raise ValueError("ramo precisa ser texto não vazio")
    esperado = _enum(Esperado, bruto["esperado"], "esperado") if "esperado" in bruto else None
    return PerguntaGolden(
        id=bruto["id"].strip(),
        projeto=bruto["projeto"].strip(),
        repositorios=tuple(repositorios),
        categoria=categoria,
        pergunta=bruto["pergunta"].strip(),
        resposta_referencia=referencia.strip(),
        ativos=ativos,
        ramo=ramo.strip() if ramo else None,
        esperado=esperado,
    )


def _ativo(bruto: Any, repositorios: Sequence[str]) -> AtivoReferencia:
    if not isinstance(bruto, dict):
        raise ValueError("cada ativo de referência precisa ser um objeto")
    tipo = _enum(TipoReferencia, bruto.get("tipo"), "tipo do ativo")
    obrigatorios, opcionais = _CAMPOS[tipo]
    campos = set(bruto) - {"tipo"}
    if faltam := obrigatorios - campos:
        raise ValueError(f"ativo {tipo.value} sem {', '.join(sorted(faltam))}")
    if extras := campos - obrigatorios - opcionais:
        raise ValueError(f"ativo {tipo.value} com campo fora do esquema: {', '.join(sorted(extras))}")
    if "repositorio" in obrigatorios and bruto["repositorio"] not in repositorios:
        raise ValueError(f"ativo de {bruto['repositorio']} fora do escopo da pergunta")
    valores: dict[str, Any] = {k: v for k, v in bruto.items() if k != "tipo"}
    for campo in ("caminho", "nome", "diretorio", "secao"):
        if campo in valores:
            valores[campo] = _texto(bruto, campo).strip("/") if campo != "nome" else _texto(bruto, campo)
    if "linhas" in valores:
        valores["linhas"] = _linhas(bruto["linhas"])
    for campo in ("numero", "pagina"):
        if campo in valores and not (isinstance(valores[campo], int) and valores[campo] > 0):
            raise ValueError(f"{campo} precisa ser um inteiro positivo")
    if "sha" in valores and not (isinstance(valores["sha"], str) and _SHA.match(valores["sha"])):
        raise ValueError("sha precisa ter de 4 a 40 caracteres hexadecimais")
    for campo in ("inicio", "fim"):
        if campo in valores and not (isinstance(valores[campo], str) and _MES.match(valores[campo])):
            raise ValueError(f"{campo} precisa estar no formato AAAA-MM")
    if tipo is TipoReferencia.LINHA_DO_TEMPO and valores["inicio"] > valores["fim"]:
        raise ValueError("inicio depois do fim na linha do tempo")
    return AtivoReferencia(tipo=tipo, **valores)


def _linhas(valor: Any) -> tuple[int, int]:
    if (
        isinstance(valor, list)
        and len(valor) == 2
        and all(isinstance(n, int) and n > 0 for n in valor)
        and valor[0] <= valor[1]
    ):
        return valor[0], valor[1]
    raise ValueError("linhas precisa ser [início, fim], com 1 <= início <= fim")


def _texto(bruto: dict, campo: str) -> str:
    valor = bruto.get(campo)
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError(f"{campo} precisa ser texto não vazio")
    return valor.strip()


def _enum(tipo, valor: Any, campo: str):
    try:
        return tipo(valor)
    except ValueError:
        aceitos = ", ".join(v.value for v in tipo)
        raise ValueError(f"{campo} desconhecido: {valor!r} (aceitos: {aceitos})") from None


def _nome_completo(valor: Any) -> bool:
    return isinstance(valor, str) and len(valor.split("/")) == 2 and all(valor.split("/"))
