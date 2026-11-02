"""Portas: o que o núcleo espera do mundo externo (ADR-0005).

Cada porta é um `Protocol`; os adaptadores a implementam, e os testes usam
fakes em memória.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Protocol, runtime_checkable

from rag_fabrica.dominio import (
    AgendaSincronizacao,
    Captura,
    Chunk,
    ClasseAtivo,
    Commit,
    Consulta,
    ConsultaRegistrada,
    Conversa,
    DiferencaIndice,
    Discussao,
    Discussoes,
    Documento,
    Feedback,
    FormatoDocumento,
    Geracao,
    Job,
    LinhaInventario,
    Mensagem,
    MensagemCommit,
    MetadadosRepositorio,
    Papel,
    ParametrosPerfil,
    Parte,
    Perfil,
    ProgressoIngestao,
    Projeto,
    ProvedorGeracao,
    Ramo,
    Repositorio,
    RepositorioIndexado,
    TipoJob,
    Trecho,
    TipoFonte,
    VersaoDocumento,
    UsuarioCadastrado,
    Visibilidade,
    StatusJob,
)
from rag_fabrica.dominio.resposta.depuracao import EventoDepuracao

Vetor = list[float]


@runtime_checkable
class Coletor(Protocol):
    """Traz um repositório para a camada bruta e lê seus arquivos de texto."""

    def capturar(self, repositorio: Repositorio, atualizar: bool = True) -> Captura:
        """Sem `atualizar`, lê só a camada bruta, sem rede (ADR-0009)."""
        ...


@runtime_checkable
class Historico(Protocol):
    """Commits de um repositório já capturado na camada bruta."""

    def commits(self, repositorio: Repositorio) -> list[Commit]:
        """Commits de todos os ramos, sem repetir, com o autor como id opaco (RNF04)."""
        ...

    def mensagens(self, repositorio: Repositorio) -> list[MensagemCommit]:
        """Mensagens de todos os ramos, sem merges e sem repetir (ADR-0017)."""
        ...

    def ramos(self, repositorio: Repositorio) -> list[Ramo]: ...


@runtime_checkable
class Organizacao(Protocol):
    """Metadados da organização no GitHub, para o inventário (KM B2)."""

    def listar_repositorios(self, org: str) -> list[MetadadosRepositorio]: ...

    def contar_discussoes(self, repositorio: Repositorio, minimo: int) -> Discussoes:
        """Issues e PRs com `minimo` comentários ou mais, contando os de revisão."""
        ...


@runtime_checkable
class Rastreador(Protocol):
    """Issues e PRs de um repositório, a classe A3 (RF15)."""

    def discussoes(self, repositorio: Repositorio, atualizar: bool = True) -> list[Discussao]:
        """Com `atualizar`, consulta a API e grava o bruto em disco; sem, lê só do disco (ADR-0009)."""
        ...


@runtime_checkable
class Identidades(Protocol):
    """Login do GitHub do autor de cada commit, sem e-mail (RF13, RNF04)."""

    def logins(
        self, repositorio: Repositorio, shas: Sequence[str], atualizar: bool = True
    ) -> dict[str, str | None]:
        """Nulo para quem não tem conta ligada. Sem `atualizar`, lê só a camada bruta (ADR-0009)."""
        ...


@runtime_checkable
class Embedder(Protocol):
    @property
    def nome(self) -> str:
        """Modelo e dimensão, usados no nome da collection."""
        ...

    @property
    def revisao(self) -> str:
        """Versão fixa dos pesos; num modelo de API, o próprio id do modelo (RNF03)."""
        ...

    @property
    def dimensao(self) -> int: ...

    def embeddar_documentos(self, textos: Sequence[str]) -> list[Vetor]: ...

    def embeddar_consulta(self, texto: str) -> Vetor: ...


@runtime_checkable
class IndiceVetorial(Protocol):
    def substituir(
        self, colecao: str, chunks: Sequence[Chunk], vetores: Sequence[Vetor]
    ) -> None:
        """Recria a collection com estes chunks. Só o worker chama."""
        ...

    def chunks(self, colecao: str) -> list[Chunk]:
        """Todos os chunks que a collection guarda; `LookupError` se ela não existe (SPEC-015)."""
        ...

    def aplicar(self, colecao: str, diferenca: DiferencaIndice, vetores: Sequence[Vetor]) -> None:
        """Apaga, acrescenta, substitui e atualiza o metadado, sem refazer a collection.

        `vetores` acompanha `diferenca.precisa_de_embedding`, na mesma ordem; o que só
        mudou de metadado mantém o vetor que já tem. Só o worker chama.
        """
        ...

    def remover(self, colecao: str) -> None:
        """Apaga a collection, se existe. Só o worker chama."""
        ...

    def remover_documento(self, colecao: str, documento_id: int) -> None:
        """Tira os chunks do documento da collection de documentos. Só o worker chama."""
        ...

    def gravar_documento(
        self, colecao: str, documento_id: int, chunks: Sequence[Chunk], vetores: Sequence[Vetor]
    ) -> None:
        """Troca só os chunks deste documento na collection de documentos. Só o worker chama."""
        ...

    def buscar(
        self,
        colecao: str,
        vetor: Vetor,
        k: int,
        documentos: Sequence[int] | None = None,
        tipos: Sequence[TipoFonte] | None = None,
        ramo: str | None = None,
        em_andamento: bool | None = None,
    ) -> list[Trecho]:
        """Os k trechos mais próximos, em ordem crescente de distância cosseno.

        Com `documentos`, só os chunks desses documentos (RF04): a collection de
        documentos é uma só, e o projeto da conversa escolhe quais valem. Com
        `tipos`, só os chunks desses tipos de fonte: a busca por classe de cada
        especialista (SPEC-039). Com `ramo`, arquivo, commit e PR precisam
        trazê-lo em `ramos`; os outros tipos não guardam ramo e passam (SPEC-044,
        SPEC-043). Com `em_andamento` falso, saem os arquivos que só estão em
        ramos em andamento; verdadeiro, ficam só eles (SPEC-043). Só vale nas
        collections de repositório.
        """
        ...

    def por_tipo(self, colecao: str, tipo: TipoFonte) -> list[Chunk]:
        """Todos os chunks de um tipo, em ordem de linha, fora da busca por semelhança.

        Generaliza o `mapa`: o mapa e a linha do tempo inteira são ferramentas de
        leitura do modo multiagente (SPEC-039).
        """
        ...

    def mapa(self, colecao: str) -> list[Chunk]:
        """Os chunks do mapa do repositório, em ordem de linha; vazio sem mapa.

        Vão para o contexto de toda resposta, fora da busca por semelhança (SPEC-038).
        """
        ...

    def configuracao(self, colecao: str) -> dict[str, Any]:
        """Parâmetros fixos do índice da collection, como o HNSW, para registro (RNF03)."""
        ...


@runtime_checkable
class Gerador(Protocol):
    def gerar(
        self, instrucoes: str, conteudo: str, modelo: str, temperatura: float, formato_json: bool = False
    ) -> Geracao:
        """Modelo e temperatura vêm do perfil ativo, a cada chamada (RF09, ADR-0021).

        Com `formato_json`, o provedor é pedido a devolver um objeto JSON, como o
        plano e o veredito do modo multiagente (SPEC-039).
        """
        ...


@dataclass(frozen=True)
class ModeloEscolhido:
    """O gerador e o modelo de um nível de esforço (SPEC-039, ADR-0025)."""

    gerador: Gerador
    modelo: str  # o nome que vai ao provedor
    identificador: str  # `provedor:modelo`, para o registro (RNF03)


class ProvedorIndisponivel(RuntimeError):
    """O provedor não respondeu depois das repetições: sobrecarga (5xx), 429 ou cota diária.

    Os adaptadores de geração a levantam; o núcleo então tenta o próximo
    modelo da cadeia do papel (SPEC-042, ADR-0028). A mensagem leva o provedor,
    o status e o modelo, nunca chave nem corpo da resposta (RNF05).
    """


@dataclass(frozen=True)
class CadeiaModelos:
    """Os modelos de um papel, na ordem de tentativa (SPEC-042, ADR-0028)."""

    modelos: tuple[ModeloEscolhido, ...]

    def __post_init__(self):
        if not self.modelos:
            raise ValueError("A cadeia precisa de ao menos um modelo")

    @property
    def principal(self) -> ModeloEscolhido:
        return self.modelos[0]


@runtime_checkable
class ProvedoresGeracao(Protocol):
    """Os provedores de geração que a composição conhece, com a chave já entregue (SPEC-026, ADR-0018)."""

    def disponiveis(self) -> list[ProvedorGeracao]:
        """Cada provedor, com a variável da chave e se ela existe; nunca o valor (RNF05)."""
        ...

    def modelo(self, identificador: str) -> ModeloEscolhido:
        """O gerador e o modelo de `provedor:modelo`.

        Recusa com `ValueError` o provedor desconhecido ou sem chave, dizendo a variável que falta.
        """
        ...


@runtime_checkable
class Observador(Protocol):
    """Quem acompanha os passos de uma pergunta no modo desenvolvedor (SPEC-039).

    É chamado de mais de uma thread: os especialistas rodam em paralelo.
    """

    def __call__(self, evento: EventoDepuracao) -> None: ...


@runtime_checkable
class Catalogo(Protocol):
    def registrar_repositorio(self, indexado: RepositorioIndexado) -> None: ...

    def listar_repositorios(self) -> list[RepositorioIndexado]: ...

    def pausar(self, repositorio: Repositorio, pausado: bool) -> None: ...

    def pausados(self) -> set[Repositorio]: ...

    def remover_repositorio(self, repositorio: Repositorio) -> str | None:
        """Tira o repositório do índice, dos projetos e da pausa; devolve a collection que havia."""
        ...

    def registrar_consulta(self, consulta: Consulta) -> int:
        """Grava a consulta e devolve o id da linha, ao qual o feedback se liga (RF17)."""
        ...

    def listar_consultas(self, desde: datetime | None) -> list[ConsultaRegistrada]:
        """Consultas criadas a partir de `desde`, ou todas; só leitura (RF16)."""
        ...

    def salvar_inventario(self, linhas: Sequence[LinhaInventario]) -> None:
        """Substitui o levantamento anterior."""
        ...

    def listar_inventario(self) -> list[LinhaInventario]: ...

    def criar_projeto(self, nome: str, criado_em: datetime) -> Projeto:
        """Levanta `ValueError` se o nome já existe."""
        ...

    def associar(self, projeto_id: int, repositorios: Sequence[Repositorio]) -> None:
        """Substitui os repositórios do projeto."""
        ...

    def renomear_projeto(self, projeto_id: int, nome: str) -> None:
        """Levanta `ValueError` se o nome já existe."""
        ...

    def remover_projeto(self, projeto_id: int) -> None:
        """Desfaz as associações do projeto; repositórios e índice ficam intactos."""
        ...

    def definir_acesso(
        self, projeto_id: int, visibilidade: Visibilidade, membros: Sequence[str]
    ) -> None:
        """Troca a visibilidade e substitui os membros pelos e-mails dados (ADR-0016).

        Levanta `ValueError` se um e-mail não está em `usuarios`.
        """
        ...

    def listar_projetos(self) -> list[Projeto]:
        """Com a visibilidade e os membros de cada projeto."""
        ...


@runtime_checkable
class Fila(Protocol):
    """A tabela `jobs` (RF02, RNF02)."""

    def enfileirar(
        self, tipo: TipoJob, parametros: dict[str, Any], solicitado_por: str, criado_em: datetime
    ) -> Job: ...

    def proximo(self, iniciado_em: datetime) -> Job | None:
        """Reserva o job pendente mais antigo, ou `None` se a fila está vazia ou o limite de execuções simultâneas foi atingido."""
        ...

    def concluir(self, job_id: int, resultado: dict[str, Any], concluido_em: datetime) -> None: ...

    def falhar(self, job_id: int, erro: str, concluido_em: datetime) -> None: ...

    def registrar_progresso(self, job_id: int, progresso: ProgressoIngestao, em: datetime) -> None:
        """Grava o último progresso de um job em execução; num job encerrado, não faz nada.

        Só o worker chama (SPEC-029). Encerrar o job não apaga o progresso.
        """
        ...

    def interromper_executando(self, concluido_em: datetime) -> int:
        """Marca como erro os jobs que ficaram em execução; devolve quantos."""
        ...

    def contar(self) -> dict[StatusJob, int]:
        """Quantos jobs estão pendentes e quantos em execução; o status sem job não aparece."""
        ...

    def obter(self, job_id: int) -> Job: ...

    def listar(self, limite: int) -> list[Job]:
        """Os mais recentes primeiro."""
        ...

    def ultimos_por_repositorio(self) -> dict[str, Job]:
        """O job mais recente de cada repositório, pelo nome completo."""
        ...

    def ultimos_por_documento(self) -> dict[int, Job]:
        """O job mais recente de cada documento, pelo id."""
        ...


@runtime_checkable
class Conversas(Protocol):
    """Conversas do chat e suas mensagens (RF06). O dono é conferido no núcleo."""

    def criar(
        self,
        usuario: str,
        projeto_id: int,
        projeto: str,
        repositorios: Sequence[Repositorio],
        titulo: str,
        criada_em: datetime,
    ) -> Conversa: ...

    def obter(self, conversa_id: int) -> Conversa | None: ...

    def listar(self, usuario: str) -> list[Conversa]:
        """As do usuário, as mais recentes primeiro."""
        ...

    def acrescentar(self, conversa_id: int, mensagens: Sequence[Mensagem]) -> None: ...

    def mensagens(self, conversa_id: int) -> list[Mensagem]:
        """Na ordem em que foram gravadas."""
        ...


@runtime_checkable
class Feedbacks(Protocol):
    """A tabela `feedback`, um voto por consulta (RF17). O dono é conferido no núcleo."""

    def dono(self, consulta_id: int) -> str | None:
        """O id pseudônimo de quem fez a consulta, ou `None` se ela não existe."""
        ...

    def gravar(self, feedback: Feedback) -> None:
        """Cria o voto da consulta ou troca o que havia."""
        ...

    def retirar(self, consulta_id: int) -> None: ...

    def da_conversa(self, conversa_id: int) -> dict[int, Feedback]:
        """Os votos das consultas da conversa, pelo id da consulta."""
        ...


@runtime_checkable
class Perfis(Protocol):
    """Versões do perfil, imutáveis (RF09, RNF03)."""

    def ativo(self) -> Perfil | None:
        """A versão mais recente, ou `None` antes da semente."""
        ...

    def obter(self, versao: int) -> Perfil | None:
        """Uma versão fixa, como a da rodada de avaliação (RF19, SPEC-026)."""
        ...

    def criar_versao(self, parametros: ParametrosPerfil, criado_em: datetime) -> Perfil:
        """Grava a versão seguinte; as anteriores nunca mudam."""
        ...

    def listar(self) -> list[Perfil]:
        """Da mais antiga à mais recente."""
        ...


@runtime_checkable
class Agenda(Protocol):
    """A agenda da sincronização, uma linha só (SPEC-015, RF03)."""

    def obter(self) -> AgendaSincronizacao:
        """Desligada, de 24 h, enquanto o admin não configura."""
        ...

    def salvar(self, agenda: AgendaSincronizacao) -> None: ...

    def registrar_execucao(self, quando: datetime) -> None:
        """Marca a última execução, de onde o intervalo conta; não mexe no resto."""
        ...


@runtime_checkable
class Pseudonimizador(Protocol):
    """Id estável e opaco do usuário para o log (RNF04)."""

    def pseudonimo(self, id_usuario: str) -> str: ...


@runtime_checkable
class Usuarios(Protocol):
    """A tabela `usuarios`: e-mail, papel, ativo e consentimento (RF11, RNF04)."""

    def obter(self, email: str) -> UsuarioCadastrado | None: ...

    def listar(self) -> list[UsuarioCadastrado]:
        """Em ordem de e-mail."""
        ...

    def salvar(self, email: str, papel: Papel, ativo: bool, em: datetime) -> UsuarioCadastrado:
        """Cria ou altera; numa conta existente, mantém a criação e o consentimento."""
        ...

    def registrar_consentimento(self, email: str, versao: int, em: datetime) -> None: ...


@runtime_checkable
class Documentos(Protocol):
    """As tabelas `documentos` e `documentos_projetos` (RF04)."""

    def registrar(
        self,
        nome: str,
        formato: FormatoDocumento,
        classe: ClasseAtivo,
        hash: str,
        tamanho: int,
        enviado_em: datetime,
        descricao: str = "",
    ) -> Documento:
        """Grava a versão 1. Levanta `ValueError` se já há documento com o hash."""
        ...

    def registrar_versao(
        self, documento_id: int, formato: FormatoDocumento, hash: str, tamanho: int, enviada_em: datetime
    ) -> Documento:
        """Versão seguinte do mesmo documento; id, nome, classe e vínculos ficam.

        Levanta `ValueError` se outro documento já tem o hash.
        """
        ...

    def versoes(self, documento_id: int) -> list[VersaoDocumento]:
        """Da primeira à atual."""
        ...

    def atualizar_descricao(self, documento_id: int, descricao: str) -> None: ...

    def remover(self, documento_id: int) -> None:
        """Apaga o documento, as versões e os vínculos."""
        ...

    def obter(self, documento_id: int) -> Documento | None: ...

    def por_hash(self, hash: str) -> Documento | None: ...

    def listar(self, projeto_id: int | None = None) -> list[Documento]:
        """Os do projeto, ou todos; em ordem de nome."""
        ...

    def vincular(self, documento_id: int, projeto_id: int) -> None:
        """Sem efeito se o vínculo já existe."""
        ...

    def desvincular(self, documento_id: int, projeto_id: int) -> None: ...

    def registrar_indexacao(
        self, documento_id: int, colecao: str, partes: int, chunks: int, em: datetime
    ) -> None: ...


@runtime_checkable
class ArmazemDocumentos(Protocol):
    """O original e as partes mascaradas, em disco, pelo hash (ADR-0009)."""

    def guardar_original(self, hash: str, formato: FormatoDocumento, conteudo: bytes) -> None: ...

    def ler_original(self, hash: str, formato: FormatoDocumento) -> bytes: ...

    def guardar_partes(self, hash: str, partes: Sequence[Parte]) -> None:
        """Só o texto já mascarado (RF18): é o que a página do documento mostra."""
        ...

    def ler_partes(self, hash: str) -> list[Parte]:
        """Vazio antes da indexação."""
        ...

    def apagar(self, hash: str, formato: FormatoDocumento) -> None:
        """Apaga o original e as partes desta versão; o que não existe já está apagado."""
        ...


@runtime_checkable
class Extrator(Protocol):
    """Texto de um documento, em partes: página do PDF, seção do DOCX e do Markdown."""

    def extrair(self, formato: FormatoDocumento, conteudo: bytes) -> list[Parte]:
        """Levanta `FormatoRecusado` se o arquivo não se lê no formato."""
        ...


@runtime_checkable
class Relogio(Protocol):
    def agora(self) -> datetime: ...

    def segundos(self) -> float:
        """Relógio monotônico, para medir latência."""
        ...


__all__ = [
    "ArmazemDocumentos",
    "Catalogo",
    "Coletor",
    "Conversas",
    "Documentos",
    "Embedder",
    "Extrator",
    "Fila",
    "Gerador",
    "Historico",
    "Identidades",
    "IndiceVetorial",
    "ModeloEscolhido",
    "Organizacao",
    "Perfis",
    "ProvedoresGeracao",
    "Agenda",
    "Pseudonimizador",
    "Rastreador",
    "Observador",
    "Relogio",
    "Usuarios",
    "Vetor",
]
