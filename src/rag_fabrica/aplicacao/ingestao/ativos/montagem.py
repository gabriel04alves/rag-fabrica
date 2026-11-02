"""Monta os ativos do repositório: arquivos, discussões e commits, e reúne os de autoria, mapa e linha do tempo (RF13, RF15, RF18)."""

from collections.abc import Mapping, Sequence

from rag_fabrica.aplicacao.ingestao.ativos.autoria import de_autoria
from rag_fabrica.aplicacao.ingestao.ativos.linha_do_tempo import de_linha_do_tempo
from rag_fabrica.aplicacao.ingestao.ativos.mapa import de_mapa
from rag_fabrica.aplicacao.ingestao.ativos.mascara import Mascara
from rag_fabrica.aplicacao.ingestao.selecao import classe_da_fonte, classificar, tipo_do_arquivo
from rag_fabrica.dominio import (
    Arquivo,
    Ativo,
    Captura,
    ClasseAtivo,
    ClasseRamo,
    Discussao,
    MensagemCommit,
    TipoFonte,
    ramo_citavel,
)
from rag_fabrica.dominio.ingestao.autoria import autores_por_caminho, handle


# Um commit que toca muitos arquivos não precisa listar todos para ser achado.
MAXIMO_ARQUIVOS_COMMIT = 20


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
    mascara = Mascara()
    por_caminho = autores_por_caminho(mensagens, logins) if logins else {}
    ativos = [
        _de_arquivo(arquivo, classe, captura, mascara, por_caminho.get(arquivo.caminho, ()))
        for arquivo in captura.arquivos
        if (classe := classificar(arquivo.caminho, arquivo.conteudo)) is not None
    ]
    ativos += [_de_discussao(d, captura.sha, mascara) for d in discussoes]
    ativos += [_de_commit(m, mascara, logins) for m in mensagens]
    if logins:
        ativos += de_autoria(captura, mensagens, logins)
    if captura.arvore:
        ativos.append(de_mapa(captura, mascara))
    ativos += de_linha_do_tempo(captura, discussoes, mensagens, mascara)
    return ativos, mascara.total


def _de_arquivo(
    arquivo: Arquivo, classe: ClasseAtivo, captura: Captura, mascara: Mascara, autores: tuple[str, ...]
) -> Ativo:
    """Cada versão de arquivo cita a ponta de um ramo onde ela existe (RF12, ADR-0017)."""
    ramo, sha = "", captura.sha
    if arquivo.ramos:
        citado = ramo_citavel(arquivo.ramos, captura.ramos)
        ramo, sha = citado.nome, citado.sha
    # Só em ramos em andamento: a busca o deixa para depois do principal e da integração (SPEC-043).
    classes = {r.nome: r.classe for r in captura.ramos}
    em_andamento = bool(arquivo.ramos) and all(classes.get(n) is ClasseRamo.EM_ANDAMENTO for n in arquivo.ramos)
    return Ativo(
        tipo_fonte=tipo_do_arquivo(classe),
        classe=classe,
        caminho=arquivo.caminho,
        sha=sha,
        texto=mascara(arquivo.conteudo),
        blob=arquivo.blob,
        ramos=arquivo.ramos,
        ramo=ramo,
        em_andamento=em_andamento,
        autores=autores,
    )


def _de_discussao(discussao: Discussao, sha: str, mascara: Mascara) -> Ativo:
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
        ramos=discussao.ramos,  # só o PR tem; servem ao filtro do ramo nomeado (SPEC-043)
        autores=(handle(discussao.autor),) if discussao.autor else (),
        data=f"{discussao.criada_em:%Y-%m-%d}",
    )


def _de_commit(commit: MensagemCommit, mascara: Mascara, logins: Mapping[str, str | None]) -> Ativo:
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
        # O link é do commit, não de um ramo: os ramos servem só ao filtro (SPEC-043).
        ramos=commit.ramos,
        autores=autores,
        data=f"{commit.data:%Y-%m-%d}",
    )
