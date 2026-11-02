"""Os ativos da classe Autoria (A5): quem mais trabalhou no repositório e em cada diretório (RF13)."""

from collections.abc import Mapping, Sequence
from pathlib import PurePosixPath

from rag_fabrica.dominio import Ativo, Captura, ClasseAtivo, MensagemCommit, TipoFonte
from rag_fabrica.dominio.ingestao.autoria import contribuicoes


# Ativos A5 de texto: o repositório e os diretórios até esta profundidade, os
# mais mexidos primeiro, para o custo de embedding ficar em poucas dezenas.
PROFUNDIDADE_AUTORIA = 2


MAXIMO_DIRETORIOS_AUTORIA = 40


AUTORES_POR_RESUMO = 10


def de_autoria(
    captura: Captura, mensagens: Sequence[MensagemCommit], logins: Mapping[str, str | None]
) -> list[Ativo]:
    """Resumos A5: quem mais mexeu no repositório e em cada diretório (RF13).

    O texto é recuperável por "quem trabalhou em X?", e o link aponta para o
    histórico do diretório no SHA ingerido (RF12).
    """
    diretorios: dict[str, int] = {}
    for arquivo in captura.arquivos:
        partes = PurePosixPath(arquivo.caminho).parts[:-1]
        for n in range(1, min(len(partes), PROFUNDIDADE_AUTORIA) + 1):
            diretorio = "/".join(partes[:n])
            diretorios[diretorio] = diretorios.get(diretorio, 0) + 1
    escolhidos = sorted(diretorios, key=lambda d: (-diretorios[d], d))[:MAXIMO_DIRETORIOS_AUTORIA]
    ativos = []
    for diretorio in ["", *sorted(escolhidos)]:
        quem = contribuicoes(mensagens, logins, diretorio)[:AUTORES_POR_RESUMO]
        if not quem:
            continue
        de, em = (f"de {diretorio}/", f"em {diretorio}/") if diretorio else ("do repositório", "no repositório")
        cabecalho = f"Autoria {de} em {captura.repositorio.nome_completo}"
        linhas = [
            f"- {c.handle}: {c.commits} commit{'s' if c.commits > 1 else ''}, "
            f"de {c.primeira:%Y-%m} a {c.ultima:%Y-%m}"
            for c in quem
        ]
        ativos.append(
            Ativo(
                tipo_fonte=TipoFonte.AUTORIA,
                classe=ClasseAtivo.AUTORIA,
                caminho=f"autoria/{diretorio}" if diretorio else "autoria",
                sha=captura.sha,
                texto=f"{cabecalho}\nQuem mais fez commits {em}, do que mais fez ao que menos fez:\n"
                + "\n".join(linhas),
                cabecalho=cabecalho,
                autores=tuple(c.handle for c in quem),
            )
        )
    return ativos
