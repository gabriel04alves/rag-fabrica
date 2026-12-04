"""Fakes em memória das portas, para testar o núcleo sem rede."""

import hashlib
import math
import re
from collections import Counter
from collections.abc import Sequence
from dataclasses import replace
from datetime import UTC, datetime

from rag_fabrica.dominio import (
    Compartilhamento,
    FilaCheia,
    AgendaSincronizacao,
    Arquivo,
    Captura,
    ClasseAtivo,
    Chunk,
    Commit,
    Consentimento,
    Consulta,
    ConsultaRegistrada,
    Conversa,
    Discussao,
    Discussoes,
    Documento,
    Feedback,
    FormatoDocumento,
    VersaoDocumento,
    Geracao,
    Job,
    LinhaInventario,
    MensagemCommit,
    MetadadosRepositorio,
    ParametrosPerfil,
    Parte,
    Perfil,
    Projeto,
    ProvedorGeracao,
    Ramo,
    Repositorio,
    RepositorioIndexado,
    StatusJob,
    TipoFonte,
    Trecho,
    UsuarioCadastrado,
)
from rag_fabrica.portas import ModeloEscolhido

REPO = Repositorio("fabrica-ifc", "portal")


def chunk(
    caminho: str,
    texto: str,
    classe: ClasseAtivo = ClasseAtivo.CODIGO,
    tipo_fonte: TipoFonte | None = None,
) -> Chunk:
    if tipo_fonte is None:
        tipo_fonte = TipoFonte.DOC if classe is ClasseAtivo.DOCUMENTACAO else TipoFonte.CODIGO
    return Chunk(
        repositorio=REPO,
        caminho=caminho,
        classe=classe,
        sha="sha1",
        linha_inicial=1,
        linha_final=texto.count("\n") + 1,
        texto=texto,
        hash_ativo="h-" + caminho,
        tipo_fonte=tipo_fonte,
    )


def chunk_documento(
    documento_id: int,
    texto: str,
    parte: int = 1,
    nome: str = "Manual.pdf",
    classe: ClasseAtivo = ClasseAtivo.DOCUMENTACAO,
) -> Chunk:
    return Chunk(
        repositorio=None,
        caminho=nome,
        classe=classe,
        sha="",
        linha_inicial=1,
        linha_final=texto.count("\n") + 1,
        texto=texto,
        hash_ativo=f"h-doc-{documento_id}",
        tipo_fonte=TipoFonte.DOCUMENTO,
        documento_id=documento_id,
        documento=nome,
        parte=parte,
        rotulo_parte=f"p. {parte}",
    )


RAMOS = [
    Ramo("main", datetime(2026, 3, 1, tzinfo=UTC), padrao=True, sha="ponta-main"),
    Ramo("dev", datetime(2026, 3, 20, tzinfo=UTC), sha="ponta-dev"),
]


def _blob(caminho: str, conteudo: str) -> str:
    return "blob-" + hashlib.sha1(f"{caminho}\0{conteudo}".encode()).hexdigest()


def versoes(por_ramo: dict[str, dict[str, str]]) -> list[Arquivo]:
    """Os pares caminho e conteúdo de cada ramo, juntos como o `ColetorGit` junta."""
    ramos_da_versao: dict[tuple[str, str], list[str]] = {}
    for ramo, arquivos in sorted(por_ramo.items()):
        for caminho, conteudo in arquivos.items():
            ramos_da_versao.setdefault((caminho, conteudo), []).append(ramo)
    return [
        Arquivo(c, t, _blob(c, t), tuple(r))
        for (c, t), r in sorted(ramos_da_versao.items())
    ]


class ColetorFalso:
    """Sem `por_ramo`, um só ramo implícito, como antes da SPEC-024."""

    def __init__(
        self,
        arquivos: dict[str, str] | None = None,
        sha: str = "sha1",
        *,
        por_ramo: dict[str, dict[str, str]] | None = None,
        ramos: list[Ramo] | None = None,
        arvore: tuple[str, ...] = (),
    ):
        self.arquivos = arquivos or {}
        self.arvore = arvore
        self.sha = sha
        self.por_ramo = por_ramo
        self.ramos = ramos if ramos is not None else (RAMOS if por_ramo else [])
        self.atualizacoes: list[bool] = []

    def capturar(self, repositorio: Repositorio, atualizar: bool = True) -> Captura:
        self.atualizacoes.append(atualizar)
        if self.por_ramo is None:
            arquivos = [Arquivo(c, t, _blob(c, t)) for c, t in self.arquivos.items()]
            sha = self.sha
        else:
            arquivos = versoes(self.por_ramo)
            sha = next(r.sha for r in self.ramos if r.padrao)
        return Captura(repositorio=repositorio, sha=sha, arquivos=arquivos, ramos=self.ramos, arvore=self.arvore)


class RastreadorFalso:
    def __init__(self, discussoes: list[Discussao] | None = None):
        self.lista = discussoes or []
        self.atualizacoes: list[bool] = []

    def discussoes(self, repositorio: Repositorio, atualizar: bool = True) -> list[Discussao]:
        self.atualizacoes.append(atualizar)
        return self.lista


def sem_a3() -> dict:
    """Argumentos do `Ingerir` para um repositório sem issues, PRs nem commits."""
    return {"historico": HistoricoFalso({}), "rastreador": RastreadorFalso()}


class EmbedderFalso:
    """Saco de palavras com hash: textos com palavras em comum ficam próximos."""

    DIMENSAO = 64

    def __init__(self):
        self.lotes: list[int] = []

    @property
    def nome(self) -> str:
        return "falso-64"

    @property
    def revisao(self) -> str:
        return "falso"

    @property
    def dimensao(self) -> int:
        return self.DIMENSAO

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
        self.aplicacoes: list = []  # (colecao, diferenca) de cada `aplicar`

    def substituir(self, colecao, chunks, vetores) -> None:
        self.colecoes[colecao] = list(zip(chunks, vetores, strict=True))

    def configuracao(self, colecao) -> dict:
        return {"hnsw": {"space": "cosine"}}

    def chunks(self, colecao) -> list[Chunk]:
        if colecao not in self.colecoes:
            raise LookupError(f"Collection inexistente: {colecao}")
        return [c for c, _ in self.colecoes[colecao]]

    def aplicar(self, colecao, diferenca, vetores) -> None:
        self.aplicacoes.append((colecao, diferenca))
        atuais = dict((c.id, (c, v)) for c, v in self.colecoes[colecao])
        for id_ in diferenca.apagar:
            atuais.pop(id_, None)
        for chunk, vetor in zip(diferenca.precisa_de_embedding, vetores, strict=True):
            atuais[chunk.id] = (chunk, vetor)
        for chunk in diferenca.regravar_metadado:
            atuais[chunk.id] = (chunk, atuais[chunk.id][1])
        self.colecoes[colecao] = list(atuais.values())

    def remover(self, colecao) -> None:
        self.colecoes.pop(colecao, None)

    def remover_documento(self, colecao, documento_id) -> None:
        if colecao in self.colecoes:
            self.colecoes[colecao] = [(c, v) for c, v in self.colecoes[colecao] if c.documento_id != documento_id]

    def gravar_documento(self, colecao, documento_id, chunks, vetores) -> None:
        outros = [(c, v) for c, v in self.colecoes.get(colecao, []) if c.documento_id != documento_id]
        self.colecoes[colecao] = outros + list(zip(chunks, vetores, strict=True))

    def mapa(self, colecao) -> list[Chunk]:
        return self.por_tipo(colecao, TipoFonte.MAPA)

    def por_tipo(self, colecao, tipo) -> list[Chunk]:
        chunks = [c for c, _ in self.colecoes.get(colecao, []) if c.tipo_fonte is tipo]
        return sorted(chunks, key=lambda c: c.linha_inicial)

    def buscar(self, colecao, vetor, k, documentos=None, tipos=None, ramo=None, em_andamento=None) -> list[Trecho]:
        trechos = [
            Trecho(c, 1.0 - sum(a * b for a, b in zip(v, vetor, strict=True)))
            for c, v in self.colecoes.get(colecao, [])
            if (documentos is None or c.documento_id in documentos)
            and (tipos is None or c.tipo_fonte in tipos)
            and (ramo is None or not c.tipo_fonte.tem_ramo or ramo in c.ramos)
            and (em_andamento is None or c.em_andamento is em_andamento)
        ]
        return sorted(trechos, key=lambda t: t.distancia)[:k]


class GeradorFalso:
    def __init__(self, resposta: str):
        self.resposta = resposta
        self.erro: Exception | None = None
        self.chamadas: list[tuple[str, str, str, float]] = []
        self.formatos_json: list[bool] = []

    def gerar(
        self, instrucoes: str, conteudo: str, modelo: str, temperatura: float, formato_json: bool = False
    ) -> Geracao:
        self.chamadas.append((instrucoes, conteudo, modelo, temperatura))
        self.formatos_json.append(formato_json)
        if self.erro:
            raise self.erro
        return Geracao(self.resposta, tokens_entrada=100, tokens_saida=20)


class CatalogoFalso:
    def __init__(self):
        self.repositorios: dict[str, RepositorioIndexado] = {}
        self.consultas: list[Consulta] = []
        self.feedback: dict[int, Feedback] = {}  # a tabela `feedback`, pelo id da consulta
        self.inventario: list[LinhaInventario] = []
        self.projetos: dict[int, Projeto] = {}
        self._pausados: set[Repositorio] = set()

    def registrar_repositorio(self, indexado: RepositorioIndexado) -> None:
        self.repositorios[indexado.repositorio.nome_completo] = indexado

    def listar_repositorios(self) -> list[RepositorioIndexado]:
        return list(self.repositorios.values())

    def pausar(self, repositorio: Repositorio, pausado: bool) -> None:
        (self._pausados.add if pausado else self._pausados.discard)(repositorio)

    def pausados(self) -> set[Repositorio]:
        return set(self._pausados)

    def remover_repositorio(self, repositorio: Repositorio) -> str | None:
        self._pausados.discard(repositorio)
        for projeto in self.projetos.values():
            self.associar(projeto.id, [r for r in projeto.repositorios if r != repositorio])
        indexado = self.repositorios.pop(repositorio.nome_completo, None)
        return indexado.colecao if indexado else None

    def registrar_consulta(self, consulta: Consulta) -> int:
        self.consultas.append(consulta)
        return len(self.consultas)

    def listar_consultas(self, desde: datetime | None) -> list[ConsultaRegistrada]:
        return [
            registrada(c, self.feedback.get(i))
            for i, c in enumerate(self.consultas, start=1)
            if (desde is None or c.criada_em >= desde) and c.origem.value == "chat"
        ]

    def salvar_inventario(self, linhas) -> None:
        self.inventario = list(linhas)

    def listar_inventario(self) -> list[LinhaInventario]:
        return list(self.inventario)

    def criar_projeto(self, nome: str, criado_em: datetime) -> Projeto:
        if any(p.nome == nome for p in self.projetos.values()):
            raise ValueError(f"Já existe um projeto chamado {nome!r}")
        projeto = Projeto(max(self.projetos, default=0) + 1, nome, [])
        self.projetos[projeto.id] = projeto
        return projeto

    def associar(self, projeto_id: int, repositorios) -> None:
        self.projetos[projeto_id] = replace(self.projetos[projeto_id], repositorios=list(repositorios))

    def renomear_projeto(self, projeto_id: int, nome: str) -> None:
        if any(p.nome == nome and p.id != projeto_id for p in self.projetos.values()):
            raise ValueError(f"Já existe um projeto chamado {nome!r}")
        self.projetos[projeto_id] = replace(self.projetos[projeto_id], nome=nome)

    def remover_projeto(self, projeto_id: int) -> None:
        self.projetos.pop(projeto_id, None)

    def definir_acesso(self, projeto_id: int, visibilidade, membros) -> None:
        self.projetos[projeto_id] = replace(
            self.projetos[projeto_id], visibilidade=visibilidade, membros=frozenset(membros)
        )

    def listar_projetos(self) -> list[Projeto]:
        return sorted(self.projetos.values(), key=lambda p: p.nome)


def registrada(consulta: Consulta, feedback: Feedback | None = None) -> ConsultaRegistrada:
    """O que o `CatalogoSqlite` devolveria da linha gravada por `registrar_consulta`."""
    resposta = consulta.resposta
    return ConsultaRegistrada(
        criada_em=consulta.criada_em,
        escopo=tuple(consulta.repositorios),
        latencia_ms=consulta.latencia_ms,
        classes=frozenset(t.chunk.classe for t in consulta.trechos),
        projeto_id=consulta.projeto_id,
        projeto=consulta.projeto,
        abstencao=resposta.abstencao if resposta else None,
        origem_abstencao=resposta.origem_abstencao if resposta else None,
        erro=consulta.erro is not None,
        tokens_entrada=consulta.tokens_entrada,
        tokens_saida=consulta.tokens_saida,
        voto=feedback.voto if feedback else None,
        comentada=bool(feedback and feedback.comentario),
    )


class OrganizacaoFalsa:
    def __init__(self, metadados: list[MetadadosRepositorio], discussoes: dict[str, Discussoes] | None = None):
        self.metadados = metadados
        self.discussoes = discussoes or {}

    def listar_repositorios(self, org: str) -> list[MetadadosRepositorio]:
        return [m for m in self.metadados if m.repositorio.owner == org]

    def contar_discussoes(self, repositorio: Repositorio, minimo: int) -> Discussoes:
        return self.discussoes.get(repositorio.nome_completo, Discussoes(0, 0))


class HistoricoFalso:
    def __init__(
        self,
        commits: dict[str, list[Commit]],
        ramos: dict[str, list[Ramo]] | None = None,
        mensagens: dict[str, list[MensagemCommit]] | None = None,
    ):
        self.commits_por_repo = commits
        self.ramos_por_repo = ramos or {}
        self.mensagens_por_repo = mensagens or {}

    def mensagens(self, repositorio: Repositorio) -> list[MensagemCommit]:
        return self.mensagens_por_repo.get(repositorio.nome_completo, [])

    def commits(self, repositorio: Repositorio) -> list[Commit]:
        return self.commits_por_repo.get(repositorio.nome_completo, [])

    def ramos(self, repositorio: Repositorio) -> list[Ramo]:
        return self.ramos_por_repo.get(repositorio.nome_completo, [])


class FilaFalsa:
    def __init__(self, max_executando: int = 1, limite_ativos: int | None = None):
        self.jobs: dict[int, Job] = {}
        self._max_executando = max_executando
        self._limite_ativos = limite_ativos

    def contar(self) -> dict[StatusJob, int]:
        contagem = Counter(j.status for j in self.jobs.values() if j.ativo)
        return dict(contagem)

    def enfileirar(self, tipo, parametros, solicitado_por, criado_em) -> Job:
        if self._limite_ativos is not None and sum(j.ativo for j in self.jobs.values()) >= self._limite_ativos:
            raise FilaCheia(f"A fila já tem {self._limite_ativos} jobs pendentes ou em execução")
        job = Job(len(self.jobs) + 1, tipo, dict(parametros), StatusJob.PENDENTE, solicitado_por, criado_em)
        self.jobs[job.id] = job
        return job

    def proximo(self, iniciado_em) -> Job | None:
        if self.contar().get(StatusJob.EXECUTANDO, 0) >= self._max_executando:
            return None
        for job in sorted(self.jobs.values(), key=lambda j: j.id):
            if job.status is StatusJob.PENDENTE:
                self.jobs[job.id] = replace(job, status=StatusJob.EXECUTANDO, iniciado_em=iniciado_em)
                return self.jobs[job.id]
        return None

    def concluir(self, job_id, resultado, concluido_em) -> None:
        self.jobs[job_id] = replace(
            self.jobs[job_id], status=StatusJob.CONCLUIDO, resultado=resultado, concluido_em=concluido_em
        )

    def falhar(self, job_id, erro, concluido_em) -> None:
        self.jobs[job_id] = replace(self.jobs[job_id], status=StatusJob.ERRO, erro=erro, concluido_em=concluido_em)

    def registrar_progresso(self, job_id, progresso, em) -> None:
        job = self.jobs[job_id]
        if job.status is StatusJob.EXECUTANDO:
            self.jobs[job_id] = replace(job, progresso=progresso, progresso_em=em)

    def interromper_executando(self, concluido_em) -> int:
        executando = [j for j in self.jobs.values() if j.status is StatusJob.EXECUTANDO]
        for job in executando:
            self.falhar(job.id, "interrompido: o worker parou durante a execução", concluido_em)
        return len(executando)

    def obter(self, job_id) -> Job:
        return self.jobs[job_id]

    def listar(self, limite) -> list[Job]:
        return sorted(self.jobs.values(), key=lambda j: -j.id)[:limite]

    def ultimos_por_repositorio(self) -> dict[str, Job]:
        ultimos: dict[str, Job] = {}
        for job in sorted(self.jobs.values(), key=lambda j: j.id):
            if "repositorio" in job.parametros:
                ultimos[job.parametros["repositorio"]] = job
        return ultimos

    def ultimos_por_documento(self) -> dict[int, Job]:
        ultimos: dict[int, Job] = {}
        for job in sorted(self.jobs.values(), key=lambda j: j.id):
            if "documento_id" in job.parametros:
                ultimos[job.parametros["documento_id"]] = job
        return ultimos


class RelogioFalso:
    def __init__(self, passo: float = 0.25):
        self.passo = passo
        self._segundos = 0.0

    def agora(self) -> datetime:
        return datetime(2026, 10, 18, 12, 0, tzinfo=UTC)

    def segundos(self) -> float:
        self._segundos += self.passo
        return self._segundos


PARAMETROS = ParametrosPerfil(modelo="gerador-falso", temperatura=0.2, top_k=8, limiar=2.0)


class PerfisFalso:
    def __init__(self, parametros: ParametrosPerfil | None = PARAMETROS):
        self.versoes: list[Perfil] = []
        if parametros is not None:
            self.criar_versao(parametros, datetime(2026, 10, 18, tzinfo=UTC))

    def ativo(self) -> Perfil | None:
        return self.versoes[-1] if self.versoes else None

    def criar_versao(self, parametros: ParametrosPerfil, criado_em: datetime) -> Perfil:
        perfil = Perfil(len(self.versoes) + 1, parametros, criado_em)
        self.versoes.append(perfil)
        return perfil

    def obter(self, versao: int) -> Perfil | None:
        return next((p for p in self.versoes if p.versao == versao), None)

    def listar(self) -> list[Perfil]:
        return list(self.versoes)


class PseudonimizadorFalso:
    def pseudonimo(self, id_usuario: str) -> str:
        return "p-" + hashlib.sha256(id_usuario.encode()).hexdigest()[:8]


class ConversasFalsas:
    def __init__(self):
        self.conversas: dict[int, Conversa] = {}
        self.por_conversa: dict[int, list] = {}

    def criar(self, usuario, projeto_id, projeto, repositorios, titulo, criada_em) -> Conversa:
        conversa = Conversa(len(self.conversas) + 1, usuario, projeto_id, projeto, tuple(repositorios), titulo, criada_em)
        self.conversas[conversa.id] = conversa
        self.por_conversa[conversa.id] = []
        return conversa

    def obter(self, conversa_id) -> Conversa | None:
        return self.conversas.get(conversa_id)

    def listar(self, usuario) -> list[Conversa]:
        return sorted((c for c in self.conversas.values() if c.usuario == usuario), key=lambda c: -c.id)

    def acrescentar(self, conversa_id, mensagens) -> None:
        self.por_conversa[conversa_id].extend(mensagens)

    def mensagens(self, conversa_id, ate=None) -> list:
        # O id da mensagem no falso é a posição na conversa, a partir de 1.
        todas = self.por_conversa[conversa_id]
        return list(todas if ate is None else todas[:ate])

    def ultima_mensagem(self, conversa_id) -> int | None:
        return len(self.por_conversa[conversa_id]) or None


class CompartilhamentosFalsos:
    def __init__(self):
        self.links: list[Compartilhamento] = []
        self.hashes: dict[str, int] = {}

    def criar(self, conversa_id, token_hash, ate_mensagem, criado_em) -> Compartilhamento:
        if self.ativo_da_conversa(conversa_id):
            raise AssertionError("dois links ativos na mesma conversa")  # o índice único do SQLite
        link = Compartilhamento(len(self.links) + 1, conversa_id, ate_mensagem, criado_em)
        self.links.append(link)
        self.hashes[token_hash] = link.id
        return link

    def _por_id(self, compartilhamento_id) -> Compartilhamento:
        return self.links[compartilhamento_id - 1]

    def ativo_da_conversa(self, conversa_id) -> Compartilhamento | None:
        return next((c for c in self.links if c.conversa_id == conversa_id and c.ativo), None)

    def por_hash(self, token_hash) -> Compartilhamento | None:
        id_ = self.hashes.get(token_hash)
        return self._por_id(id_) if id_ else None

    def revogar(self, compartilhamento_id, revogado_em) -> None:
        self.links[compartilhamento_id - 1] = replace(self._por_id(compartilhamento_id), revogado_em=revogado_em)


class FeedbacksFalsos:
    """Lê o dono e a conversa das consultas do `CatalogoFalso`, como o SQLite lê de `consultas`."""

    def __init__(self, catalogo: CatalogoFalso):
        self.catalogo = catalogo
        self.por_consulta = catalogo.feedback  # a mesma tabela que o catálogo lê no painel

    def _consulta(self, consulta_id: int) -> Consulta | None:
        if 1 <= consulta_id <= len(self.catalogo.consultas):
            return self.catalogo.consultas[consulta_id - 1]
        return None

    def dono(self, consulta_id: int) -> str | None:
        consulta = self._consulta(consulta_id)
        return consulta.usuario if consulta else None

    def gravar(self, feedback: Feedback) -> None:
        self.por_consulta[feedback.consulta_id] = feedback

    def retirar(self, consulta_id: int) -> None:
        self.por_consulta.pop(consulta_id, None)

    def da_conversa(self, conversa_id: int) -> dict[int, Feedback]:
        return {
            i: f
            for i, f in self.por_consulta.items()
            if (c := self._consulta(i)) and c.conversa_id == conversa_id
        }


class IdentidadesFalsas:
    """Login por SHA; registra os pedidos para conferir um representante por autor."""

    def __init__(self, logins: dict[str, str | None] | None = None):
        self.por_sha = logins or {}
        self.pedidos: list[tuple[list[str], bool]] = []

    def logins(self, repositorio, shas, atualizar=True) -> dict[str, str | None]:
        self.pedidos.append((list(shas), atualizar))
        return {sha: self.por_sha.get(sha) for sha in shas}


class UsuariosFalsos:
    def __init__(self, *usuarios: UsuarioCadastrado):
        self.por_email = {u.email: u for u in usuarios}

    def obter(self, email) -> UsuarioCadastrado | None:
        return self.por_email.get(email)

    def listar(self) -> list[UsuarioCadastrado]:
        return [self.por_email[e] for e in sorted(self.por_email)]

    def salvar(self, email, papel, ativo, em) -> UsuarioCadastrado:
        atual = self.por_email.get(email)
        if atual:
            novo = replace(atual, papel=papel, ativo=ativo)
        else:
            novo = UsuarioCadastrado(email, papel, ativo, em)
        self.por_email[email] = novo
        return novo

    def registrar_consentimento(self, email, versao, em) -> None:
        self.por_email[email] = replace(self.por_email[email], consentimento=Consentimento(versao, em))


class DocumentosFalsos:
    def __init__(self):
        self.documentos: dict[int, Documento] = {}
        self._versoes: dict[int, list[VersaoDocumento]] = {}
        self._proximo = 1

    def registrar(self, nome, formato, classe, hash, tamanho, enviado_em, descricao="") -> Documento:
        if self.por_hash(hash):
            raise ValueError(f"Já existe documento com o hash {hash}")
        documento = Documento(
            self._proximo, nome, formato, classe, hash, tamanho, enviado_em, descricao=descricao
        )
        self._proximo += 1
        self.documentos[documento.id] = documento
        self._versoes[documento.id] = [VersaoDocumento(1, hash, formato, tamanho, enviado_em)]
        return documento

    def registrar_versao(self, documento_id, formato, hash, tamanho, enviada_em) -> Documento:
        if (outro := self.por_hash(hash)) and outro.id != documento_id:
            raise ValueError(f"Já existe documento com o hash {hash}")
        documento = self.documentos[documento_id]
        novo = replace(
            documento, hash=hash, formato=formato, tamanho=tamanho, enviado_em=enviada_em, versao=documento.versao + 1
        )
        self.documentos[documento_id] = novo
        self._versoes[documento_id].append(VersaoDocumento(novo.versao, hash, formato, tamanho, enviada_em))
        return novo

    def versoes(self, documento_id) -> list[VersaoDocumento]:
        return list(self._versoes.get(documento_id, []))

    def atualizar_descricao(self, documento_id, descricao) -> None:
        self.documentos[documento_id] = replace(self.documentos[documento_id], descricao=descricao)

    def remover(self, documento_id) -> None:
        self.documentos.pop(documento_id, None)
        self._versoes.pop(documento_id, None)

    def obter(self, documento_id) -> Documento | None:
        return self.documentos.get(documento_id)

    def por_hash(self, hash) -> Documento | None:
        return next((d for d in self.documentos.values() if d.hash == hash), None)

    def listar(self, projeto_id=None) -> list[Documento]:
        return sorted(
            (d for d in self.documentos.values() if projeto_id is None or projeto_id in d.projetos),
            key=lambda d: d.nome,
        )

    def vincular(self, documento_id, projeto_id) -> None:
        documento = self.documentos[documento_id]
        if projeto_id not in documento.projetos:
            self.documentos[documento_id] = replace(documento, projetos=(*documento.projetos, projeto_id))

    def desvincular(self, documento_id, projeto_id) -> None:
        documento = self.documentos[documento_id]
        projetos = tuple(p for p in documento.projetos if p != projeto_id)
        self.documentos[documento_id] = replace(documento, projetos=projetos)

    def registrar_indexacao(self, documento_id, colecao, partes, chunks, em) -> None:
        self.documentos[documento_id] = replace(
            self.documentos[documento_id], colecao=colecao, partes=partes, chunks=chunks, indexado_em=em
        )


class ArmazemFalso:
    def __init__(self):
        self.originais: dict[tuple[str, FormatoDocumento], bytes] = {}
        self.partes: dict[str, list[Parte]] = {}

    def guardar_original(self, hash, formato, conteudo) -> None:
        self.originais[(hash, formato)] = bytes(conteudo)

    def ler_original(self, hash, formato) -> bytes:
        return self.originais[(hash, formato)]

    def guardar_partes(self, hash, partes) -> None:
        self.partes[hash] = list(partes)

    def ler_partes(self, hash) -> list[Parte]:
        return list(self.partes.get(hash, []))

    def apagar(self, hash, formato) -> None:
        self.originais.pop((hash, formato), None)
        self.partes.pop(hash, None)


class ExtratorFalso:
    """Texto UTF-8; no PDF, cada página separada por `\f`, como o `pdftotext`."""

    def extrair(self, formato, conteudo) -> list[Parte]:
        texto = conteudo.decode("utf-8")
        if formato is FormatoDocumento.PDF:
            texto = texto.removeprefix("%PDF-")
            return [Parte(n, p, pagina=n) for n, p in enumerate(texto.split("\f"), start=1)]
        return [Parte(1, texto)]


class ProvedoresFalsos:
    """Um gerador por `provedor:modelo`; o provedor sem chave é recusado como no adaptador."""

    def __init__(self, geradores: dict | None = None, sem_chave: dict[str, str] | None = None):
        self.geradores = geradores or {}
        self.sem_chave = sem_chave or {}  # provedor → variável que falta

    def disponiveis(self):
        nomes = dict.fromkeys(i.partition(":")[0] for i in self.geradores)
        configurados = [ProvedorGeracao(n, f"{n.upper()}_API_KEY", True) for n in nomes if n not in self.sem_chave]
        return configurados + [ProvedorGeracao(n, v, False) for n, v in self.sem_chave.items()]

    def modelo(self, identificador: str):
        provedor, _, modelo = identificador.partition(":")
        if provedor in self.sem_chave:
            raise ValueError(f"Defina {self.sem_chave[provedor]} no .env para usar o provedor {provedor}")
        if identificador not in self.geradores:
            raise ValueError(f"Provedor de geração desconhecido: {provedor!r}")
        return ModeloEscolhido(self.geradores[identificador], modelo, identificador)


class ObservadorFalso:
    """Guarda os eventos do modo desenvolvedor, na ordem em que chegam."""

    def __init__(self, erro: Exception | None = None):
        self.eventos = []
        self.erro = erro

    def __call__(self, evento) -> None:
        self.eventos.append(evento)
        if self.erro:
            raise self.erro


class AgendaFalsa:
    def __init__(self, agenda: AgendaSincronizacao | None = None):
        self.agenda = agenda or AgendaSincronizacao()

    def obter(self) -> AgendaSincronizacao:
        return self.agenda

    def salvar(self, agenda: AgendaSincronizacao) -> None:
        self.agenda = agenda

    def registrar_execucao(self, quando: datetime) -> None:
        self.agenda = replace(self.agenda, ultima_em=quando)


class ArmazemAvaliacaoFalso:
    """O golden e as rodadas em memória, com a mesma ida e volta em JSON do adaptador."""

    def __init__(self, linhas_golden=()):
        self.golden = list(linhas_golden)
        self.registros: dict[str, str] = {}
        self.linhas: dict[str, list[str]] = {}

    def linhas_do_golden(self):
        return list(self.golden)

    def ler_registro(self, rodada):
        import json

        return json.loads(self.registros[rodada]) if rodada in self.registros else None

    def gravar_registro(self, rodada, registro):
        import json

        self.registros[rodada] = json.dumps(registro, allow_nan=False)

    def saidas(self, rodada):
        import json

        return [json.loads(l) for l in self.linhas.get(rodada, [])]

    def acrescentar_saida(self, rodada, saida):
        import json

        self.linhas.setdefault(rodada, []).append(json.dumps(saida, allow_nan=False))

    def julgamentos(self, rodada):
        import json

        return [json.loads(l) for l in getattr(self, "linhas_julgamentos", {}).get(rodada, [])]

    def acrescentar_julgamento(self, rodada, julgamento):
        import json

        self.linhas_julgamentos = getattr(self, "linhas_julgamentos", {})
        self.linhas_julgamentos.setdefault(rodada, []).append(json.dumps(julgamento, allow_nan=False))

    def gravar_relatorio(self, rodada, nome, texto):
        self.relatorios = getattr(self, "relatorios", {})
        self.relatorios[(rodada, nome)] = texto
        return f"{rodada}/{nome}"


class AmbienteFalso:
    def commit(self):
        return "c0ffee"

    def bibliotecas(self):
        return {"chromadb": "1.5.9"}

    def coleta_discussoes(self, repositorio):
        return "2026-11-30T12:00:00+00:00"
