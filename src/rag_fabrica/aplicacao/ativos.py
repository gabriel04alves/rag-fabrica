"""Camada prata: arquivos, issues, PRs, commits e autoria viram ativos (RF13, RF15, RF18).

Cada ativo sai daqui com a classe da taxonomia e o texto já mascarado, antes
de qualquer chunk ou embedding. O texto de uma discussão ou de um commit
começa pelo cabeçalho, que o chunking repete nos chunks seguintes.
"""

from collections.abc import Mapping, Sequence
from pathlib import PurePosixPath

from rag_fabrica.aplicacao.segredos import mascarar
from rag_fabrica.aplicacao.selecao import classe_da_fonte, classificar, tipo_do_arquivo
from rag_fabrica.dominio import (
    Arquivo,
    Ativo,
    Captura,
    ClasseAtivo,
    Discussao,
    MensagemCommit,
    TipoFonte,
    ramo_citavel,
)
from rag_fabrica.dominio.autoria import autores_por_caminho, contribuicoes, handle

# Um commit que toca muitos arquivos não precisa listar todos para ser achado.
MAXIMO_ARQUIVOS_COMMIT = 20

# Ativos A5 de texto: o repositório e os diretórios até esta profundidade, os
# mais mexidos primeiro, para o custo de embedding ficar em poucas dezenas.
PROFUNDIDADE_AUTORIA = 2
MAXIMO_DIRETORIOS_AUTORIA = 40
AUTORES_POR_RESUMO = 10


class _Mascara:
    """Mascara cada texto e soma as ocorrências do repositório."""

    def __init__(self):
        self.total = 0

    def __call__(self, texto: str) -> str:
        texto, n = mascarar(texto)
        self.total += n
        return texto


def montar_ativos(
    captura: Captura,
    discussoes: Sequence[Discussao],
    mensagens: Sequence[MensagemCommit],
    logins: Mapping[str, str | None] | None = None,
) -> tuple[list[Ativo], int]:
    """Os ativos do repositório e quantos segredos foram mascarados.

    `logins` leva o id opaco de cada autor de commit ao login do GitHub. Sem
    ele, os ativos saem sem autoria e não há ativos A5.
    """
    logins = logins or {}
    mascara = _Mascara()
    por_caminho = autores_por_caminho(mensagens, logins) if logins else {}
    ativos = [
        _de_arquivo(arquivo, classe, captura, mascara, por_caminho.get(arquivo.caminho, ()))
        for arquivo in captura.arquivos
        if (classe := classificar(arquivo.caminho, arquivo.conteudo)) is not None
    ]
    ativos += [_de_discussao(d, captura.sha, mascara) for d in discussoes]
    ativos += [_de_commit(m, mascara, logins) for m in mensagens]
    if logins:
        ativos += _de_autoria(captura, mensagens, logins)
    return ativos, mascara.total


def _de_arquivo(
    arquivo: Arquivo, classe: ClasseAtivo, captura: Captura, mascara: _Mascara, autores: tuple[str, ...]
) -> Ativo:
    """Cada versão de arquivo cita a ponta de um ramo onde ela existe (RF12, ADR-0017)."""
    ramo, sha = "", captura.sha
    if arquivo.ramos:
        citado = ramo_citavel(arquivo.ramos, captura.ramos)
        ramo, sha = citado.nome, citado.sha
    return Ativo(
        tipo_fonte=tipo_do_arquivo(classe),
        classe=classe,
        caminho=arquivo.caminho,
        sha=sha,
        texto=mascara(arquivo.conteudo),
        blob=arquivo.blob,
        ramos=arquivo.ramos,
        ramo=ramo,
        autores=autores,
    )


def _de_discussao(discussao: Discussao, sha: str, mascara: _Mascara) -> Ativo:
    rotulo = "Issue" if discussao.tipo is TipoFonte.ISSUE else "PR"
    cabecalho = f"{rotulo} #{discussao.numero}: {mascara(discussao.titulo)} ({discussao.estado})"
    # Login nulo é conta apagada ou bruto anterior à SPEC-008: o autor fica de fora.
    por = f" por {handle(discussao.autor)}" if discussao.autor else ""
    partes = [f"{cabecalho}\nAberta{por} em {discussao.criada_em:%Y-%m-%d}."]
    if corpo := discussao.corpo.strip():
        partes.append(mascara(corpo))
    for comentario in discussao.comentarios:
        onde = f"Comentário de revisão em {comentario.caminho}" if comentario.caminho else "Comentário"
        if comentario.autor:
            onde += f" de {handle(comentario.autor)}"
        partes.append(f"{onde}, em {comentario.criado_em:%Y-%m-%d}:\n{mascara(comentario.corpo.strip())}")
    return Ativo(
        tipo_fonte=discussao.tipo,
        classe=classe_da_fonte(discussao.tipo),
        caminho=discussao.localizador,
        sha=sha,
        texto="\n\n".join(partes),
        cabecalho=cabecalho,
        autores=(handle(discussao.autor),) if discussao.autor else (),
    )


def _de_commit(commit: MensagemCommit, mascara: _Mascara, logins: Mapping[str, str | None]) -> Ativo:
    mensagem = mascara(commit.mensagem)
    titulo, _, resto = mensagem.partition("\n")
    # Só com o autor consultado; sem a consulta, o commit sai sem autoria.
    autores = (handle(logins[commit.autor]),) if commit.autor in logins else ()
    por = f" por {autores[0]}" if autores else ""
    cabecalho = f"Commit {commit.sha[:7]} ({commit.data:%Y-%m-%d}){por}: {titulo}"
    partes = [cabecalho]
    if resto := resto.strip():
        partes.append(resto)
    if commit.arquivos:
        listados = "\n".join(f"- {a}" for a in commit.arquivos[:MAXIMO_ARQUIVOS_COMMIT])
        excedente = len(commit.arquivos) - MAXIMO_ARQUIVOS_COMMIT
        if excedente > 0:
            listados += f"\n- e mais {excedente} arquivos"
        partes.append(f"Arquivos alterados:\n{listados}")
    return Ativo(
        tipo_fonte=TipoFonte.COMMIT,
        classe=classe_da_fonte(TipoFonte.COMMIT),
        caminho=commit.localizador,
        sha=commit.sha,
        texto="\n\n".join(partes),
        cabecalho=cabecalho,
        autores=autores,
    )


def _de_autoria(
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
        alvo = f"{diretorio}/" if diretorio else "o repositório"
        cabecalho = f"Autoria de {alvo} em {captura.repositorio.nome_completo}"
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
                texto=f"{cabecalho}\nQuem mais fez commits em {alvo}, do que mais fez ao que menos fez:\n"
                + "\n".join(linhas),
                cabecalho=cabecalho,
                autores=tuple(c.handle for c in quem),
            )
        )
    return ativos
