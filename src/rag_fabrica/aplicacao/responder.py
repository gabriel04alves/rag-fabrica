"""Caso de uso `responder`: o mesmo caminho do chat e, depois, da avaliação (RF19).

Na fatia vertical há uma só chamada ao LLM: sem histórico, não há o que
reescrever. A abstenção por limiar é da SPEC-007.
"""

import re
from collections.abc import Sequence

from rag_fabrica.aplicacao.prompt import INSTRUCOES, montar_conteudo
from rag_fabrica.dominio import Consulta, Fonte, RepositorioIndexado, Resposta, Trecho
from rag_fabrica.portas import Catalogo, Embedder, Gerador, IndiceVetorial, Relogio

K_PADRAO = 8  # PENDENTE: vira campo do perfil na SPEC-006.

RESPOSTA_SEM_TRECHOS = (
    "Não encontrei nenhum trecho nos repositórios do escopo para responder a essa pergunta."
)

_CITACAO = re.compile(r"\[(\d+)\]")


class Responder:
    def __init__(
        self,
        embedder: Embedder,
        indice: IndiceVetorial,
        gerador: Gerador,
        catalogo: Catalogo,
        relogio: Relogio,
        k: int = K_PADRAO,
    ):
        self._embedder = embedder
        self._indice = indice
        self._gerador = gerador
        self._catalogo = catalogo
        self._relogio = relogio
        self._k = k

    def __call__(self, pergunta: str, escopo: Sequence[RepositorioIndexado]) -> Resposta:
        if not escopo:
            raise ValueError("O escopo precisa de ao menos um repositório")
        self._exigir_mesmo_embedder(escopo)
        inicio = self._relogio.segundos()

        trechos = self._recuperar(pergunta, escopo)
        if trechos:
            texto = self._gerador.gerar(INSTRUCOES, montar_conteudo(pergunta, trechos))
            resposta = _com_fontes(texto, trechos)
        else:
            resposta = Resposta(RESPOSTA_SEM_TRECHOS, fontes=[], fontes_citadas=False)

        self._catalogo.registrar_consulta(
            Consulta(
                pergunta=pergunta,
                repositorios=[r.repositorio.nome_completo for r in escopo],
                trechos=trechos,
                modelo=self._gerador.modelo,
                latencia_ms=round((self._relogio.segundos() - inicio) * 1000),
                criada_em=self._relogio.agora(),
            )
        )
        return resposta

    def _exigir_mesmo_embedder(self, escopo: Sequence[RepositorioIndexado]) -> None:
        """Vetores de modelos diferentes não se comparam, e a busca erraria sem aviso.

        O nome da collection traz o embedder entre `__` (`nome_colecao`, ADR-0003).
        """
        marca = f"__{self._embedder.nome}__"
        if outros := [r.repositorio.nome_completo for r in escopo if marca not in r.colecao]:
            raise ValueError(
                f"Índice gerado por outro modelo de embedding em {', '.join(outros)}: "
                f"reingira com `rag-worker ingerir <repo> --reprocessar`."
            )

    def _recuperar(self, pergunta: str, escopo: Sequence[RepositorioIndexado]) -> list[Trecho]:
        vetor = self._embedder.embeddar_consulta(pergunta)
        # Top-k de cada collection, depois os k mais próximos no total.
        trechos = [
            trecho
            for repositorio in escopo
            for trecho in self._indice.buscar(repositorio.colecao, vetor, self._k)
        ]
        return sorted(trechos, key=lambda t: t.distancia)[: self._k]


def _com_fontes(texto: str, trechos: Sequence[Trecho]) -> Resposta:
    """Fontes citadas, na ordem em que aparecem, com o texto renumerado (RF12).

    Fontes com o mesmo link viram uma só: dois chunks da mesma issue são uma
    citação da issue.
    """
    fontes: dict[str, Fonte] = {}
    novo_numero: dict[int, int] = {}

    def renumerar(citacao: re.Match) -> str:
        n = int(citacao.group(1))
        if not 1 <= n <= len(trechos):
            return citacao.group(0)
        if n not in novo_numero:
            fonte = trechos[n - 1].chunk.fonte()
            fontes.setdefault(fonte.permalink(), fonte)
            novo_numero[n] = list(fontes).index(fonte.permalink()) + 1
        return f"[{novo_numero[n]}]"

    texto = _CITACAO.sub(renumerar, texto)
    if fontes:
        return Resposta(texto, list(fontes.values()))
    # O modelo não citou: mostra o que foi consultado, para manter a fonte (RF12).
    consultadas: dict[str, Fonte] = {}
    for trecho in trechos:
        fonte = trecho.chunk.fonte()
        consultadas.setdefault(fonte.permalink(), fonte)
    return Resposta(texto, list(consultadas.values()), fontes_citadas=False)
