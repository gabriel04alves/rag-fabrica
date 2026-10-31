"""Pedidos da interface para o worker (RF02).

A interface não executa trabalho longo: grava um job e mostra o status. Os
parâmetros de um job nunca levam segredo, só nomes (RNF05).
"""

from collections.abc import Sequence

from rag_fabrica.aplicacao.acesso import exigir_admin
from rag_fabrica.aplicacao.repositorios import conferir_livre
from rag_fabrica.dominio import (
    Job,
    Repositorio,
    RepositorioOcupado,
    RepositorioPausado,
    TipoJob,
    Usuario,
)
from rag_fabrica.portas import Catalogo, Fila, Relogio


class SolicitarInventario:
    def __init__(self, fila: Fila, relogio: Relogio, org: str | None):
        self._fila = fila
        self._relogio = relogio
        self._org = org

    def __call__(self, usuario: Usuario) -> Job:
        exigir_admin(usuario)
        if not self._org:
            raise ValueError("A organização do GitHub não está configurada")
        return self._fila.enfileirar(
            TipoJob.INVENTARIO, {"org": self._org}, usuario.id, self._relogio.agora()
        )


class SolicitarIngestao:
    def __init__(self, fila: Fila, relogio: Relogio, catalogo: Catalogo):
        self._fila = fila
        self._relogio = relogio
        self._catalogo = catalogo

    def __call__(self, usuario: Usuario, repositorios: Sequence[Repositorio]) -> list[Job]:
        """Um job por repositório, para que a falha de um não esconda os outros.

        Pula o repositório pausado, o que já tem job ativo (SPEC-005) e o que não cabe na fila (SPEC-049); a
        interface compara o número de jobs com o de pedidos.
        """
        exigir_admin(usuario)
        jobs = []
        for r in repositorios:
            try:
                conferir_livre(self._catalogo, self._fila, r)
                jobs.append(
                    self._fila.enfileirar(
                        TipoJob.INGESTAO, {"repositorio": r.nome_completo}, usuario.id, self._relogio.agora()
                    )
                )
            except (RepositorioPausado, RepositorioOcupado):  # inclui a fila cheia (SPEC-049)
                continue
        return jobs


class ListarJobs:
    def __init__(self, fila: Fila):
        self._fila = fila

    def __call__(self, usuario: Usuario, limite: int = 20) -> list[Job]:
        exigir_admin(usuario)
        return self._fila.listar(limite)
