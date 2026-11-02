"""Projetos em linhas de tabela: acesso, repositórios e documentos vinculados (ADR-0016)."""

from rag_fabrica.app.formatters.rotulos import ROTULO_VISIBILIDADE
from rag_fabrica.dominio import Documento, Projeto, Visibilidade


def tabela_projetos(projetos: list[Projeto], documentos: list[Documento]) -> list[dict]:
    """O resumo de cada projeto: acesso, repositórios e documentos vinculados."""
    linhas = []
    for p in projetos:
        acesso = ROTULO_VISIBILIDADE[p.visibilidade]
        if p.visibilidade is Visibilidade.RESTRITO:
            acesso = f"Restrito · {len(p.membros)} {'membro' if len(p.membros) == 1 else 'membros'}"
        linhas.append(
            {
                "Projeto": p.nome,
                "Acesso": acesso,
                "Repositórios": len(p.repositorios),
                "Documentos": sum(1 for d in documentos if p.id in d.projetos),
            }
        )
    return linhas
