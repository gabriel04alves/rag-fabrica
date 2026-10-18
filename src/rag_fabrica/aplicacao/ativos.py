"""Camada prata: arquivos, issues, PRs e commits viram ativos (RF15, RF18).

Cada ativo sai daqui com a classe da taxonomia e o texto já mascarado, antes
de qualquer chunk ou embedding. O texto de uma discussão ou de um commit
começa pelo cabeçalho, que o chunking repete nos chunks seguintes.
"""

from collections.abc import Sequence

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

# Um commit que toca muitos arquivos não precisa listar todos para ser achado.
MAXIMO_ARQUIVOS_COMMIT = 20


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
) -> tuple[list[Ativo], int]:
    """Os ativos do repositório e quantos segredos foram mascarados."""
    mascara = _Mascara()
    ativos = [
        _de_arquivo(arquivo, classe, captura, mascara)
        for arquivo in captura.arquivos
        if (classe := classificar(arquivo.caminho, arquivo.conteudo)) is not None
    ]
    ativos += [_de_discussao(d, captura.sha, mascara) for d in discussoes]
    ativos += [_de_commit(m, mascara) for m in mensagens]
    return ativos, mascara.total


def _de_arquivo(arquivo: Arquivo, classe: ClasseAtivo, captura: Captura, mascara: _Mascara) -> Ativo:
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
    )


def _de_discussao(discussao: Discussao, sha: str, mascara: _Mascara) -> Ativo:
    rotulo = "Issue" if discussao.tipo is TipoFonte.ISSUE else "PR"
    cabecalho = f"{rotulo} #{discussao.numero}: {mascara(discussao.titulo)} ({discussao.estado})"
    partes = [f"{cabecalho}\nAberta em {discussao.criada_em:%Y-%m-%d}."]
    if corpo := discussao.corpo.strip():
        partes.append(mascara(corpo))
    for comentario in discussao.comentarios:
        onde = f"Comentário de revisão em {comentario.caminho}" if comentario.caminho else "Comentário"
        partes.append(f"{onde}, em {comentario.criado_em:%Y-%m-%d}:\n{mascara(comentario.corpo.strip())}")
    return Ativo(
        tipo_fonte=discussao.tipo,
        classe=classe_da_fonte(discussao.tipo),
        caminho=discussao.localizador,
        sha=sha,
        texto="\n\n".join(partes),
        cabecalho=cabecalho,
    )


def _de_commit(commit: MensagemCommit, mascara: _Mascara) -> Ativo:
    mensagem = mascara(commit.mensagem)
    titulo, _, resto = mensagem.partition("\n")
    cabecalho = f"Commit {commit.sha[:7]} ({commit.data:%Y-%m-%d}): {titulo}"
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
    )
