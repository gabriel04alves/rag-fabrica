"""Entidades do domínio."""

import calendar
from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import TYPE_CHECKING, Any

from rag_fabrica.dominio.ingestao.documentos import ORIGEM_DOCUMENTOS, ROTA_DOCUMENTO
from rag_fabrica.dominio.taxonomia import ClasseAtivo

if TYPE_CHECKING:
    from rag_fabrica.dominio.resposta.agentes import Etapa
    from rag_fabrica.dominio.ingestao.inventario import Ramo


class TipoFonte(StrEnum):
    """De onde veio o ativo. Define o link da citação (RF12)."""

    CODIGO = "codigo"
    DOC = "doc"
    ISSUE = "issue"
    PR = "pr"
    COMMIT = "commit"
    AUTORIA = "autoria"  # resumo de quem trabalhou no repositório ou num diretório (A5)
    DOCUMENTO = "documento"  # enviado pelo admin, fora do GitHub (RF04)
    MAPA = "mapa"  # estrutura do repositório no ramo padrão: pastas, arquivos-chave, extensões (A1)
    LINHA_DO_TEMPO = "linha-do-tempo"  # atividade por mês num período, montada por regras (A3)

    @property
    def e_arquivo(self) -> bool:
        return self in (TipoFonte.CODIGO, TipoFonte.DOC)

    @property
    def tem_ramo(self) -> bool:
        """O que o filtro de ramo restringe: arquivo, commit e PR (SPEC-043); os demais são do repositório."""
        return self.e_arquivo or self in (TipoFonte.COMMIT, TipoFonte.PR)


@dataclass(frozen=True)
class Repositorio:
    owner: str
    nome: str

    @classmethod
    def de_nome_completo(cls, nome_completo: str) -> "Repositorio":
        partes = nome_completo.split("/")
        if len(partes) != 2 or not all(partes):
            raise ValueError(f"Repositório deve ser 'owner/nome': {nome_completo!r}")
        return cls(*partes)

    @property
    def nome_completo(self) -> str:
        return f"{self.owner}/{self.nome}"

    @property
    def url(self) -> str:
        return f"https://github.com/{self.nome_completo}"


@dataclass(frozen=True)
class Arquivo:
    """Uma versão de arquivo lida da camada bruta, antes da seleção.

    A identidade é o par caminho e blob: o mesmo arquivo igual em vários ramos
    vem uma vez só, com os ramos em que aparece (ADR-0017).
    """

    caminho: str
    conteudo: str
    blob: str = ""
    ramos: tuple[str, ...] = ()


@dataclass(frozen=True)
class Captura:
    """Estado de um repositório na camada bruta: os ramos e as versões de arquivo.

    O `sha` é a ponta do ramo padrão, que issues e PRs citam. A `arvore` tem
    os caminhos de todos os arquivos do ramo padrão, binários incluídos, para
    o mapa do repositório; vazia, não há mapa.
    """

    repositorio: Repositorio
    sha: str
    arquivos: list[Arquivo]
    ramos: list["Ramo"] = field(default_factory=list)
    arvore: tuple[str, ...] = ()


@dataclass(frozen=True)
class Comentario:
    """Comentário de issue ou PR. O de revisão traz o arquivo comentado."""

    corpo: str
    criado_em: datetime
    caminho: str | None = None
    autor: str | None = None  # login do GitHub; nulo se a conta foi apagada


@dataclass(frozen=True)
class Discussao:
    """Issue ou PR, com o login do GitHub de quem abriu (RF13, RNF04)."""

    tipo: TipoFonte
    numero: int
    titulo: str
    corpo: str
    estado: str
    criada_em: datetime
    comentarios: list[Comentario]
    # Falso quando a API tinha mais comentários do que a consulta trouxe.
    completa: bool = True
    autor: str | None = None  # login do GitHub
    # Nulas quando a camada bruta é anterior à SPEC-025 ou a discussão segue aberta.
    fechada_em: datetime | None = None
    integrada_em: datetime | None = None  # só de PR
    # Só de PR: o ramo de origem e o de destino (SPEC-043); a issue é do repositório, sem ramo.
    ramos: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if self.tipo not in (TipoFonte.ISSUE, TipoFonte.PR):
            raise ValueError(f"Discussão é issue ou PR, não {self.tipo}")

    @property
    def localizador(self) -> str:
        """Caminho da discussão no GitHub, que também é o caminho do ativo."""
        return f"{'issues' if self.tipo is TipoFonte.ISSUE else 'pull'}/{self.numero}"


@dataclass(frozen=True)
class MensagemCommit:
    """Mensagem de um commit. O autor é um id opaco, nunca o e-mail (RNF04)."""

    sha: str
    data: datetime
    mensagem: str
    arquivos: list[str]
    autor: str = ""  # hash do e-mail, feito no adaptador git
    ramos: tuple[str, ...] = ()  # os ramos do remoto que contêm o commit (SPEC-043)

    @property
    def localizador(self) -> str:
        return f"commit/{self.sha}"


@dataclass(frozen=True)
class Ativo:
    """Ativo da camada prata: classificado e com o texto já mascarado (RF15, RF18)."""

    tipo_fonte: TipoFonte
    classe: ClasseAtivo
    caminho: str  # arquivo, ou `issues/N`, `pull/N`, `commit/<sha>`
    sha: str
    texto: str
    # Repetido no início de cada chunk depois do primeiro, como "Issue #12: título".
    cabecalho: str = ""
    # Só de arquivo: o blob, os ramos que o contêm e o ramo cujo SHA é citado.
    blob: str = ""
    ramos: tuple[str, ...] = ()
    ramo: str = ""
    em_andamento: bool = False  # o arquivo só está em ramos em andamento (SPEC-043)
    autores: tuple[str, ...] = ()  # de arquivo e de commit, pelo handle (RF13)
    data: str = ""  # `AAAA-MM-DD`, só dos A3: abertura da discussão, data do commit, início do período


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
class Fonte:
    """Ativo citado numa resposta, com link permanente (RF12).

    O documento enviado não tem repositório: o link leva à página do app que
    mostra a parte citada.
    """

    repositorio: Repositorio | None
    caminho: str
    sha: str
    linha_inicial: int
    linha_final: int
    classe: ClasseAtivo
    tipo_fonte: TipoFonte
    ramo: str = ""  # só quando não é o padrão: código de outro ramo não parece o atual
    autores: tuple[str, ...] = ()  # handles do GitHub (RF13)
    data: str = ""  # `AAAA-MM-DD`, só dos A3
    em_andamento: bool = False  # o arquivo só está em ramos em andamento (SPEC-043)
    # Só de documento: o id, o nome, o número da parte e o rótulo dela.
    documento_id: int | None = None
    documento: str = ""
    parte: int = 0
    rotulo_parte: str = ""

    @property
    def origem(self) -> str:
        return self.repositorio.nome_completo if self.repositorio else ORIGEM_DOCUMENTOS

    def permalink(self) -> str:
        if self.tipo_fonte is TipoFonte.DOCUMENTO:
            return f"{ROTA_DOCUMENTO}?id={self.documento_id}&parte={self.parte}"
        assert self.repositorio is not None
        if self.tipo_fonte is TipoFonte.AUTORIA:
            # O histórico do diretório no SHA ingerido; sem diretório, o do repositório.
            diretorio = self.caminho.removeprefix("autoria").strip("/")
            return f"{self.repositorio.url}/commits/{self.sha}" + (f"/{diretorio}" if diretorio else "")
        if self.tipo_fonte is TipoFonte.MAPA:
            return f"{self.repositorio.url}/tree/{self.sha}"
        if self.tipo_fonte is TipoFonte.LINHA_DO_TEMPO:
            # Os commits do ramo padrão no período; o texto conta os de todos os ramos.
            inicio, fim = self._periodo()
            ano, mes = (int(p) for p in fim.split("-"))
            ultimo = calendar.monthrange(ano, mes)[1]
            return f"{self.repositorio.url}/commits/{self.sha}?since={inicio}-01&until={fim}-{ultimo:02d}"
        if not self.tipo_fonte.e_arquivo:
            # O caminho de issue, PR e commit já é o caminho no GitHub.
            return f"{self.repositorio.url}/{self.caminho}"
        return (
            f"{self.repositorio.url}/blob/{self.sha}/{self.caminho}"
            f"#L{self.linha_inicial}-L{self.linha_final}"
        )

    def rotulo(self) -> str:
        """Texto curto do link, sem o repositório."""
        numero = self.caminho.rsplit("/", 1)[-1]
        data = f", {self.data}" if self.data else ""
        match self.tipo_fonte:
            case TipoFonte.ISSUE:
                return f"issue #{numero}{data}"
            case TipoFonte.PR:
                return f"PR #{numero}{data}"
            case TipoFonte.COMMIT:
                return f"commit {numero[:7]}{data}"
            case TipoFonte.LINHA_DO_TEMPO:
                inicio, fim = self._periodo()
                return f"linha do tempo, {inicio}" + (f" a {fim}" if fim != inicio else "")
            case TipoFonte.AUTORIA:
                diretorio = self.caminho.removeprefix("autoria").strip("/")
                return f"autoria de {diretorio}/" if diretorio else "autoria do repositório"
            case TipoFonte.MAPA:
                return "mapa do repositório"
            case TipoFonte.DOCUMENTO:
                return f"{self.documento}, {self.rotulo_parte}" if self.rotulo_parte else self.documento
        rotulo = f"{self.caminho}, L{self.linha_inicial}–L{self.linha_final}"
        if not self.ramo:
            return rotulo
        return f"{rotulo} (ramo {self.ramo}{', em andamento' if self.em_andamento else ''})"

    def _periodo(self) -> tuple[str, str]:
        """Primeiro e último mês (`AAAA-MM`) do caminho `linha-do-tempo/<início>/<fim>`."""
        _, inicio, fim = self.caminho.split("/")
        return inicio, fim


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


@dataclass(frozen=True)
class Trecho:
    """Chunk recuperado, com a distância cosseno à pergunta."""

    chunk: Chunk
    distancia: float
    agente: str = ""  # no modo multiagente, o especialista que o recuperou (SPEC-039)


class OrigemAbstencao(StrEnum):
    """De onde veio a abstenção (RF14, revisão da SPEC-007)."""

    LIMIAR = "limiar"  # nenhum trecho abaixo do limiar do perfil; o LLM não foi chamado
    MODELO = "modelo"  # o modelo abriu a resposta com o marcador de falta de evidência
    POLITICA = "politica"  # o modelo recusou a pergunta por um tema que a política proíbe (SPEC-017)


@dataclass(frozen=True)
class Resposta:
    texto: str
    fontes: list[Fonte]
    # Falso quando o modelo não citou nada e as fontes são os trechos consultados.
    fontes_citadas: bool = True
    abstencao: bool = False  # sem evidência que responda (RF14)
    origem_abstencao: OrigemAbstencao | None = None
    autores_sugeridos: tuple[str, ...] = ()  # na abstenção, quem trabalhou na área (RF14)
    consulta_id: int | None = None  # a linha de `consultas`, para o feedback (RF17)


@dataclass(frozen=True)
class Geracao:
    """Texto gerado e tokens gastos, quando o provedor informa (RF16)."""

    texto: str
    tokens_entrada: int | None = None
    tokens_saida: int | None = None


@dataclass(frozen=True)
class Consulta:
    """Registro de uma pergunta, respondida ou não (RF16, RNF03, RNF04, RNF09)."""

    pergunta: str
    repositorios: list[str]
    trechos: list[Trecho]
    modelo: str
    latencia_ms: int
    criada_em: datetime = field(compare=False)
    usuario: str = ""  # id pseudônimo, nunca o e-mail (RNF04)
    perfil_versao: int | None = None
    embedder: str = ""  # o modelo que gerou o índice consultado
    embedder_revisao: str | None = None  # a revisão fixa dos pesos (SPEC-032)
    embedder_dimensao: int | None = None
    resposta: Resposta | None = None
    tokens_entrada: int | None = None
    tokens_saida: int | None = None
    erro: str | None = None  # a falha também fica registrada (KM B4)
    projeto_id: int | None = None
    projeto: str | None = None  # o nome na hora da consulta: projetos podem ser renomeados
    conversa_id: int | None = None
    pergunta_reescrita: str | None = None  # a pergunta autônoma que foi à busca (RF06)
    # Desde a SPEC-039: o modo que respondeu e o rastro do modo multiagente (RNF03).
    modo: str | None = None  # um `ModoResposta`
    plano: dict[str, Any] | None = None
    veredito: str | None = None  # uma `SituacaoVeredito`
    chamadas: int | None = None
    instrucoes_hash: str | None = None
    marcas_gerais: int | None = None  # marcas [geral] da resposta (ADR-0026)
    # Desde a SPEC-044: o ramo que a pergunta nomeia e onde estava o conteúdo.
    ramo: str | None = None
    ramo_situacao: str | None = None  # uma `SituacaoRamo`
    etapas: list["Etapa"] = field(default_factory=list)
