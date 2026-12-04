"""`ValidarGolden`: confere o golden contra o catálogo do índice, antes da rodada (RF08, SPEC-057)."""

from dataclasses import dataclass

from rag_fabrica.aplicacao.avaliacao.golden import carregar_golden, catalogo_do_indice
from rag_fabrica.dominio.avaliacao import PerguntaGolden, Problema, conferir_golden
from rag_fabrica.portas import ArmazemAvaliacao, CatalogoRepositorios, Documentos, IndiceVetorial


@dataclass(frozen=True)
class Validacao:
    perguntas: list[PerguntaGolden]
    problemas: list[Problema]

    @property
    def valido(self) -> bool:
        """Sem problema grave: os avisos não impedem a rodada."""
        return not any(p.grave for p in self.problemas)


class ValidarGolden:
    def __init__(
        self,
        armazem: ArmazemAvaliacao,
        catalogo: CatalogoRepositorios,
        indice: IndiceVetorial,
        documentos: Documentos | None = None,
    ):
        self._armazem = armazem
        self._catalogo = catalogo
        self._indice = indice
        self._documentos = documentos

    def __call__(self) -> Validacao:
        perguntas = carregar_golden(self._armazem)
        repositorios = {r for p in perguntas for r in p.repositorios}
        catalogo = catalogo_do_indice(repositorios, self._catalogo, self._indice, self._documentos)
        return Validacao(perguntas, conferir_golden(perguntas, catalogo))
