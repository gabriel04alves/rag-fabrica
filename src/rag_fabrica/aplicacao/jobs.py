"""Pedidos da interface para o worker (RF02).

A interface não executa trabalho longo: grava um job e mostra o status. Os
parâmetros de um job nunca levam segredo, só nomes (RNF05).
"""

from collections.abc import Sequence

from rag_fabrica.aplicacao.acesso import exigir_admin
from rag_fabrica.dominio import Job, Repositorio, TipoJob, Usuario
from rag_fabrica.portas import Fila, Relogio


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
    def __init__(self, fila: Fila, relogio: Relogio):
        self._fila = fila
        self._relogio = relogio

    def __call__(self, usuario: Usuario, repositorios: Sequence[Repositorio]) -> list[Job]:
        """Um job por repositório, para que a falha de um não esconda os outros."""
        exigir_admin(usuario)
        return [
            self._fila.enfileirar(
                TipoJob.INGESTAO,
                {"repositorio": r.nome_completo},
                usuario.id,
                self._relogio.agora(),
            )
            for r in repositorios
        ]


class ListarJobs:
    def __init__(self, fila: Fila):
        self._fila = fila

    def __call__(self, usuario: Usuario, limite: int = 20) -> list[Job]:
        exigir_admin(usuario)
        return self._fila.listar(limite)
