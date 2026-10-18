"""Fakes em memória das portas, para testar o núcleo sem rede."""

import math
import re
from collections.abc import Sequence
from datetime import UTC, datetime

from rag_fabrica.dominio import (
    Arquivo,
    Captura,
    ClasseAtivo,
    Chunk,
    Consulta,
    Repositorio,
    RepositorioIndexado,
    Trecho,
)

REPO = Repositorio("fabrica-ifc", "portal")


def chunk(caminho: str, texto: str, classe: ClasseAtivo = ClasseAtivo.CODIGO) -> Chunk:
    return Chunk(
        repositorio=REPO,
        caminho=caminho,
        classe=classe,
        sha="sha1",
        linha_inicial=1,
        linha_final=texto.count("\n") + 1,
        texto=texto,
        hash_ativo="h-" + caminho,
    )


class ColetorFalso:
    def __init__(self, arquivos: dict[str, str], sha: str = "sha1"):
        self.arquivos = arquivos
        self.sha = sha

    def capturar(self, repositorio: Repositorio) -> Captura:
        return Captura(
            repositorio=repositorio,
            sha=self.sha,
            arquivos=[Arquivo(c, t) for c, t in self.arquivos.items()],
        )


class EmbedderFalso:
    """Saco de palavras com hash: textos com palavras em comum ficam próximos."""

    DIMENSAO = 64

    def __init__(self):
        self.lotes: list[int] = []

    @property
    def nome(self) -> str:
        return "falso-64"

    def _vetor(self, texto: str) -> list[float]:
        vetor = [0.0] * self.DIMENSAO
        for palavra in re.findall(r"\w+", texto.lower()):
            vetor[sum(map(ord, palavra)) % self.DIMENSAO] += 1.0
        norma = math.sqrt(sum(v * v for v in vetor)) or 1.0
        return [v / norma for v in vetor]

    def embeddar_documentos(self, textos: Sequence[str]) -> list[list[float]]:
        self.lotes.append(len(textos))
        return [self._vetor(t) for t in textos]

    def embeddar_consulta(self, texto: str) -> list[float]:
        return self._vetor(texto)


class IndiceFalso:
    def __init__(self):
        self.colecoes: dict[str, list[tuple[Chunk, list[float]]]] = {}

    def substituir(self, colecao, chunks, vetores) -> None:
        self.colecoes[colecao] = list(zip(chunks, vetores, strict=True))

    def buscar(self, colecao, vetor, k) -> list[Trecho]:
        trechos = [
            Trecho(c, 1.0 - sum(a * b for a, b in zip(v, vetor, strict=True)))
            for c, v in self.colecoes.get(colecao, [])
        ]
        return sorted(trechos, key=lambda t: t.distancia)[:k]


class GeradorFalso:
    def __init__(self, resposta: str):
        self.resposta = resposta
        self.chamadas: list[tuple[str, str]] = []

    @property
    def modelo(self) -> str:
        return "gerador-falso"

    def gerar(self, instrucoes: str, conteudo: str) -> str:
        self.chamadas.append((instrucoes, conteudo))
        return self.resposta


class CatalogoFalso:
    def __init__(self):
        self.repositorios: dict[str, RepositorioIndexado] = {}
        self.consultas: list[Consulta] = []

    def registrar_repositorio(self, indexado: RepositorioIndexado) -> None:
        self.repositorios[indexado.repositorio.nome_completo] = indexado

    def listar_repositorios(self) -> list[RepositorioIndexado]:
        return list(self.repositorios.values())

    def registrar_consulta(self, consulta: Consulta) -> None:
        self.consultas.append(consulta)


class RelogioFalso:
    def __init__(self, passo: float = 0.25):
        self.passo = passo
        self._segundos = 0.0

    def agora(self) -> datetime:
        return datetime(2026, 10, 18, 12, 0, tzinfo=UTC)

    def segundos(self) -> float:
        self._segundos += self.passo
        return self._segundos
