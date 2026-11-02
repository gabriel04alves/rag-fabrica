"""Chunks, estado do índice e resultados da ingestão."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from rag_fabrica.dominio.ingestao.documentos import ORIGEM_DOCUMENTOS
from rag_fabrica.dominio.ingestao.fontes import Fonte, TipoFonte
from rag_fabrica.dominio.ingestao.inventario import Ramo
from rag_fabrica.dominio.ingestao.repositorio import Repositorio
from rag_fabrica.dominio.taxonomia import ClasseAtivo


@dataclass(frozen=True)
class Chunk:
    """Trecho indexado. O de documento não tem repositório nem SHA (RF04)."""

    repositorio: Repositorio | None
    caminho: str
    classe: ClasseAtivo
    sha: str
    linha_inicial: int
    linha_final: int
    texto: str
    hash_ativo: str
    tipo_fonte: TipoFonte
    blob: str = ""
    ramos: tuple[str, ...] = ()
    ramo: str = ""
    em_andamento: bool = False  # o arquivo só está em ramos em andamento (SPEC-043)
    autores: tuple[str, ...] = ()  # handles de quem mais mexeu no caminho (A5)
    data: str = ""  # `AAAA-MM-DD`, só dos A3, para o rótulo e a ordem cronológica
    # Só de documento; as linhas contam dentro da parte.
    documento_id: int | None = None
    documento: str = ""
    parte: int = 0
    rotulo_parte: str = ""
    documento_versao: int = 0  # a versão indexada, para o registro da consulta (RNF03)

    @property
    def origem(self) -> str:
        """O repositório ou, para todos os documentos, uma origem só (junção do RF06)."""
        return self.repositorio.nome_completo if self.repositorio else ORIGEM_DOCUMENTOS

    @property
    def id(self) -> str:
        """O blob entra no id: o mesmo caminho pode ter outra versão noutro ramo."""
        if self.documento_id is not None:
            return f"doc-{self.documento_id}:{self.parte}:{self.linha_inicial}-{self.linha_final}"
        versao = f"@{self.blob[:12]}" if self.blob else ""
        return f"{self.caminho}{versao}:{self.linha_inicial}-{self.linha_final}"

    def fonte(self, ramo_padrao: str = "") -> Fonte:
        """Sem o ramo padrão conhecido, a fonte fica sem ramo."""
        fora_do_padrao = bool(ramo_padrao) and self.ramo not in ("", ramo_padrao)
        return Fonte(
            repositorio=self.repositorio,
            caminho=self.caminho,
            sha=self.sha,
            linha_inicial=self.linha_inicial,
            linha_final=self.linha_final,
            classe=self.classe,
            tipo_fonte=self.tipo_fonte,
            ramo=self.ramo if fora_do_padrao else "",
            autores=self.autores,
            data=self.data,
            em_andamento=self.em_andamento,
            documento_id=self.documento_id,
            documento=self.documento,
            parte=self.parte,
            rotulo_parte=self.rotulo_parte,
        )


@dataclass(frozen=True)
class RepositorioIndexado:
    """Repositório já ingerido, com a collection onde estão seus chunks."""

    repositorio: Repositorio
    sha: str
    colecao: str
    chunks_por_classe: dict[ClasseAtivo, int]
    ingerido_em: datetime
    ramos: list["Ramo"] = field(default_factory=list)  # com as pontas (RNF03)


@dataclass(frozen=True)
class ResultadoIngestao:
    """O que uma ingestão registra em `jobs` (RNF02, RNF03)."""

    indexado: RepositorioIndexado
    ativos_por_classe: dict[ClasseAtivo, int]
    ativos_por_tipo: dict[TipoFonte, int]
    segredos_mascarados: int
    discussoes_truncadas: int
    parametros_indice: dict[str, Any]  # como o HNSW da collection (RNF03)
    blobs_distintos: int = 0  # versões de arquivo, pelo par caminho e blob
    # Caminhos distintos por classe: o arquivo, não a versão (métrica do KM B2).
    arquivos_por_classe: dict[ClasseAtivo, int] = field(default_factory=dict)
    textos_embeddados: int = 0  # o custo de embedding da ingestão
    commits_sem_handle: int = 0  # autor sem conta no GitHub ligada ao e-mail (RF13)
    embedder: dict[str, Any] = field(default_factory=dict)  # nome, revisão e dimensão (RNF03)
    # Os ramos que entraram no índice ou saíram dele desde a ingestão anterior (SPEC-043).
    ramos_entraram: tuple[str, ...] = ()
    ramos_sairam: tuple[str, ...] = ()
    # Sincronização incremental (SPEC-015): o SHA que a ingestão anterior indexou e o que mudou
    # no índice. Atualizados são os de texto mudado e os só de metadado.
    incremental: bool = False
    sha_anterior: str = ""
    chunks_novos: int = 0
    chunks_atualizados: int = 0
    chunks_removidos: int = 0
    chunks_inalterados: int = 0


@dataclass(frozen=True)
class Estimativa:
    """O custo de uma ingestão antes de embeddar (SPEC-024, pendência da cota)."""

    ramos: int
    blobs_distintos: int
    chunks: int
    textos_a_embeddar: int  # textos distintos, que é o que a cota conta
    caracteres: int  # dos textos distintos, para estimar tokens
    # A regra do ADR-0027 (SPEC-043): ramos que entram e os textos com todos os ramos.
    ramos_no_indice: int = 0
    textos_todos_os_ramos: int = 0
