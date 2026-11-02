"""Leitura e exportação do inventário, para a página de admin e o Cap. 5."""

import csv
import io

from rag_fabrica.aplicacao.acesso import exigir_admin
from rag_fabrica.dominio import Atividade, LinhaInventario, Usuario
from rag_fabrica.portas import CatalogoInventario

COLUNAS_FIXAS = [
    "repositorio",
    "visibilidade",
    "linguagem",
    "arquivos",
    "linhas_codigo",
    "tem_readme",
    "tem_docs",
    "tem_adr",
    "issues_3_ou_mais_comentarios",
    "prs_3_ou_mais_comentarios",
    "primeiro_commit",
    "ultimo_commit",
    "ramos",
    "ramo_padrao",
    "ramo_mais_recente",
    "sha",
]


class ListarInventario:
    def __init__(self, catalogo: CatalogoInventario):
        self._catalogo = catalogo

    def __call__(self, usuario: Usuario) -> list[LinhaInventario]:
        exigir_admin(usuario)
        return self._catalogo.listar_inventario()


class ExportarInventarioCsv:
    """Uma linha por repositório. Contribuidores só como contagem, sem nomes nem e-mails (RNF04)."""

    def __init__(self, catalogo: CatalogoInventario):
        self._catalogo = catalogo

    def __call__(self, usuario: Usuario) -> str:
        exigir_admin(usuario)
        linhas = self._catalogo.listar_inventario()
        semestres = sorted({p for l in linhas for p in l.semestres})
        anos = sorted({p for l in linhas for p in l.anos})
        periodos = [f"{m}_{p}" for p in semestres + anos for m in ("commits", "contribuidores")]

        saida = io.StringIO()
        escritor = csv.DictWriter(saida, fieldnames=[*COLUNAS_FIXAS, *periodos, "erro", "levantado_em"])
        escritor.writeheader()
        for linha in linhas:
            escritor.writerow(
                _fixas(linha)
                | _periodos(linha.semestres, semestres)
                | _periodos(linha.anos, anos)
                | {"erro": linha.erro or "", "levantado_em": linha.levantado_em.isoformat()}
            )
        return saida.getvalue()


class ExportarRamosCsv:
    """Uma linha por ramo, com a ponta: refaz as contagens de todos os ramos (RNF03)."""

    def __init__(self, catalogo: CatalogoInventario):
        self._catalogo = catalogo

    def __call__(self, usuario: Usuario) -> str:
        exigir_admin(usuario)
        saida = io.StringIO()
        escritor = csv.DictWriter(
            saida, fieldnames=["repositorio", "ramo", "padrao", "sha", "ultimo_commit", "levantado_em"]
        )
        escritor.writeheader()
        for linha in self._catalogo.listar_inventario():
            for ramo in linha.pontas:
                escritor.writerow(
                    {
                        "repositorio": linha.repositorio.nome_completo,
                        "ramo": ramo.nome,
                        "padrao": "sim" if ramo.padrao else "não",
                        "sha": ramo.sha or "",
                        "ultimo_commit": ramo.ultimo_commit.isoformat(),
                        "levantado_em": linha.levantado_em.isoformat(),
                    }
                )
        return saida.getvalue()


def _fixas(linha: LinhaInventario) -> dict[str, object]:
    def sim_nao(valor: bool) -> str:
        return "sim" if valor else "não"

    return {
        "repositorio": linha.repositorio.nome_completo,
        "visibilidade": linha.visibilidade,
        "linguagem": linha.linguagem or "",
        "arquivos": linha.arquivos,
        "linhas_codigo": linha.linhas_codigo,
        "tem_readme": sim_nao(linha.tem_readme),
        "tem_docs": sim_nao(linha.tem_docs),
        "tem_adr": sim_nao(linha.tem_adr),
        "issues_3_ou_mais_comentarios": linha.issues_discutidas,
        "prs_3_ou_mais_comentarios": linha.prs_discutidos,
        "primeiro_commit": linha.primeiro_commit.date().isoformat() if linha.primeiro_commit else "",
        "ultimo_commit": linha.ultimo_commit.date().isoformat() if linha.ultimo_commit else "",
        "ramos": linha.ramos,
        "ramo_padrao": linha.ramo_padrao or "",
        "ramo_mais_recente": linha.ramo_mais_recente or "",
        "sha": linha.sha or "",
    }


def _periodos(atividades: dict[str, Atividade], todos: list[str]) -> dict[str, int]:
    valores: dict[str, int] = {}
    for periodo in todos:
        atividade = atividades.get(periodo, Atividade(0, 0))
        valores[f"commits_{periodo}"] = atividade.commits
        valores[f"contribuidores_{periodo}"] = atividade.contribuidores
    return valores
