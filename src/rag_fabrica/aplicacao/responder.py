"""Caso de uso `responder`: o mesmo caminho do chat e da avaliação (RF19).

No máximo duas chamadas ao LLM por pergunta, sem ferramentas nem laço: com
histórico, a primeira reescreve a pergunta como autônoma para a busca, e a
segunda responde (RF06). Sem histórico, como na avaliação, só a resposta. Sem
trecho abaixo do limiar, o sistema se abstém sem chamar a resposta; com
trechos que não respondem, o modelo abre com o marcador, e a resposta vira
abstenção (RF14).
Modelo, temperatura, top-k e limiar vêm da versão ativa do perfil, lida a
cada pergunta (SPEC-006). Os documentos do projeto entram no escopo ao lado dos
repositórios, buscados na collection de documentos com o filtro (SPEC-016).
"""

import math
import re
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import replace

from rag_fabrica.aplicacao.prompt import (
    INSTRUCOES,
    INSTRUCOES_REESCRITA,
    MARCADOR_ABSTENCAO,
    montar_conteudo,
    montar_reescrita,
)
from rag_fabrica.aplicacao.segredos import contem_segredo, sem_segredos
from rag_fabrica.dominio import (
    ClasseAtivo,
    Consulta,
    Documento,
    Fonte,
    Geracao,
    Mensagem,
    OrigemAbstencao,
    Perfil,
    Projeto,
    RepositorioIndexado,
    Resposta,
    Trecho,
    Usuario,
    separar_diagramas,
)
from rag_fabrica.dominio.autoria import SEM_CONTA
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
    "Não encontrei nos repositórios do escopo evidência suficiente para responder a essa pergunta."
)

# Na abstenção, quantas pessoas sugerir (RF14).
MAXIMO_SUGERIDOS = 3

# A reescrita é paráfrase, não criação: temperatura fixa, fora do perfil.
TEMPERATURA_REESCRITA = 0.0

_CITACAO = re.compile(r"\[(\d+)\]")
# O modelo às vezes junta citações, como "[5, 7, 8]"; vira "[5][7][8]" antes de renumerar.
_CITACAO_EM_LISTA = re.compile(r"\[(\d+(?:\s*,\s*\d+)+)\]")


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
        self,
        usuario: Usuario,
        pergunta: str,
        escopo: Sequence[RepositorioIndexado],
        historico: Sequence[Mensagem] = (),
        projeto: Projeto | None = None,
        conversa_id: int | None = None,
        documentos: Sequence[Documento] = (),
    ) -> Resposta:
        """`documentos` são os do projeto; os ainda não indexados ficam de fora."""
        if not escopo:
            raise ValueError("O escopo precisa de ao menos um repositório")
        documentos = [d for d in documentos if d.indexado]
        self._exigir_mesmo_embedder(escopo, documentos)
        perfil = self._perfis.ativo()
        if perfil is None:
            raise RuntimeError("Nenhuma versão do perfil: a composição semeia a primeira")
        inicio = self._relogio.segundos()
        ramos_padrao = {
            r.repositorio.nome_completo: padrao.nome
            for r in escopo
            if (padrao := next((ramo for ramo in r.ramos if ramo.padrao), None))
        }

        registro = _Registro(pergunta=pergunta, projeto=projeto, conversa_id=conversa_id)
        try:
            busca = pergunta
            if historico:
                geracao = self._gerador.gerar(
                    INSTRUCOES_REESCRITA,
                    montar_reescrita(historico, pergunta),
                    perfil.parametros.modelo,
                    TEMPERATURA_REESCRITA,
                )
                registro.geracoes.append(geracao)
                busca = " ".join(geracao.texto.split()) or pergunta
                registro.reescrita = busca
            registro.trechos, proximos = self._recuperar(busca, escopo, documentos, perfil)
            if registro.trechos:
                # O registro fica na ordem da busca, que o MRR mede (SPEC-031).
                contexto = em_ordem_cronologica(registro.trechos) + self._mapas(escopo, registro.trechos)
                geracao = self._gerador.gerar(
                    INSTRUCOES,
                    montar_conteudo(
                        busca,
                        contexto,
                        ramos_padrao,
                        historico,
                        segredo_na_pergunta=contem_segredo(pergunta),
                    ),
                    perfil.parametros.modelo,
                    perfil.parametros.temperatura,
                )
                registro.geracoes.append(geracao)
                resposta = _abstencao_do_modelo(geracao.texto) or _com_fontes(
                    geracao.texto, contexto, ramos_padrao
                )
            else:
                resposta = Resposta(
                    RESPOSTA_SEM_TRECHOS,
                    fontes=[],
                    fontes_citadas=False,
                    abstencao=True,
                    origem_abstencao=OrigemAbstencao.LIMIAR,
                )
            if resposta.abstencao:
                # Na via do limiar, os mais próximos mesmo acima dele: é onde a pergunta caiu.
                resposta = _com_sugestao(resposta, registro.trechos or proximos)
        except Exception as erro:
            # A falha também é dado de uso (C4): registra e deixa a exceção seguir.
            self._registrar(usuario, escopo, perfil, inicio, registro, erro=erro)
            raise
        consulta_id = self._registrar(usuario, escopo, perfil, inicio, registro, resposta)
        # O id liga o feedback do chat a esta linha de `consultas` (RF17).
        return replace(resposta, consulta_id=consulta_id)

    def _registrar(
        self,
        usuario: Usuario,
        escopo: Sequence[RepositorioIndexado],
        perfil: Perfil,
        inicio: float,
        registro: "_Registro",
        resposta: Resposta | None = None,
        erro: Exception | None = None,
    ) -> int:
        # O que vai para o banco sai com os segredos mascarados (RF18).
        if resposta is not None:
            resposta = replace(resposta, texto=sem_segredos(resposta.texto))
        return self._catalogo.registrar_consulta(
            Consulta(
                pergunta=sem_segredos(registro.pergunta),
                repositorios=[r.repositorio.nome_completo for r in escopo],
                trechos=registro.trechos,
                modelo=perfil.parametros.modelo,
                latencia_ms=round((self._relogio.segundos() - inicio) * 1000),
                criada_em=self._relogio.agora(),
                usuario=self._pseudonimizador.pseudonimo(usuario.id),
                perfil_versao=perfil.versao,
                embedder=self._embedder.nome,
                embedder_revisao=self._embedder.revisao,
                embedder_dimensao=self._embedder.dimensao,
                resposta=resposta,
                tokens_entrada=_soma(g.tokens_entrada for g in registro.geracoes),
                tokens_saida=_soma(g.tokens_saida for g in registro.geracoes),
                erro=sem_segredos(f"{type(erro).__name__}: {erro}") if erro else None,
                projeto_id=registro.projeto.id if registro.projeto else None,
                projeto=registro.projeto.nome if registro.projeto else None,
                conversa_id=registro.conversa_id,
                pergunta_reescrita=sem_segredos(registro.reescrita) if registro.reescrita else None,
            )
        )

    def _exigir_mesmo_embedder(
        self, escopo: Sequence[RepositorioIndexado], documentos: Sequence[Documento]
    ) -> None:
        """Vetores de modelos diferentes não se comparam, e a busca erraria sem aviso.

        O nome da collection traz o embedder entre `__` (`nome_colecao`, ADR-0003).
        """
        marca = f"__{self._embedder.nome}__"
        outros = [r.repositorio.nome_completo for r in escopo if marca not in r.colecao]
        outros += [d.nome for d in documentos if marca not in (d.colecao or "")]
        if outros:
            raise ValueError(
                f"Índice gerado por outro modelo de embedding em {', '.join(outros)}: "
                f"refaça o índice com `rag-worker reindexar`."
            )

    def _mapas(self, escopo: Sequence[RepositorioIndexado], trechos: Sequence[Trecho]) -> list[Trecho]:
        """O mapa de cada repositório do escopo que a busca não trouxe (SPEC-038).

        Vai de antemão para o modelo situar a estrutura; não é evidência (a
        abstenção pelo limiar já passou) nem entra no registro da consulta, que
        mede a busca (RF19). Sem distância: não veio da busca.
        """
        recuperados = {t.chunk for t in trechos}
        return [
            Trecho(chunk, math.nan)
            for repositorio in escopo
            for chunk in self._indice.mapa(repositorio.colecao)
            if chunk not in recuperados
        ]

    def _recuperar(
        self,
        pergunta: str,
        escopo: Sequence[RepositorioIndexado],
        documentos: Sequence[Documento],
        perfil: Perfil,
    ) -> tuple[list[Trecho], list[Trecho]]:
        """Os trechos abaixo do limiar e, para a sugestão de autores, os mais próximos de todos."""
        k, limiar = perfil.parametros.top_k, perfil.parametros.limiar
        vetor = self._embedder.embeddar_consulta(pergunta)
        # Top-k de cada collection; acima do limiar, o trecho não é evidência e
        # fica fora do contexto (RF14).
        todos = [t for repositorio in escopo for t in self._indice.buscar(repositorio.colecao, vetor, k)]
        # A collection de documentos é uma só; o filtro deixa só os do projeto.
        por_colecao: dict[str, list[int]] = {}
        for documento in documentos:
            por_colecao.setdefault(documento.colecao or "", []).append(documento.id)
        for colecao, ids in por_colecao.items():
            todos += self._indice.buscar(colecao, vetor, k, documentos=ids)
        origens = len(escopo) + (1 if documentos else 0)
        evidencia = juntar_trechos([t for t in todos if t.distancia <= limiar], k, origens)
        return evidencia, juntar_trechos(todos, k, origens)


def em_ordem_cronologica(trechos: Sequence[Trecho]) -> list[Trecho]:
    """As posições dos trechos A3 recebem esses mesmos trechos em ordem de data (SPEC-025).

    Os outros ficam onde a busca os pôs. O A3 sem data, de collection anterior
    à SPEC-025, vai para o fim das posições A3.
    """
    a3 = [t for t in trechos if t.chunk.classe is ClasseAtivo.RACIOCINIO]
    cronologicos = iter(sorted(a3, key=lambda t: (not t.chunk.data, t.chunk.data)))
    return [next(cronologicos) if t.chunk.classe is ClasseAtivo.RACIOCINIO else t for t in trechos]


def juntar_trechos(trechos: Sequence[Trecho], k: int, repositorios: int) -> list[Trecho]:
    """Os k mais próximos, sem versões repetidas e sem uma origem dominar (RF06).

    Com todos os ramos, o mesmo caminho e intervalo de linhas pode vir em várias
    versões; fica a mais próxima (revisão da SPEC-024). Com mais de uma origem
    no escopo, nenhuma passa de metade do k, arredondada para cima. A origem é
    o repositório; os documentos do projeto contam como uma só (SPEC-016), e
    `repositorios` conta as origens.
    PENDENTE: o limite é constante no código; pode ir para o perfil (SPEC-017).
    """
    limite = math.ceil(k / 2) if repositorios > 1 else k
    vistos: set[tuple] = set()
    por_repositorio: Counter[str] = Counter()
    juntos: list[Trecho] = []
    for trecho in sorted(trechos, key=lambda t: t.distancia):
        chunk = trecho.chunk
        repositorio = chunk.origem
        chave = (
            repositorio, chunk.documento_id, chunk.parte, chunk.caminho, chunk.linha_inicial, chunk.linha_final
        )
        if chave in vistos or por_repositorio[repositorio] >= limite:
            continue
        vistos.add(chave)
        por_repositorio[repositorio] += 1
        juntos.append(trecho)
        if len(juntos) == k:
            break
    return juntos


def _abstencao_do_modelo(texto: str) -> Resposta | None:
    """Abstenção quando o modelo abre com o marcador; o que falta vem depois (RF14).

    Sem fontes: os trechos não sustentam nada, e mostrá-los faria a abstenção
    parecer resposta (RF12). Eles continuam no registro da consulta.
    """
    texto = texto.lstrip()
    if not texto.startswith(MARCADOR_ABSTENCAO):
        return None
    falta = texto.removeprefix(MARCADOR_ABSTENCAO).strip()
    mensagem = f"{RESPOSTA_SEM_TRECHOS}\n\n{falta}" if falta else RESPOSTA_SEM_TRECHOS
    return Resposta(
        mensagem, fontes=[], fontes_citadas=False, abstencao=True, origem_abstencao=OrigemAbstencao.MODELO
    )


def _com_sugestao(resposta: Resposta, trechos: Sequence[Trecho]) -> Resposta:
    """Na abstenção, quem trabalhou perto de onde a pergunta caiu (RF14, RF13).

    O conhecimento tácito fica com as pessoas: o sistema aponta para elas, sem
    chamar o LLM de novo. O rótulo de quem não tem conta não ajuda a procurar.
    """
    sugeridos: list[str] = []
    for trecho in trechos:
        for autor in trecho.chunk.autores:
            if autor != SEM_CONTA and autor not in sugeridos:
                sugeridos.append(autor)
    sugeridos = sugeridos[:MAXIMO_SUGERIDOS]
    if not sugeridos:
        return resposta
    texto = f"{resposta.texto}\n\nQuem trabalhou na área: {', '.join(sugeridos)}."
    return replace(resposta, texto=texto, autores_sugeridos=tuple(sugeridos))


class _Registro:
    """O que a consulta acumula até ser registrada, com sucesso ou com erro."""

    def __init__(self, pergunta: str, projeto: Projeto | None, conversa_id: int | None):
        self.pergunta = pergunta
        self.projeto = projeto
        self.conversa_id = conversa_id
        self.reescrita: str | None = None
        self.trechos: list[Trecho] = []
        self.geracoes: list[Geracao] = []


def _soma(valores) -> int | None:
    """Tokens das duas chamadas; nulo quando nenhuma informou."""
    informados = [v for v in valores if v is not None]
    return sum(informados) if informados else None


def _com_fontes(texto: str, trechos: Sequence[Trecho], ramos_padrao: Mapping[str, str]) -> Resposta:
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
            chunk = trechos[n - 1].chunk
            fonte = chunk.fonte(ramos_padrao.get(chunk.origem, ""))
            fontes.setdefault(fonte.permalink(), fonte)
            novo_numero[n] = list(fontes).index(fonte.permalink()) + 1
        return f"[{novo_numero[n]}]"

    def citar(trecho: str) -> str:
        trecho = _CITACAO_EM_LISTA.sub(
            lambda lista: "".join(f"[{n.strip()}]" for n in lista.group(1).split(",")), trecho
        )
        return _CITACAO.sub(renumerar, trecho)

    # Dentro do diagrama, um nó `A[1]` não é citação: o bloco fica como veio (RF07).
    texto = "".join(
        segmento.bruto if segmento.diagrama else citar(segmento.bruto)
        for segmento in separar_diagramas(texto)
    )
    if fontes:
        return Resposta(texto, list(fontes.values()))
    # O modelo não citou: mostra o que foi consultado, para manter a fonte (RF12).
    consultadas: dict[str, Fonte] = {}
    for trecho in trechos:
        chunk = trecho.chunk
        fonte = chunk.fonte(ramos_padrao.get(chunk.origem, ""))
        consultadas.setdefault(fonte.permalink(), fonte)
    return Resposta(texto, list(consultadas.values()), fontes_citadas=False)
