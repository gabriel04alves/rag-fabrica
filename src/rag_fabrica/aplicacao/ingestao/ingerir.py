"""Caso de uso `ingerir`: código, documentação, issues, PRs e commits no índice.

Só o worker chama este caso de uso, porque só o worker escreve no índice. As
camadas seguem o ADR-0009: a coleta grava a camada bruta em disco; os ativos
da prata saem classificados e mascarados (`ativos.py`); o índice recebe os
chunks. Reprocessar refaz prata e índice só a partir do disco.

O progresso sai por um callback, para que o núcleo não conheça a fila
(SPEC-029): o worker grava em `jobs`, e a CLI imprime no terminal.
"""

import hashlib
import re
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, replace
from typing import Any

from rag_fabrica.aplicacao.ingestao.ativos import montar_ativos
from rag_fabrica.aplicacao.ingestao.chunking import JANELA_PADRAO, Janela, janelas_com_cabecalho
from rag_fabrica.dominio import (
    Ativo,
    Captura,
    Chunk,
    ClasseAtivo,
    DiferencaIndice,
    Discussao,
    Estimativa,
    EtapaIngestao,
    MensagemCommit,
    ProgressoIngestao,
    Repositorio,
    RepositorioIndexado,
    ResultadoIngestao,
    classificar_ramos,
    diferenca_do_indice,
)
from rag_fabrica.portas import (
    CatalogoRepositorios,
    Coletor,
    Embedder,
    Historico,
    Identidades,
    IndiceVetorial,
    Rastreador,
    Relogio,
)

Progresso = Callable[[ProgressoIngestao], None]

# Um lote de 100 textos é o lote do adaptador e a cota gratuita por minuto.
LOTE_PROGRESSO = 100


def _sem_progresso(_: ProgressoIngestao) -> None:
    pass


def identificacao(embedder: Embedder) -> dict[str, Any]:
    """O que registra o embedder de um índice: trocar a revisão é trocar de modelo (RNF03)."""
    return {"nome": embedder.nome, "revisao": embedder.revisao, "dimensao": embedder.dimensao}


def nome_colecao(repositorio: Repositorio, embedder: str, chunking: str) -> str:
    """Uma collection por repositório e configuração (ADR-0003).

    Trocar o embedding ou o chunking gera outro nome, e as configurações nunca
    se misturam numa collection.
    """
    slug = re.sub(r"[^a-z0-9]+", "-", f"{repositorio.owner}-{repositorio.nome}".lower())
    return f"repo-{slug.strip('-')}__{embedder}__{chunking}"


def selecionar_ramos(captura: Captura) -> Captura:
    """A captura só com os ramos do índice: principal, integração e os 5 em andamento mais recentes.

    Os ramos saem todos classificados, para o catálogo (ADR-0027). Cada versão
    de arquivo fica com os ramos do índice que a contêm; a que não está em
    nenhum sai. A versão sem ramos, de captura sem ramo conhecido, fica.
    """
    ramos = classificar_ramos(captura.ramos)
    no_indice = {r.nome for r in ramos if r.no_indice}
    arquivos = []
    for arquivo in captura.arquivos:
        if not arquivo.ramos:
            arquivos.append(arquivo)
        elif nomes := tuple(n for n in arquivo.ramos if n in no_indice):
            arquivos.append(replace(arquivo, ramos=nomes))
    return replace(captura, arquivos=arquivos, ramos=ramos)


class Ingerir:
    def __init__(
        self,
        coletor: Coletor,
        embedder: Embedder,
        indice: IndiceVetorial,
        catalogo: CatalogoRepositorios,
        relogio: Relogio,
        *,
        historico: Historico,
        rastreador: Rastreador,
        identidades: Identidades | None = None,
        janela: Janela = JANELA_PADRAO,
        lote_progresso: int = LOTE_PROGRESSO,
    ):
        self._coletor = coletor
        self._embedder = embedder
        self._indice = indice
        self._catalogo = catalogo
        self._relogio = relogio
        self._historico = historico
        self._rastreador = rastreador
        self._identidades = identidades
        self._janela = janela
        self._lote_progresso = lote_progresso

    def __call__(
        self, repositorio: Repositorio, reprocessar: bool = False, progresso: Progresso | None = None
    ) -> ResultadoIngestao:
        """Com `reprocessar`, não chama a rede: lê clone e JSON da camada bruta.

        `progresso` recebe o começo de cada etapa e cada lote embeddado.
        """
        avisar = progresso or _sem_progresso
        preparo = self._preparar(repositorio, atualizar=not reprocessar, avisar=avisar)
        chunks = preparo.chunks
        ramos = len(preparo.captura.ramos)
        colecao = nome_colecao(repositorio, self._embedder.nome, self._janela.nome)
        # Sem `reprocessar` e com a collection desta configuração, só a diferença vai ao
        # embedding; na primeira ingestão e com outro embedder ou chunking, a collection é refeita.
        diferenca = None if reprocessar else self._diferenca(colecao, chunks)
        a_embeddar = diferenca.precisa_de_embedding if diferenca else chunks
        # Um texto repetido (o mesmo conteúdo em outro caminho) é embeddado uma vez.
        textos = list(dict.fromkeys(c.texto for c in a_embeddar))
        vetores = []
        avisar(ProgressoIngestao(EtapaIngestao.EMBEDDING, ramos, 0, len(textos)))
        for inicio in range(0, len(textos), self._lote_progresso):
            vetores += self._embedder.embeddar_documentos(textos[inicio : inicio + self._lote_progresso])
            avisar(ProgressoIngestao(EtapaIngestao.EMBEDDING, ramos, len(vetores), len(textos)))
        vetor_do_texto = dict(zip(textos, vetores, strict=True))

        avisar(ProgressoIngestao(EtapaIngestao.INDICE, ramos, len(textos), len(textos)))
        if diferenca is None:
            # A collection é refeita: o que só estava em ramos que saíram não volta (expurgo, ADR-0027).
            self._indice.substituir(colecao, chunks, [vetor_do_texto[c.texto] for c in chunks])
        elif not diferenca.vazia:
            # O que sumiu da prata, como o ramo que saiu do conjunto, sai do índice com a diferença.
            self._indice.aplicar(colecao, diferenca, [vetor_do_texto[c.texto] for c in a_embeddar])
        sha_anterior = self._sha_anterior(repositorio)
        antes = self._no_indice_antes(repositorio)
        agora = [r.nome for r in preparo.captura.ramos if r.no_indice]

        indexado = RepositorioIndexado(
            repositorio=repositorio,
            sha=preparo.captura.sha,
            colecao=colecao,
            chunks_por_classe=dict(Counter(c.classe for c in chunks)),
            ingerido_em=self._relogio.agora(),
            ramos=preparo.captura.ramos,
        )
        self._catalogo.registrar_repositorio(indexado)
        return ResultadoIngestao(
            indexado=indexado,
            ativos_por_classe=dict(Counter(a.classe for a in preparo.ativos)),
            ativos_por_tipo=dict(Counter(a.tipo_fonte for a in preparo.ativos)),
            segredos_mascarados=preparo.segredos,
            discussoes_truncadas=sum(not d.completa for d in preparo.discussoes),
            parametros_indice=self._indice.configuracao(colecao),
            blobs_distintos=preparo.blobs_distintos,
            textos_embeddados=len(textos),
            arquivos_por_classe=preparo.arquivos_por_classe,
            commits_sem_handle=preparo.commits_sem_handle,
            embedder=identificacao(self._embedder),
            ramos_entraram=tuple(n for n in agora if n not in antes),
            ramos_sairam=tuple(n for n in antes if n not in agora),
            incremental=diferenca is not None,
            sha_anterior=sha_anterior if diferenca is not None else "",
            chunks_novos=len(diferenca.acrescentar) + len(diferenca.substituir) if diferenca else 0,
            chunks_atualizados=len(diferenca.atualizar) if diferenca else 0,
            chunks_removidos=len(diferenca.apagar) if diferenca else 0,
            chunks_inalterados=diferenca.inalterados if diferenca else 0,
        )

    def _diferenca(self, colecao: str, chunks: list[Chunk]) -> DiferencaIndice | None:
        """Nada quando a collection desta configuração não existe: a ingestão é completa."""
        try:
            antigos = self._indice.chunks(colecao)
        except LookupError:
            return None
        return diferenca_do_indice(antigos, chunks)

    def _sha_anterior(self, repositorio: Repositorio) -> str:
        anterior = next((r for r in self._catalogo.listar_repositorios() if r.repositorio == repositorio), None)
        return anterior.sha if anterior else ""

    def _no_indice_antes(self, repositorio: Repositorio) -> list[str]:
        """Os ramos que estavam no índice na ingestão anterior; nenhum na primeira."""
        anterior = next((r for r in self._catalogo.listar_repositorios() if r.repositorio == repositorio), None)
        return [r.nome for r in anterior.ramos if r.no_indice] if anterior else []

    def estimar(self, repositorio: Repositorio, atualizar: bool = True) -> Estimativa:
        """As contagens da ingestão sem chamar o embedding nem escrever no índice.

        Também conta os textos com todos os ramos, como no ADR-0017, para medir
        quanto a regra do ADR-0027 poupa.
        """
        preparo = self._preparar(repositorio, atualizar=atualizar, contar_todos_os_ramos=True)
        textos = set(c.texto for c in preparo.chunks)
        return Estimativa(
            ramos=len(preparo.captura.ramos),
            blobs_distintos=preparo.blobs_distintos,
            chunks=len(preparo.chunks),
            textos_a_embeddar=len(textos),
            caracteres=sum(map(len, textos)),
            ramos_no_indice=sum(r.no_indice for r in preparo.captura.ramos),
            textos_todos_os_ramos=preparo.textos_todos_os_ramos,
        )

    def _preparar(
        self,
        repositorio: Repositorio,
        atualizar: bool,
        avisar: Progresso = _sem_progresso,
        contar_todos_os_ramos: bool = False,
    ) -> "_Preparo":
        # As discussões vêm antes do clone: sem token, a falha chega antes do trabalho longo.
        avisar(ProgressoIngestao(EtapaIngestao.DISCUSSOES))
        discussoes = self._rastreador.discussoes(repositorio, atualizar=atualizar)
        avisar(ProgressoIngestao(EtapaIngestao.RAMOS))
        bruta = self._coletor.capturar(repositorio, atualizar=atualizar)
        captura = selecionar_ramos(bruta)
        ramos = len(captura.ramos)
        avisar(ProgressoIngestao(EtapaIngestao.HISTORICO, ramos))
        mensagens = self._historico.mensagens(repositorio)
        logins = self._logins(repositorio, mensagens, atualizar)

        avisar(ProgressoIngestao(EtapaIngestao.ATIVOS, ramos))
        ativos, segredos = montar_ativos(captura, discussoes, mensagens, logins)
        chunks = [chunk for ativo in ativos for chunk in self._chunks(repositorio, ativo)]
        if not chunks:
            raise ValueError(f"{repositorio.nome_completo}: nenhum ativo ingerível")
        sem_handle = sum(1 for m in mensagens if m.autor in logins and logins[m.autor] is None)
        textos_todos = 0
        if contar_todos_os_ramos:
            todos, _ = montar_ativos(replace(bruta, ramos=captura.ramos), discussoes, mensagens, logins)
            textos_todos = len({c.texto for ativo in todos for c in self._chunks(repositorio, ativo)})
        return _Preparo(captura, discussoes, ativos, segredos, chunks, sem_handle, textos_todos)

    def _logins(
        self, repositorio: Repositorio, mensagens: list[MensagemCommit], atualizar: bool
    ) -> dict[str, str | None]:
        """Login de cada autor opaco, pelo SHA de um commit dele (RF13, RNF04)."""
        if self._identidades is None:
            return {}
        representantes: dict[str, str] = {}
        for mensagem in mensagens:
            if mensagem.autor:
                representantes.setdefault(mensagem.autor, mensagem.sha)
        if not representantes:
            return {}
        por_sha = self._identidades.logins(repositorio, list(representantes.values()), atualizar=atualizar)
        return {autor: por_sha.get(sha) for autor, sha in representantes.items()}

    def _chunks(self, repositorio: Repositorio, ativo: Ativo) -> list[Chunk]:
        hash_ativo = hashlib.sha256(ativo.texto.encode("utf-8")).hexdigest()
        return [
            Chunk(
                repositorio=repositorio,
                caminho=ativo.caminho,
                classe=ativo.classe,
                sha=ativo.sha,
                linha_inicial=inicio,
                linha_final=fim,
                texto=texto,
                hash_ativo=hash_ativo,
                tipo_fonte=ativo.tipo_fonte,
                blob=ativo.blob,
                ramos=ativo.ramos,
                ramo=ativo.ramo,
                em_andamento=ativo.em_andamento,
                autores=ativo.autores,
                data=ativo.data,
            )
            for inicio, fim, texto in janelas_com_cabecalho(ativo.texto, self._janela, ativo.cabecalho)
        ]


@dataclass(frozen=True)
class _Preparo:
    """Prata e chunks de um repositório, antes do embedding."""

    captura: Captura
    discussoes: list[Discussao]
    ativos: list[Ativo]
    segredos: int
    chunks: list[Chunk]
    commits_sem_handle: int = 0
    textos_todos_os_ramos: int = 0  # só na estimativa: os textos sem a regra do ADR-0027

    @property
    def blobs_distintos(self) -> int:
        """Versões de arquivo que viraram ativo, pelo par caminho e blob."""
        return len({(a.caminho, a.blob) for a in self.ativos if a.tipo_fonte.e_arquivo})

    @property
    def arquivos_por_classe(self) -> dict[ClasseAtivo, int]:
        """Caminhos distintos por classe, que é o que a métrica do KM B2 conta como arquivo."""
        caminhos = {(a.caminho, a.classe) for a in self.ativos if a.tipo_fonte.e_arquivo}
        return dict(Counter(classe for _, classe in caminhos))
