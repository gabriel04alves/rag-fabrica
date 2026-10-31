"""Catálogo e fila de jobs no SQLite em modo WAL (ADR-0008).

Cada operação abre a sua conexão: o app, o worker e a CLI são processos
diferentes, e o Streamlit roda cada sessão numa thread.
"""

import json
import sqlite3
from collections.abc import Sequence
from contextlib import closing
from dataclasses import replace
from datetime import UTC, datetime
from importlib import resources
from pathlib import Path
from typing import Any

from rag_fabrica.dominio import (
    AgendaSincronizacao,
    Atividade,
    Chunk,
    FilaCheia,
    ClasseAtivo,
    ClasseRamo,
    Consentimento,
    Consulta,
    ConsultaRegistrada,
    Conversa,
    Documento,
    EtapaIngestao,
    Feedback,
    Fonte,
    FormatoDocumento,
    Job,
    MapaModelos,
    Mensagem,
    OrigemAbstencao,
    Papel,
    PapelMensagem,
    LinhaInventario,
    ParametrosPerfil,
    Perfil,
    ProgressoIngestao,
    Projeto,
    Ramo,
    Repositorio,
    RepositorioIndexado,
    Resposta,
    StatusJob,
    TipoFonte,
    TipoJob,
    UsuarioCadastrado,
    VersaoDocumento,
    Visibilidade,
    Voto,
)


def _data(texto: str | None) -> datetime | None:
    return datetime.fromisoformat(texto) if texto else None


def _iso(data: datetime | None) -> str | None:
    return data.isoformat() if data else None


class _Banco:
    def __init__(self, caminho: Path):
        self._caminho = caminho
        caminho.parent.mkdir(parents=True, exist_ok=True)
        self._migrar()

    def _conectar(self) -> sqlite3.Connection:
        conexao = sqlite3.connect(self._caminho, timeout=10)
        conexao.row_factory = sqlite3.Row
        conexao.execute("PRAGMA foreign_keys = ON")
        return conexao

    def _migrar(self) -> None:
        migracoes = sorted(
            (m for m in resources.files(__package__).joinpath("migracoes").iterdir()
             if m.name.endswith(".sql")),
            key=lambda m: m.name,
        )
        with closing(self._conectar()) as conexao:
            conexao.execute("PRAGMA journal_mode = WAL")
            versao = conexao.execute("PRAGMA user_version").fetchone()[0]
            for numero, migracao in enumerate(migracoes, start=1):
                if numero <= versao:
                    continue
                conexao.executescript(
                    f"BEGIN;\n{migracao.read_text(encoding='utf-8')}\n"
                    f"PRAGMA user_version = {numero};\nCOMMIT;"
                )


def _id_repositorio(conexao: sqlite3.Connection, repositorio: Repositorio) -> int:
    """Id do repositório, criando a linha se ele ainda não é conhecido."""
    conexao.execute(
        "INSERT INTO repositorios (owner, nome) VALUES (?, ?) ON CONFLICT DO NOTHING",
        (repositorio.owner, repositorio.nome),
    )
    return conexao.execute(
        "SELECT id FROM repositorios WHERE owner = ? AND nome = ?",
        (repositorio.owner, repositorio.nome),
    ).fetchone()[0]


def _ramo(linha: sqlite3.Row) -> Ramo:
    return Ramo(linha["nome"], datetime.fromisoformat(linha["ultimo_commit"]), bool(linha["padrao"]), linha["sha"])


def _ramo_indexado(linha: sqlite3.Row) -> Ramo:
    """O ramo da última ingestão; o registrado antes da SPEC-043 vem sem classe."""
    classe = ClasseRamo(linha["classe"]) if linha["classe"] else None
    return replace(_ramo(linha), classe=classe, no_indice=bool(linha["no_indice"]))


def _atividades_json(atividades: dict[str, Atividade]) -> str:
    return json.dumps(
        {p: {"commits": a.commits, "contribuidores": a.contribuidores} for p, a in atividades.items()}
    )


def _atividades(texto: str) -> dict[str, Atividade]:
    return {p: Atividade(**a) for p, a in json.loads(texto).items()}


class CatalogoSqlite(_Banco):
    def registrar_repositorio(self, indexado: RepositorioIndexado) -> None:
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute(
                """
                INSERT INTO repositorios
                    (owner, nome, sha, colecao, chunks_por_classe, ingerido_em)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT (owner, nome) DO UPDATE SET
                    sha = excluded.sha,
                    colecao = excluded.colecao,
                    chunks_por_classe = excluded.chunks_por_classe,
                    ingerido_em = excluded.ingerido_em
                """,
                (
                    indexado.repositorio.owner,
                    indexado.repositorio.nome,
                    indexado.sha,
                    indexado.colecao,
                    json.dumps({c.value: n for c, n in indexado.chunks_por_classe.items()}),
                    indexado.ingerido_em.isoformat(),
                ),
            )
            repositorio_id = _id_repositorio(conexao, indexado.repositorio)
            conexao.execute("DELETE FROM repositorios_ramos WHERE repositorio_id = ?", (repositorio_id,))
            conexao.executemany(
                "INSERT INTO repositorios_ramos VALUES (?, ?, ?, ?, ?, ?, ?)",
                [
                    (
                        repositorio_id,
                        r.nome,
                        r.sha,
                        r.ultimo_commit.isoformat(),
                        int(r.padrao),
                        r.classe.value if r.classe else None,
                        int(r.no_indice),
                    )
                    for r in indexado.ramos
                ],
            )

    def listar_repositorios(self) -> list[RepositorioIndexado]:
        """Só os repositórios já ingeridos: são os que podem entrar num escopo."""
        with closing(self._conectar()) as conexao:
            linhas = conexao.execute(
                "SELECT * FROM repositorios WHERE sha IS NOT NULL ORDER BY owner, nome"
            ).fetchall()
            ramos: dict[int, list[Ramo]] = {}
            for ramo in conexao.execute("SELECT * FROM repositorios_ramos ORDER BY rowid"):
                ramos.setdefault(ramo["repositorio_id"], []).append(_ramo_indexado(ramo))
        return [
            RepositorioIndexado(
                repositorio=Repositorio(linha["owner"], linha["nome"]),
                sha=linha["sha"],
                colecao=linha["colecao"],
                chunks_por_classe={
                    ClasseAtivo(c): n for c, n in json.loads(linha["chunks_por_classe"]).items()
                },
                ingerido_em=datetime.fromisoformat(linha["ingerido_em"]),
                ramos=ramos.get(linha["id"], []),
            )
            for linha in linhas
        ]

    def pausar(self, repositorio: Repositorio, pausado: bool) -> None:
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute(
                "UPDATE repositorios SET pausado = ? WHERE id = ?",
                (int(pausado), _id_repositorio(conexao, repositorio)),
            )

    def pausados(self) -> set[Repositorio]:
        with closing(self._conectar()) as conexao:
            linhas = conexao.execute("SELECT owner, nome FROM repositorios WHERE pausado").fetchall()
        return {Repositorio(l["owner"], l["nome"]) for l in linhas}

    def remover_repositorio(self, repositorio: Repositorio) -> str | None:
        """Tira o repositório do índice, dos projetos e da pausa; devolve a collection que havia.

        A linha fica, porque o inventário aponta para ela.
        """
        with closing(self._conectar()) as conexao, conexao:
            linha = conexao.execute(
                "SELECT id, colecao FROM repositorios WHERE owner = ? AND nome = ?",
                (repositorio.owner, repositorio.nome),
            ).fetchone()
            if linha is None:
                return None
            conexao.execute(
                """
                UPDATE repositorios SET sha = NULL, colecao = NULL, chunks_por_classe = NULL,
                    ingerido_em = NULL, pausado = 0
                WHERE id = ?
                """,
                (linha["id"],),
            )
            conexao.execute("DELETE FROM repositorios_ramos WHERE repositorio_id = ?", (linha["id"],))
            conexao.execute("DELETE FROM projeto_repositorios WHERE repositorio_id = ?", (linha["id"],))
        return linha["colecao"]

    def registrar_consulta(self, consulta: Consulta) -> int:
        ativos = [
            {
                "repositorio": t.chunk.repositorio.nome_completo if t.chunk.repositorio else None,
                "caminho": t.chunk.caminho,
                "linha_inicial": t.chunk.linha_inicial,
                "linha_final": t.chunk.linha_final,
                "classe": t.chunk.classe.value,
                "sha": t.chunk.sha,
                "hash_ativo": t.chunk.hash_ativo,
                "tipo_fonte": t.chunk.tipo_fonte.value,
                "ramo": t.chunk.ramo,
                "blob": t.chunk.blob,
                "autores": list(t.chunk.autores),
                "distancia": t.distancia,
            }
            | ({"agente": t.agente} if t.agente else {})
            | _do_documento(t.chunk)
            for t in consulta.trechos
        ]
        resposta = consulta.resposta
        fontes = (
            json.dumps(
                [
                    {"permalink": f.permalink(), "classe": f.classe.value, "tipo_fonte": f.tipo_fonte.value}
                    for f in resposta.fontes
                ],
                ensure_ascii=False,
            )
            if resposta
            else None
        )
        with closing(self._conectar()) as conexao, conexao:
            cursor = conexao.execute(
                """
                INSERT INTO consultas
                    (criada_em, pergunta, escopo, ativos, modelo, latencia_ms, usuario,
                     perfil_versao, embedder, resposta, fontes, fontes_citadas,
                     tokens_entrada, tokens_saida, erro, abstencao, projeto_id, projeto,
                     conversa_id, pergunta_reescrita, origem_abstencao,
                     embedder_revisao, embedder_dimensao, modo, plano, veredito, chamadas,
                     instrucoes_hash, marcas_gerais, ramo, ramo_situacao)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    consulta.criada_em.isoformat(),
                    consulta.pergunta,
                    json.dumps(consulta.repositorios, ensure_ascii=False),
                    json.dumps(ativos, ensure_ascii=False),
                    consulta.modelo,
                    consulta.latencia_ms,
                    consulta.usuario or None,
                    consulta.perfil_versao,
                    consulta.embedder or None,
                    resposta.texto if resposta else None,
                    fontes,
                    int(resposta.fontes_citadas) if resposta else None,
                    consulta.tokens_entrada,
                    consulta.tokens_saida,
                    consulta.erro,
                    int(resposta.abstencao) if resposta else None,
                    consulta.projeto_id,
                    consulta.projeto,
                    consulta.conversa_id,
                    consulta.pergunta_reescrita,
                    resposta.origem_abstencao.value if resposta and resposta.origem_abstencao else None,
                    consulta.embedder_revisao,
                    consulta.embedder_dimensao,
                    consulta.modo,
                    json.dumps(consulta.plano, ensure_ascii=False) if consulta.plano is not None else None,
                    consulta.veredito,
                    consulta.chamadas,
                    consulta.instrucoes_hash,
                    consulta.marcas_gerais,
                    consulta.ramo,
                    consulta.ramo_situacao,
                ),
            )
            conexao.executemany(
                """
                INSERT INTO consultas_etapas
                    (consulta_id, ordem, papel, esforco, modelo, situacao, tokens_entrada,
                     tokens_saida, latencia_ms, trechos, erro)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        cursor.lastrowid, e.ordem, e.papel.value, e.esforco.value if e.esforco else None,
                        e.modelo, e.situacao.value, e.tokens_entrada, e.tokens_saida, e.latencia_ms,
                        e.trechos, e.erro,
                    )
                    for e in consulta.etapas
                ],
            )
        return cursor.lastrowid

    def listar_consultas(self, desde: datetime | None) -> list[ConsultaRegistrada]:
        # O banco grava em UTC; a data inicial vai em UTC para a comparação de texto valer.
        filtro, parametros = ("", ())
        if desde:
            filtro, parametros = "WHERE c.criada_em >= ?", (desde.astimezone(UTC).isoformat(),)
        # Do feedback (RF17), só o voto e se há comentário: o texto não sai do banco.
        with closing(self._conectar()) as conexao:
            linhas = conexao.execute(
                f"""
                SELECT c.criada_em, c.escopo, c.ativos, c.latencia_ms, c.projeto_id, c.projeto,
                       c.abstencao, c.origem_abstencao, c.erro, c.tokens_entrada, c.tokens_saida,
                       f.voto, coalesce(f.comentario <> '', 0) AS comentada
                FROM consultas c LEFT JOIN feedback f ON f.consulta_id = c.id {filtro}
                ORDER BY c.criada_em, c.id
                """,
                parametros,
            ).fetchall()
        return [_consulta_registrada(linha) for linha in linhas]

    def salvar_inventario(self, linhas: Sequence[LinhaInventario]) -> None:
        """Substitui o levantamento anterior: o inventário é uma foto da organização."""
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute("DELETE FROM inventario")
            for linha in linhas:
                repositorio_id = _id_repositorio(conexao, linha.repositorio)
                conexao.execute(
                    """
                    INSERT OR REPLACE INTO inventario
                        (repositorio_id, visibilidade, linguagem, arquivos, linhas_codigo,
                         tem_readme, tem_docs, tem_adr, issues_discutidas, prs_discutidos,
                         primeiro_commit, ultimo_commit, semestres, anos, erro, levantado_em,
                         ramos, ramo_padrao, ramo_mais_recente, sha)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        repositorio_id,
                        linha.visibilidade,
                        linha.linguagem,
                        linha.arquivos,
                        linha.linhas_codigo,
                        linha.tem_readme,
                        linha.tem_docs,
                        linha.tem_adr,
                        linha.issues_discutidas,
                        linha.prs_discutidos,
                        _iso(linha.primeiro_commit),
                        _iso(linha.ultimo_commit),
                        _atividades_json(linha.semestres),
                        _atividades_json(linha.anos),
                        linha.erro,
                        linha.levantado_em.isoformat(),
                        linha.ramos,
                        linha.ramo_padrao,
                        linha.ramo_mais_recente,
                        linha.sha,
                    ),
                )
                conexao.executemany(
                    "INSERT INTO inventario_ramos VALUES (?, ?, ?, ?, ?)",
                    [
                        (repositorio_id, r.nome, r.sha, r.ultimo_commit.isoformat(), r.padrao)
                        for r in linha.pontas
                    ],
                )

    def listar_inventario(self) -> list[LinhaInventario]:
        with closing(self._conectar()) as conexao:
            linhas = conexao.execute(
                """
                SELECT r.owner, r.nome, i.* FROM inventario i
                JOIN repositorios r ON r.id = i.repositorio_id
                ORDER BY r.owner, r.nome
                """
            ).fetchall()
            pontas: dict[int, list[Ramo]] = {}
            for ramo in conexao.execute("SELECT * FROM inventario_ramos ORDER BY rowid"):
                pontas.setdefault(ramo["repositorio_id"], []).append(_ramo(ramo))
        return [
            LinhaInventario(
                repositorio=Repositorio(linha["owner"], linha["nome"]),
                visibilidade=linha["visibilidade"],
                linguagem=linha["linguagem"],
                arquivos=linha["arquivos"],
                linhas_codigo=linha["linhas_codigo"],
                tem_readme=bool(linha["tem_readme"]),
                tem_docs=bool(linha["tem_docs"]),
                tem_adr=bool(linha["tem_adr"]),
                issues_discutidas=linha["issues_discutidas"],
                prs_discutidos=linha["prs_discutidos"],
                primeiro_commit=_data(linha["primeiro_commit"]),
                ultimo_commit=_data(linha["ultimo_commit"]),
                semestres=_atividades(linha["semestres"]),
                anos=_atividades(linha["anos"]),
                levantado_em=datetime.fromisoformat(linha["levantado_em"]),
                erro=linha["erro"],
                ramos=linha["ramos"],
                ramo_padrao=linha["ramo_padrao"],
                ramo_mais_recente=linha["ramo_mais_recente"],
                sha=linha["sha"],
                pontas=pontas.get(linha["repositorio_id"], []),
            )
            for linha in linhas
        ]

    def criar_projeto(self, nome: str, criado_em: datetime) -> Projeto:
        try:
            with closing(self._conectar()) as conexao, conexao:
                cursor = conexao.execute(
                    "INSERT INTO projetos (nome, criado_em) VALUES (?, ?)",
                    (nome, criado_em.isoformat()),
                )
        except sqlite3.IntegrityError as erro:
            raise ValueError(f"Já existe um projeto chamado {nome!r}") from erro
        return Projeto(cursor.lastrowid, nome, [])

    def associar(self, projeto_id: int, repositorios: Sequence[Repositorio]) -> None:
        """Substitui os repositórios do projeto por estes."""
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute("DELETE FROM projeto_repositorios WHERE projeto_id = ?", (projeto_id,))
            for repositorio in repositorios:
                conexao.execute(
                    "INSERT OR IGNORE INTO projeto_repositorios VALUES (?, ?)",
                    (projeto_id, _id_repositorio(conexao, repositorio)),
                )

    def renomear_projeto(self, projeto_id: int, nome: str) -> None:
        try:
            with closing(self._conectar()) as conexao, conexao:
                conexao.execute("UPDATE projetos SET nome = ? WHERE id = ?", (nome, projeto_id))
        except sqlite3.IntegrityError as erro:
            raise ValueError(f"Já existe um projeto chamado {nome!r}") from erro

    def remover_projeto(self, projeto_id: int) -> None:
        """A cascata apaga as linhas de `projeto_repositorios`; o resto fica."""
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute("DELETE FROM projetos WHERE id = ?", (projeto_id,))

    def definir_acesso(
        self, projeto_id: int, visibilidade: Visibilidade, membros: Sequence[str]
    ) -> None:
        """Troca a visibilidade e substitui os membros, numa transação só."""
        try:
            with closing(self._conectar()) as conexao, conexao:
                conexao.execute(
                    "UPDATE projetos SET visibilidade = ? WHERE id = ?", (visibilidade.value, projeto_id)
                )
                conexao.execute("DELETE FROM projetos_usuarios WHERE projeto_id = ?", (projeto_id,))
                conexao.executemany(
                    "INSERT OR IGNORE INTO projetos_usuarios VALUES (?, ?)",
                    [(projeto_id, email) for email in membros],
                )
        except sqlite3.IntegrityError as erro:
            raise ValueError("Só usuários cadastrados podem ser membros de um projeto") from erro

    def listar_projetos(self) -> list[Projeto]:
        with closing(self._conectar()) as conexao:
            projetos = conexao.execute(
                "SELECT id, nome, visibilidade FROM projetos ORDER BY nome"
            ).fetchall()
            membros = conexao.execute(
                """
                SELECT pr.projeto_id, r.owner, r.nome FROM projeto_repositorios pr
                JOIN repositorios r ON r.id = pr.repositorio_id
                ORDER BY r.owner, r.nome
                """
            ).fetchall()
            pessoas = conexao.execute("SELECT projeto_id, email FROM projetos_usuarios").fetchall()
        return [
            Projeto(
                p["id"],
                p["nome"],
                [Repositorio(m["owner"], m["nome"]) for m in membros if m["projeto_id"] == p["id"]],
                Visibilidade(p["visibilidade"]),
                frozenset(u["email"] for u in pessoas if u["projeto_id"] == p["id"]),
            )
            for p in projetos
        ]


class PerfisSqlite(_Banco):
    """A tabela `perfis`: só recebe INSERT; gatilhos recusam UPDATE e DELETE (RNF03)."""

    def ativo(self) -> Perfil | None:
        with closing(self._conectar()) as conexao:
            linha = conexao.execute("SELECT * FROM perfis ORDER BY versao DESC LIMIT 1").fetchone()
        return self._perfil(linha) if linha else None

    def criar_versao(self, parametros: ParametrosPerfil, criado_em: datetime) -> Perfil:
        with closing(self._conectar()) as conexao, conexao:
            cursor = conexao.execute(
                """
                INSERT INTO perfis (versao, modelo, temperatura, top_k, limiar, modelos, politica, criado_em)
                VALUES ((SELECT COALESCE(MAX(versao), 0) + 1 FROM perfis), ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    parametros.modelo,
                    parametros.temperatura,
                    parametros.top_k,
                    parametros.limiar,
                    json.dumps(parametros.modelos.como_dict()) if parametros.modelos is not None else None,
                    parametros.politica,
                    criado_em.isoformat(),
                ),
            )
            return Perfil(cursor.lastrowid, parametros, criado_em)

    def obter(self, versao: int) -> Perfil | None:
        with closing(self._conectar()) as conexao:
            linha = conexao.execute("SELECT * FROM perfis WHERE versao = ?", (versao,)).fetchone()
        return self._perfil(linha) if linha else None

    def listar(self) -> list[Perfil]:
        with closing(self._conectar()) as conexao:
            linhas = conexao.execute("SELECT * FROM perfis ORDER BY versao").fetchall()
        return [self._perfil(linha) for linha in linhas]

    @staticmethod
    def _perfil(linha: sqlite3.Row) -> Perfil:
        return Perfil(
            versao=linha["versao"],
            parametros=ParametrosPerfil(
                modelo=linha["modelo"],
                temperatura=linha["temperatura"],
                top_k=linha["top_k"],
                limiar=linha["limiar"],
                modelos=MapaModelos.de_dict(json.loads(linha["modelos"])) if linha["modelos"] is not None else None,
                politica=linha["politica"],
            ),
            criado_em=datetime.fromisoformat(linha["criado_em"]),
        )


class AgendaSqlite(_Banco):
    """A tabela `agenda_sincronizacao`, de uma linha só (SPEC-015)."""

    def obter(self) -> AgendaSincronizacao:
        with closing(self._conectar()) as conexao:
            linha = conexao.execute("SELECT * FROM agenda_sincronizacao WHERE id = 1").fetchone()
        return AgendaSincronizacao(
            ativa=bool(linha["ativa"]),
            intervalo_horas=linha["intervalo_horas"],
            ultima_em=_data(linha["ultima_em"]),
            alterada_por=linha["alterada_por"],
            alterada_em=_data(linha["alterada_em"]),
        )

    def salvar(self, agenda: AgendaSincronizacao) -> None:
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute(
                """
                UPDATE agenda_sincronizacao
                SET ativa = ?, intervalo_horas = ?, ultima_em = ?, alterada_por = ?, alterada_em = ?
                WHERE id = 1
                """,
                (
                    int(agenda.ativa),
                    agenda.intervalo_horas,
                    _iso(agenda.ultima_em),
                    agenda.alterada_por,
                    _iso(agenda.alterada_em),
                ),
            )

    def registrar_execucao(self, quando: datetime) -> None:
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute("UPDATE agenda_sincronizacao SET ultima_em = ? WHERE id = 1", (quando.isoformat(),))


class UsuariosSqlite(_Banco):
    """A tabela `usuarios`, editada pelo admin (RF11)."""

    def obter(self, email: str) -> UsuarioCadastrado | None:
        with closing(self._conectar()) as conexao:
            linha = conexao.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
        return self._usuario(linha) if linha else None

    def listar(self) -> list[UsuarioCadastrado]:
        with closing(self._conectar()) as conexao:
            linhas = conexao.execute("SELECT * FROM usuarios ORDER BY email").fetchall()
        return [self._usuario(linha) for linha in linhas]

    def salvar(self, email: str, papel: Papel, ativo: bool, em: datetime) -> UsuarioCadastrado:
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute(
                """
                INSERT INTO usuarios (email, papel, ativo, criado_em, atualizado_em)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT (email) DO UPDATE SET
                    papel = excluded.papel,
                    ativo = excluded.ativo,
                    atualizado_em = excluded.atualizado_em
                """,
                (email, papel.value, int(ativo), em.isoformat(), em.isoformat()),
            )
            linha = conexao.execute("SELECT * FROM usuarios WHERE email = ?", (email,)).fetchone()
        return self._usuario(linha)

    def registrar_consentimento(self, email: str, versao: int, em: datetime) -> None:
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute(
                "UPDATE usuarios SET consentimento_versao = ?, consentido_em = ? WHERE email = ?",
                (versao, em.isoformat(), email),
            )

    @staticmethod
    def _usuario(linha: sqlite3.Row) -> UsuarioCadastrado:
        consentimento = None
        if linha["consentimento_versao"] is not None:
            consentimento = Consentimento(linha["consentimento_versao"], datetime.fromisoformat(linha["consentido_em"]))
        return UsuarioCadastrado(
            email=linha["email"],
            papel=Papel(linha["papel"]),
            ativo=bool(linha["ativo"]),
            criado_em=datetime.fromisoformat(linha["criado_em"]),
            consentimento=consentimento,
        )


class FilaSqlite(_Banco):
    """A tabela `jobs`: a interface enfileira, o worker reserva e executa (RF02).

    Duas travas (SPEC-049), ambas atômicas no próprio comando SQL: no máximo `max_executando`
    jobs em execução ao mesmo tempo, mesmo com mais de um worker, e no máximo `limite_ativos`
    jobs pendentes ou em execução, para a fila não crescer sem teto.
    """

    def __init__(self, caminho: Path, max_executando: int = 1, limite_ativos: int | None = None):
        super().__init__(caminho)
        if max_executando < 1 or (limite_ativos is not None and limite_ativos < 1):
            raise ValueError("Os limites da fila precisam ser inteiros maiores que zero")
        self._max_executando = max_executando
        self._limite_ativos = limite_ativos

    def enfileirar(
        self, tipo: TipoJob, parametros: dict[str, Any], solicitado_por: str, criado_em: datetime
    ) -> Job:
        with closing(self._conectar()) as conexao, conexao:
            linha = conexao.execute(
                """
                INSERT INTO jobs (tipo, parametros, status, solicitado_por, criado_em)
                SELECT ?, ?, ?, ?, ?
                WHERE ? IS NULL OR (SELECT COUNT(*) FROM jobs WHERE status IN (?, ?)) < ?
                RETURNING *
                """,
                (tipo.value, json.dumps(parametros), StatusJob.PENDENTE.value,
                 solicitado_por, criado_em.isoformat(),
                 self._limite_ativos, StatusJob.PENDENTE.value, StatusJob.EXECUTANDO.value,
                 self._limite_ativos),
            ).fetchone()
        if linha is None:
            raise FilaCheia(
                f"A fila já tem {self._limite_ativos} jobs pendentes ou em execução (RAG_FILA_MAXIMA); "
                "espere o worker esvaziá-la"
            )
        return self._job(linha)

    def proximo(self, iniciado_em: datetime) -> Job | None:
        """Reserva o job pendente mais antigo, se há vaga de execução.

        Um só UPDATE, então dois workers não pegam o mesmo job nem passam do limite.
        """
        with closing(self._conectar()) as conexao, conexao:
            linha = conexao.execute(
                """
                UPDATE jobs SET status = ?, iniciado_em = ?
                WHERE id = (SELECT id FROM jobs WHERE status = ? ORDER BY id LIMIT 1)
                  AND (SELECT COUNT(*) FROM jobs WHERE status = ?) < ?
                RETURNING *
                """,
                (StatusJob.EXECUTANDO.value, iniciado_em.isoformat(), StatusJob.PENDENTE.value,
                 StatusJob.EXECUTANDO.value, self._max_executando),
            ).fetchone()
        return self._job(linha) if linha else None

    def contar(self) -> dict[StatusJob, int]:
        with closing(self._conectar()) as conexao:
            linhas = conexao.execute(
                "SELECT status, COUNT(*) AS n FROM jobs WHERE status IN (?, ?) GROUP BY status",
                (StatusJob.PENDENTE.value, StatusJob.EXECUTANDO.value),
            ).fetchall()
        return {StatusJob(l["status"]): l["n"] for l in linhas}

    def concluir(self, job_id: int, resultado: dict[str, Any], concluido_em: datetime) -> None:
        self._encerrar(job_id, StatusJob.CONCLUIDO, concluido_em, resultado=json.dumps(resultado))

    def falhar(self, job_id: int, erro: str, concluido_em: datetime) -> None:
        self._encerrar(job_id, StatusJob.ERRO, concluido_em, erro=erro)

    def registrar_progresso(self, job_id: int, progresso: ProgressoIngestao, em: datetime) -> None:
        """Só no job em execução, para que uma escrita atrasada não mexa num job encerrado."""
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute(
                "UPDATE jobs SET progresso = ?, progresso_em = ? WHERE id = ? AND status = ?",
                (json.dumps(_progresso_json(progresso)), em.isoformat(), job_id, StatusJob.EXECUTANDO.value),
            )

    def interromper_executando(self, concluido_em: datetime) -> int:
        """Jobs que ficaram em execução quando o worker parou viram erro (RNF02)."""
        with closing(self._conectar()) as conexao, conexao:
            cursor = conexao.execute(
                "UPDATE jobs SET status = ?, erro = ?, concluido_em = ? WHERE status = ?",
                (StatusJob.ERRO.value, "interrompido: o worker parou durante a execução",
                 concluido_em.isoformat(), StatusJob.EXECUTANDO.value),
            )
        return cursor.rowcount

    def obter(self, job_id: int) -> Job:
        with closing(self._conectar()) as conexao:
            linha = conexao.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        if linha is None:
            raise KeyError(f"job {job_id} não existe")
        return self._job(linha)

    def listar(self, limite: int) -> list[Job]:
        with closing(self._conectar()) as conexao:
            linhas = conexao.execute(
                "SELECT * FROM jobs ORDER BY id DESC LIMIT ?", (limite,)
            ).fetchall()
        return [self._job(linha) for linha in linhas]

    def ultimos_por_repositorio(self) -> dict[str, Job]:
        """O job mais recente de cada repositório; o do inventário não tem repositório."""
        with closing(self._conectar()) as conexao:
            linhas = conexao.execute(
                """
                SELECT * FROM jobs WHERE id IN (
                    SELECT max(id) FROM jobs
                    WHERE json_extract(parametros, '$.repositorio') IS NOT NULL
                    GROUP BY json_extract(parametros, '$.repositorio')
                )
                """
            ).fetchall()
        return {job.parametros["repositorio"]: job for job in map(self._job, linhas)}

    def ultimos_por_documento(self) -> dict[int, Job]:
        """O job mais recente de cada documento enviado (RF04)."""
        with closing(self._conectar()) as conexao:
            linhas = conexao.execute(
                """
                SELECT * FROM jobs WHERE id IN (
                    SELECT max(id) FROM jobs
                    WHERE json_extract(parametros, '$.documento_id') IS NOT NULL
                    GROUP BY json_extract(parametros, '$.documento_id')
                )
                """
            ).fetchall()
        return {job.parametros["documento_id"]: job for job in map(self._job, linhas)}

    def _encerrar(
        self, job_id: int, status: StatusJob, concluido_em: datetime,
        resultado: str | None = None, erro: str | None = None,
    ) -> None:
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute(
                "UPDATE jobs SET status = ?, concluido_em = ?, resultado = ?, erro = ? WHERE id = ?",
                (status.value, concluido_em.isoformat(), resultado, erro, job_id),
            )

    @staticmethod
    def _job(linha: sqlite3.Row) -> Job:
        return Job(
            id=linha["id"],
            tipo=TipoJob(linha["tipo"]),
            parametros=json.loads(linha["parametros"]),
            status=StatusJob(linha["status"]),
            solicitado_por=linha["solicitado_por"],
            criado_em=datetime.fromisoformat(linha["criado_em"]),
            iniciado_em=_data(linha["iniciado_em"]),
            concluido_em=_data(linha["concluido_em"]),
            resultado=json.loads(linha["resultado"]) if linha["resultado"] else None,
            erro=linha["erro"],
            progresso=_progresso(linha["progresso"]),
            progresso_em=_data(linha["progresso_em"]),
        )


def _progresso_json(progresso: ProgressoIngestao) -> dict[str, Any]:
    return {
        "etapa": progresso.etapa.value,
        "ramos": progresso.ramos,
        "textos_embeddados": progresso.textos_embeddados,
        "textos_total": progresso.textos_total,
        "memoria_mb": progresso.memoria_mb,
    }


def _progresso(bruto: str | None) -> ProgressoIngestao | None:
    if not bruto:
        return None
    dados = json.loads(bruto)
    return ProgressoIngestao(
        etapa=EtapaIngestao(dados["etapa"]),
        ramos=dados["ramos"],
        textos_embeddados=dados["textos_embeddados"],
        textos_total=dados["textos_total"],
        memoria_mb=dados.get("memoria_mb"),  # jobs gravados antes da SPEC-049 não têm
    )


def _consulta_registrada(linha: sqlite3.Row) -> ConsultaRegistrada:
    """Linhas da fatia vertical têm as colunas da SPEC-006 em diante nulas."""
    return ConsultaRegistrada(
        criada_em=datetime.fromisoformat(linha["criada_em"]),
        escopo=tuple(json.loads(linha["escopo"])),
        latencia_ms=linha["latencia_ms"],
        classes=frozenset(ClasseAtivo(a["classe"]) for a in json.loads(linha["ativos"])),
        projeto_id=linha["projeto_id"],
        projeto=linha["projeto"],
        abstencao=None if linha["abstencao"] is None else bool(linha["abstencao"]),
        origem_abstencao=OrigemAbstencao(linha["origem_abstencao"]) if linha["origem_abstencao"] else None,
        erro=linha["erro"] is not None,
        tokens_entrada=linha["tokens_entrada"],
        tokens_saida=linha["tokens_saida"],
        voto=None if linha["voto"] is None else Voto(linha["voto"]),
        comentada=bool(linha["comentada"]),
    )


def _do_documento(ativo: Chunk | Fonte) -> dict[str, Any]:
    """Os campos do documento enviado; vazio para o ativo de repositório."""
    if ativo.documento_id is None:
        return {}
    return {
        "documento_id": ativo.documento_id,
        "documento": ativo.documento,
        "parte": ativo.parte,
        "rotulo_parte": ativo.rotulo_parte,
    } | ({"documento_versao": ativo.documento_versao} if isinstance(ativo, Chunk) else {})


def _resposta_json(resposta: Resposta) -> str:
    return json.dumps(
        {
            "texto": resposta.texto,
            "fontes_citadas": resposta.fontes_citadas,
            "abstencao": resposta.abstencao,
            "origem_abstencao": resposta.origem_abstencao.value if resposta.origem_abstencao else None,
            "autores_sugeridos": list(resposta.autores_sugeridos),
            "consulta_id": resposta.consulta_id,
            "fontes": [
                {
                    "repositorio": [f.repositorio.owner, f.repositorio.nome] if f.repositorio else None,
                    "caminho": f.caminho,
                    "sha": f.sha,
                    "linha_inicial": f.linha_inicial,
                    "linha_final": f.linha_final,
                    "classe": f.classe.value,
                    "tipo_fonte": f.tipo_fonte.value,
                    "ramo": f.ramo,
                    "autores": list(f.autores),
                    "data": f.data,
                    "em_andamento": f.em_andamento,
                }
                | _do_documento(f)
                for f in resposta.fontes
            ],
        },
        ensure_ascii=False,
    )


def _resposta(texto: str) -> Resposta:
    dados = json.loads(texto)
    fontes = [
        Fonte(
            repositorio=Repositorio(*f["repositorio"]) if f["repositorio"] else None,
            caminho=f["caminho"],
            sha=f["sha"],
            linha_inicial=f["linha_inicial"],
            linha_final=f["linha_final"],
            classe=ClasseAtivo(f["classe"]),
            tipo_fonte=TipoFonte(f["tipo_fonte"]),
            ramo=f["ramo"],
            autores=tuple(f.get("autores", ())),
            data=f.get("data", ""),  # as mensagens de antes da SPEC-025 não têm
            em_andamento=f.get("em_andamento", False),  # nem as de antes da SPEC-043
            documento_id=f.get("documento_id"),
            documento=f.get("documento", ""),
            parte=f.get("parte", 0),
            rotulo_parte=f.get("rotulo_parte", ""),
        )
        for f in dados["fontes"]
    ]
    origem = dados.get("origem_abstencao")
    return Resposta(
        dados["texto"],
        fontes,
        dados["fontes_citadas"],
        dados["abstencao"],
        OrigemAbstencao(origem) if origem else None,
        tuple(dados.get("autores_sugeridos", ())),
        dados.get("consulta_id"),  # as mensagens de antes da SPEC-018 não têm
    )


class ConversasSqlite(_Banco):
    """Conversas e mensagens (RF06). Quem confere o dono é o núcleo."""

    def criar(
        self,
        usuario: str,
        projeto_id: int,
        projeto: str,
        repositorios: Sequence[Repositorio],
        titulo: str,
        criada_em: datetime,
    ) -> Conversa:
        with closing(self._conectar()) as conexao, conexao:
            cursor = conexao.execute(
                """
                INSERT INTO conversas (usuario, projeto_id, projeto, repositorios, titulo, criada_em)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    usuario,
                    projeto_id,
                    projeto,
                    json.dumps([[r.owner, r.nome] for r in repositorios]),
                    titulo,
                    criada_em.isoformat(),
                ),
            )
        return Conversa(cursor.lastrowid, usuario, projeto_id, projeto, tuple(repositorios), titulo, criada_em)

    def obter(self, conversa_id: int) -> Conversa | None:
        with closing(self._conectar()) as conexao:
            linha = conexao.execute("SELECT * FROM conversas WHERE id = ?", (conversa_id,)).fetchone()
        return self._conversa(linha) if linha else None

    def listar(self, usuario: str) -> list[Conversa]:
        with closing(self._conectar()) as conexao:
            linhas = conexao.execute(
                "SELECT * FROM conversas WHERE usuario = ? ORDER BY criada_em DESC, id DESC",
                (usuario,),
            ).fetchall()
        return [self._conversa(linha) for linha in linhas]

    def acrescentar(self, conversa_id: int, mensagens: Sequence[Mensagem]) -> None:
        with closing(self._conectar()) as conexao, conexao:
            conexao.executemany(
                "INSERT INTO mensagens (conversa_id, papel, texto, resposta, criada_em) VALUES (?, ?, ?, ?, ?)",
                [
                    (
                        conversa_id,
                        m.papel.value,
                        m.texto,
                        _resposta_json(m.resposta) if m.resposta else None,
                        m.criada_em.isoformat(),
                    )
                    for m in mensagens
                ],
            )

    def mensagens(self, conversa_id: int) -> list[Mensagem]:
        with closing(self._conectar()) as conexao:
            linhas = conexao.execute(
                "SELECT * FROM mensagens WHERE conversa_id = ? ORDER BY id", (conversa_id,)
            ).fetchall()
        return [
            Mensagem(
                PapelMensagem(linha["papel"]),
                linha["texto"],
                datetime.fromisoformat(linha["criada_em"]),
                _resposta(linha["resposta"]) if linha["resposta"] else None,
            )
            for linha in linhas
        ]

    @staticmethod
    def _conversa(linha: sqlite3.Row) -> Conversa:
        return Conversa(
            id=linha["id"],
            usuario=linha["usuario"],
            projeto_id=linha["projeto_id"],
            projeto=linha["projeto"],
            repositorios=tuple(Repositorio(*r) for r in json.loads(linha["repositorios"])),
            titulo=linha["titulo"],
            criada_em=datetime.fromisoformat(linha["criada_em"]),
        )


class FeedbacksSqlite(_Banco):
    """O voto de cada consulta (RF17). Quem confere o dono é o núcleo."""

    def dono(self, consulta_id: int) -> str | None:
        with closing(self._conectar()) as conexao:
            linha = conexao.execute("SELECT usuario FROM consultas WHERE id = ?", (consulta_id,)).fetchone()
        return linha["usuario"] if linha else None

    def gravar(self, feedback: Feedback) -> None:
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute(
                """
                INSERT INTO feedback (consulta_id, usuario, voto, comentario, criado_em, atualizado_em)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT (consulta_id) DO UPDATE SET
                    voto = excluded.voto,
                    comentario = excluded.comentario,
                    atualizado_em = excluded.atualizado_em
                """,
                (
                    feedback.consulta_id,
                    feedback.usuario,
                    int(feedback.voto),
                    feedback.comentario,
                    feedback.registrado_em.isoformat(),
                    feedback.registrado_em.isoformat(),
                ),
            )

    def retirar(self, consulta_id: int) -> None:
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute("DELETE FROM feedback WHERE consulta_id = ?", (consulta_id,))

    def da_conversa(self, conversa_id: int) -> dict[int, Feedback]:
        with closing(self._conectar()) as conexao:
            linhas = conexao.execute(
                """
                SELECT f.* FROM feedback f JOIN consultas c ON c.id = f.consulta_id
                WHERE c.conversa_id = ? ORDER BY f.consulta_id
                """,
                (conversa_id,),
            ).fetchall()
        return {
            linha["consulta_id"]: Feedback(
                linha["consulta_id"],
                linha["usuario"],
                Voto(linha["voto"]),
                datetime.fromisoformat(linha["atualizado_em"]),
                linha["comentario"],
            )
            for linha in linhas
        }


class DocumentosSqlite(_Banco):
    """As tabelas `documentos` e `documentos_projetos` (RF04, SPEC-016)."""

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
        try:
            with closing(self._conectar()) as conexao, conexao:
                cursor = conexao.execute(
                    """
                    INSERT INTO documentos (hash, nome, formato, classe, tamanho, enviado_em, descricao)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (hash, nome, formato.value, classe.value, tamanho, enviado_em.isoformat(), descricao),
                )
                conexao.execute(
                    "INSERT INTO documentos_versoes VALUES (?, 1, ?, ?, ?, ?)",
                    (cursor.lastrowid, hash, formato.value, tamanho, enviado_em.isoformat()),
                )
        except sqlite3.IntegrityError as erro:
            if "documentos.hash" not in str(erro):
                raise
            raise ValueError(f"Já existe documento com o hash {hash}") from erro
        return Documento(
            cursor.lastrowid, nome, formato, classe, hash, tamanho, enviado_em, descricao=descricao
        )

    def registrar_versao(
        self, documento_id: int, formato: FormatoDocumento, hash: str, tamanho: int, enviada_em: datetime
    ) -> Documento:
        try:
            with closing(self._conectar()) as conexao, conexao:
                conexao.execute(
                    """
                    UPDATE documentos SET hash = ?, formato = ?, tamanho = ?, enviado_em = ?,
                        versao = versao + 1
                    WHERE id = ?
                    """,
                    (hash, formato.value, tamanho, enviada_em.isoformat(), documento_id),
                )
                conexao.execute(
                    """
                    INSERT INTO documentos_versoes
                    SELECT id, versao, hash, formato, tamanho, enviado_em FROM documentos WHERE id = ?
                    """,
                    (documento_id,),
                )
        except sqlite3.IntegrityError as erro:
            if "documentos.hash" not in str(erro):
                raise
            raise ValueError(f"Já existe documento com o hash {hash}") from erro
        documento = self.obter(documento_id)
        if documento is None:
            raise ValueError(f"Documento {documento_id} não existe")
        return documento

    def versoes(self, documento_id: int) -> list[VersaoDocumento]:
        with closing(self._conectar()) as conexao:
            linhas = conexao.execute(
                "SELECT * FROM documentos_versoes WHERE documento_id = ? ORDER BY versao", (documento_id,)
            ).fetchall()
        return [
            VersaoDocumento(
                l["versao"], l["hash"], FormatoDocumento(l["formato"]), l["tamanho"], _data(l["enviada_em"])
            )
            for l in linhas
        ]

    def atualizar_descricao(self, documento_id: int, descricao: str) -> None:
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute("UPDATE documentos SET descricao = ? WHERE id = ?", (descricao, documento_id))

    def remover(self, documento_id: int) -> None:
        """A cascata apaga as versões e os vínculos."""
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute("DELETE FROM documentos WHERE id = ?", (documento_id,))

    def obter(self, documento_id: int) -> Documento | None:
        return next(iter(self._selecionar("WHERE d.id = ?", (documento_id,))), None)

    def por_hash(self, hash: str) -> Documento | None:
        return next(iter(self._selecionar("WHERE d.hash = ?", (hash,))), None)

    def listar(self, projeto_id: int | None = None) -> list[Documento]:
        if projeto_id is None:
            return self._selecionar("", ())
        return self._selecionar(
            "WHERE d.id IN (SELECT documento_id FROM documentos_projetos WHERE projeto_id = ?)",
            (projeto_id,),
        )

    def vincular(self, documento_id: int, projeto_id: int) -> None:
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute(
                "INSERT OR IGNORE INTO documentos_projetos VALUES (?, ?)", (documento_id, projeto_id)
            )

    def desvincular(self, documento_id: int, projeto_id: int) -> None:
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute(
                "DELETE FROM documentos_projetos WHERE documento_id = ? AND projeto_id = ?",
                (documento_id, projeto_id),
            )

    def registrar_indexacao(
        self, documento_id: int, colecao: str, partes: int, chunks: int, em: datetime
    ) -> None:
        with closing(self._conectar()) as conexao, conexao:
            conexao.execute(
                "UPDATE documentos SET colecao = ?, partes = ?, chunks = ?, indexado_em = ? WHERE id = ?",
                (colecao, partes, chunks, em.isoformat(), documento_id),
            )

    def _selecionar(self, onde: str, parametros: tuple) -> list[Documento]:
        with closing(self._conectar()) as conexao:
            linhas = conexao.execute(
                f"""
                SELECT d.*, (
                    SELECT group_concat(projeto_id) FROM (
                        SELECT projeto_id FROM documentos_projetos
                        WHERE documento_id = d.id ORDER BY projeto_id
                    )
                ) AS projetos
                FROM documentos d {onde} ORDER BY d.nome, d.id
                """,
                parametros,
            ).fetchall()
        return [
            Documento(
                id=linha["id"],
                nome=linha["nome"],
                formato=FormatoDocumento(linha["formato"]),
                classe=ClasseAtivo(linha["classe"]),
                hash=linha["hash"],
                tamanho=linha["tamanho"],
                enviado_em=_data(linha["enviado_em"]),
                projetos=tuple(int(p) for p in linha["projetos"].split(",")) if linha["projetos"] else (),
                colecao=linha["colecao"],
                partes=linha["partes"],
                chunks=linha["chunks"],
                indexado_em=_data(linha["indexado_em"]),
                descricao=linha["descricao"],
                versao=linha["versao"],
            )
            for linha in linhas
        ]
