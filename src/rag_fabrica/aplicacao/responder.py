"""Caso de uso `responder`: o mesmo caminho do chat e, depois, da avaliação (RF19).

Na fatia vertical há uma só chamada ao LLM: sem histórico, não há o que
reescrever. Modelo, temperatura, top-k e limiar vêm da versão ativa do perfil,
lida a cada pergunta (SPEC-006). A mensagem de abstenção é da SPEC-007.
"""

import math
import re
from collections import Counter
from collections.abc import Sequence

from rag_fabrica.aplicacao.prompt import INSTRUCOES, montar_conteudo
from rag_fabrica.dominio import (
    Consulta,
    Fonte,
    Geracao,
    Perfil,
    RepositorioIndexado,
    Resposta,
    Trecho,
    Usuario,
)
from rag_fabrica.portas import (
    Catalogo,
    Embedder,
    Gerador,
    IndiceVetorial,
    Perfis,
    Pseudonimizador,
    Relogio,
)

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
        perfis: Perfis,
        pseudonimizador: Pseudonimizador,
    ):
        self._embedder = embedder
        self._indice = indice
        self._gerador = gerador
        self._catalogo = catalogo
        self._relogio = relogio
        self._perfis = perfis
        self._pseudonimizador = pseudonimizador

    def __call__(
        self, usuario: Usuario, pergunta: str, escopo: Sequence[RepositorioIndexado]
    ) -> Resposta:
        if not escopo:
            raise ValueError("O escopo precisa de ao menos um repositório")
        self._exigir_mesmo_embedder(escopo)
        perfil = self._perfis.ativo()
        if perfil is None:
            raise RuntimeError("Nenhuma versão do perfil: a composição semeia a primeira")
        inicio = self._relogio.segundos()

        trechos: list[Trecho] = []
        geracao: Geracao | None = None
        try:
            trechos = self._recuperar(pergunta, escopo, perfil)
            if trechos:
                geracao = self._gerador.gerar(
                    INSTRUCOES,
                    montar_conteudo(pergunta, trechos),
                    perfil.parametros.modelo,
                    perfil.parametros.temperatura,
                )
                resposta = _com_fontes(geracao.texto, trechos)
            else:
                resposta = Resposta(RESPOSTA_SEM_TRECHOS, fontes=[], fontes_citadas=False)
        except Exception as erro:
            # A falha também é dado de uso (C4): registra e deixa a exceção seguir.
            self._registrar(usuario, pergunta, escopo, perfil, trechos, inicio, erro=erro)
            raise
        self._registrar(usuario, pergunta, escopo, perfil, trechos, inicio, resposta, geracao)
        return resposta

    def _registrar(
        self,
        usuario: Usuario,
        pergunta: str,
        escopo: Sequence[RepositorioIndexado],
        perfil: Perfil,
        trechos: list[Trecho],
        inicio: float,
        resposta: Resposta | None = None,
        geracao: Geracao | None = None,
        erro: Exception | None = None,
    ) -> None:
        self._catalogo.registrar_consulta(
            Consulta(
                pergunta=pergunta,
                repositorios=[r.repositorio.nome_completo for r in escopo],
                trechos=trechos,
                modelo=perfil.parametros.modelo,
                latencia_ms=round((self._relogio.segundos() - inicio) * 1000),
                criada_em=self._relogio.agora(),
                usuario=self._pseudonimizador.pseudonimo(usuario.id),
                perfil_versao=perfil.versao,
                embedder=self._embedder.nome,
                resposta=resposta,
                tokens_entrada=geracao.tokens_entrada if geracao else None,
                tokens_saida=geracao.tokens_saida if geracao else None,
                erro=f"{type(erro).__name__}: {erro}" if erro else None,
            )
        )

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

    def _recuperar(
        self, pergunta: str, escopo: Sequence[RepositorioIndexado], perfil: Perfil
    ) -> list[Trecho]:
        k, limiar = perfil.parametros.top_k, perfil.parametros.limiar
        vetor = self._embedder.embeddar_consulta(pergunta)
        # Top-k de cada collection; acima do limiar, o trecho não é evidência e
        # fica fora do contexto (RF14).
        trechos = [
            trecho
            for repositorio in escopo
            for trecho in self._indice.buscar(repositorio.colecao, vetor, k)
            if trecho.distancia <= limiar
        ]
        return juntar_trechos(trechos, k, len(escopo))


def juntar_trechos(trechos: Sequence[Trecho], k: int, repositorios: int) -> list[Trecho]:
    """Os k mais próximos, sem versões repetidas e sem um repositório dominar (RF06).

    Com todos os ramos, o mesmo caminho e intervalo de linhas pode vir em várias
    versões; fica a mais próxima (revisão da SPEC-024). Com mais de um
    repositório no escopo, nenhum passa de metade do k, arredondada para cima.
    PENDENTE: o limite é constante no código; pode ir para o perfil (SPEC-017).
    """
    limite = math.ceil(k / 2) if repositorios > 1 else k
    vistos: set[tuple[str, str, int, int]] = set()
    por_repositorio: Counter[str] = Counter()
    juntos: list[Trecho] = []
    for trecho in sorted(trechos, key=lambda t: t.distancia):
        chunk = trecho.chunk
        repositorio = chunk.repositorio.nome_completo
        chave = (repositorio, chunk.caminho, chunk.linha_inicial, chunk.linha_final)
        if chave in vistos or por_repositorio[repositorio] >= limite:
            continue
        vistos.add(chave)
        por_repositorio[repositorio] += 1
        juntos.append(trecho)
        if len(juntos) == k:
            break
    return juntos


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
