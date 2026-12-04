"""Se um trecho guardado acerta um ativo de referência do golden, no nível do ativo (SPEC-057).

Regras do recall:

- arquivo: qualquer ramo e versão do mesmo caminho; as linhas não contam;
- issue, PR e commit: o ativo do número ou do SHA (o do golden pode ser prefixo);
- linha do tempo: um período do repositório que se sobrepõe ao pedido;
- autoria: algum ativo A5 do repositório ou, com `diretorio`, do diretório (ou de um subdiretório);
- mapa e documento: o do repositório e o do nome.

O contexto fixo (mapa e linha do tempo) conta pela presença; não tem posição.
"""

from collections.abc import Sequence

from rag_fabrica.dominio.avaliacao.golden import AtivoReferencia, TipoReferencia
from rag_fabrica.dominio.avaliacao.saida import TrechoGuardado
from rag_fabrica.dominio.ingestao.fontes import TipoFonte

# Os tipos que entram como contexto fixo: contam pela presença e ficam fora do MRR.
DO_CONTEXTO = frozenset({TipoReferencia.LINHA_DO_TEMPO, TipoReferencia.MAPA})


def acerta(referencia: AtivoReferencia, trecho: TrechoGuardado) -> bool:
    if referencia.tipo is TipoReferencia.DOCUMENTO:
        return trecho.tipo_fonte is TipoFonte.DOCUMENTO and trecho.documento == referencia.nome
    if trecho.repositorio != referencia.repositorio:
        return False
    caminho, tipo = trecho.caminho, trecho.tipo_fonte
    match referencia.tipo:
        case TipoReferencia.ARQUIVO:
            return tipo.e_arquivo and caminho == referencia.caminho
        case TipoReferencia.MAPA:
            return tipo is TipoFonte.MAPA
        case TipoReferencia.ISSUE:
            return tipo is TipoFonte.ISSUE and caminho == f"issues/{referencia.numero}"
        case TipoReferencia.PR:
            return tipo is TipoFonte.PR and caminho == f"pull/{referencia.numero}"
        case TipoReferencia.COMMIT:
            return tipo is TipoFonte.COMMIT and caminho.removeprefix("commit/").startswith(referencia.sha)
        case TipoReferencia.LINHA_DO_TEMPO:
            if tipo is not TipoFonte.LINHA_DO_TEMPO:
                return False
            _, inicio, fim = caminho.split("/")
            return inicio <= referencia.fim and referencia.inicio <= fim
        case TipoReferencia.AUTORIA:
            if tipo is not TipoFonte.AUTORIA:
                return False
            diretorio = caminho.removeprefix("autoria").strip("/")
            alvo = referencia.diretorio
            return not alvo or diretorio == alvo or diretorio.startswith(f"{alvo}/")
    return False  # pragma: no cover - o esquema não deixa outro tipo


def chave_do_ativo(trecho: TrechoGuardado) -> tuple[str | None, str, str]:
    """O ativo do trecho: chunks do mesmo arquivo, em qualquer ramo, são o mesmo ativo."""
    return trecho.repositorio, trecho.tipo_fonte.value, trecho.documento or trecho.caminho


def ativos_distintos(trechos: Sequence[TrechoGuardado]) -> list[TrechoGuardado]:
    """O primeiro trecho de cada ativo, na ordem do registro."""
    vistos: set[tuple[str | None, str, str]] = set()
    distintos = []
    for trecho in trechos:
        if (chave := chave_do_ativo(trecho)) not in vistos:
            vistos.add(chave)
            distintos.append(trecho)
    return distintos
