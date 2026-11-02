"""Caso de uso `LevantarInventario`: a parte de descoberta do KM B2.

Só o worker chama este caso de uso. Ele clona cada repositório na camada bruta
(ADR-0009) para medir e não escreve no índice: o inventário só conta
candidatos, e o teste decisivo é ler as threads.
"""

import re
from pathlib import PurePosixPath
from typing import Any

from rag_fabrica.aplicacao.ingestao.selecao import DIRETORIOS_ADR, DIRETORIOS_DOCS, classificar
from rag_fabrica.dominio import (
    Arquivo,
    Captura,
    ClasseAtivo,
    LinhaInventario,
    MetadadosRepositorio,
    Ramo,
    ano,
    atividade_por_periodo,
    semestre,
)
from rag_fabrica.portas import CatalogoInventario, Coletor, Historico, Organizacao, Relogio

# Issues e PRs com 3 comentários ou mais são os candidatos a guardar um porquê.
MINIMO_COMENTARIOS = 3

ARQUIVO_ADR = re.compile(r"^adr[-_ ]?\d+", re.IGNORECASE)


class LevantarInventario:
    def __init__(
        self,
        organizacao: Organizacao,
        coletor: Coletor,
        historico: Historico,
        catalogo: CatalogoInventario,
        relogio: Relogio,
    ):
        self._organizacao = organizacao
        self._coletor = coletor
        self._historico = historico
        self._catalogo = catalogo
        self._relogio = relogio

    def __call__(self, org: str) -> dict[str, Any]:
        linhas = []
        for metadados in self._organizacao.listar_repositorios(org):
            try:
                linhas.append(self._medir(metadados))
            except Exception as erro:  # um repositório ruim não derruba o levantamento (RNF02)
                linhas.append(LinhaInventario.com_erro(metadados, str(erro), self._relogio.agora()))
        self._catalogo.salvar_inventario(linhas)
        erros = [
            {"repositorio": l.repositorio.nome_completo, "erro": l.erro} for l in linhas if l.erro
        ]
        return {"repositorios": len(linhas), "com_erro": len(erros), "erros": erros}

    def _medir(self, metadados: MetadadosRepositorio) -> LinhaInventario:
        repositorio = metadados.repositorio
        captura = self._coletor.capturar(repositorio)
        commits = self._historico.commits(repositorio)
        ramos = self._historico.ramos(repositorio)
        padrao = next((r.nome for r in ramos if r.padrao), None)
        mais_recente = Ramo.mais_recente(ramos)
        discussoes = self._organizacao.contar_discussoes(repositorio, MINIMO_COMENTARIOS)
        classes = _classes(captura)
        datas = [c.data for c in commits]
        return LinhaInventario(
            repositorio=repositorio,
            visibilidade=metadados.visibilidade,
            linguagem=metadados.linguagem,
            arquivos=len(classes),
            linhas_codigo=sum(
                len(a.conteudo.splitlines())
                for a in _do_ramo_padrao(captura)
                if classes.get(a.caminho) is ClasseAtivo.CODIGO
            ),
            tem_readme=any(_e_readme(PurePosixPath(c)) for c in classes),
            tem_docs=any(_e_docs(PurePosixPath(c), k) for c, k in classes.items()),
            tem_adr=any(_e_adr(PurePosixPath(c)) for c in classes),
            issues_discutidas=discussoes.issues,
            prs_discutidos=discussoes.prs,
            primeiro_commit=min(datas, default=None),
            ultimo_commit=max(datas, default=None),
            semestres=atividade_por_periodo(commits, semestre),
            anos=atividade_por_periodo(commits, ano),
            levantado_em=self._relogio.agora(),
            ramos=len(ramos),
            ramo_padrao=padrao,
            ramo_mais_recente=mais_recente.nome if mais_recente else None,
            sha=captura.sha,
            pontas=ramos,
        )


def _classes(captura: Captura) -> dict[str, ClasseAtivo]:
    """Arquivos que passam no filtro de ruído da ingestão, com a classe de cada um.

    Só as versões do ramo padrão: o inventário mede arquivos e linhas nele,
    como na SPEC-002, mesmo com a ingestão de todos os ramos (SPEC-024).
    """
    classes = {}
    for arquivo in _do_ramo_padrao(captura):
        classe = classificar(arquivo.caminho, arquivo.conteudo)
        if classe is not None:
            classes[arquivo.caminho] = classe
    return classes


def _do_ramo_padrao(captura: Captura) -> list[Arquivo]:
    padrao = next((r.nome for r in captura.ramos if r.padrao), None)
    return [a for a in captura.arquivos if not a.ramos or padrao in a.ramos]


def _e_readme(caminho: PurePosixPath) -> bool:
    return len(caminho.parts) == 1 and caminho.name.lower().startswith("readme")


def _e_docs(caminho: PurePosixPath, classe: ClasseAtivo) -> bool:
    if caminho.parts[0].lower() in DIRETORIOS_DOCS:
        return True
    return classe is ClasseAtivo.DOCUMENTACAO and not _e_readme(caminho)


def _e_adr(caminho: PurePosixPath) -> bool:
    diretorios = {p.lower() for p in caminho.parts[:-1]}
    return bool(diretorios & DIRETORIOS_ADR) or bool(ARQUIVO_ADR.match(caminho.name))
