"""Persistência de documentos no SQLite (ADR-0008)."""

import sqlite3
from contextlib import closing
from datetime import datetime
from rag_fabrica.dominio import ClasseAtivo, Documento, FormatoDocumento, VersaoDocumento
from .database import Banco
from .mappers import data


class DocumentosSqlite(Banco):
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
            with closing(self.conectar()) as conexao, conexao:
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
            with closing(self.conectar()) as conexao, conexao:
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
        with closing(self.conectar()) as conexao:
            linhas = conexao.execute(
                "SELECT * FROM documentos_versoes WHERE documento_id = ? ORDER BY versao", (documento_id,)
            ).fetchall()
        return [
            VersaoDocumento(
                l["versao"], l["hash"], FormatoDocumento(l["formato"]), l["tamanho"], data(l["enviada_em"])
            )
            for l in linhas
        ]

    def atualizar_descricao(self, documento_id: int, descricao: str) -> None:
        with closing(self.conectar()) as conexao, conexao:
            conexao.execute("UPDATE documentos SET descricao = ? WHERE id = ?", (descricao, documento_id))

    def remover(self, documento_id: int) -> None:
        """A cascata apaga as versões e os vínculos."""
        with closing(self.conectar()) as conexao, conexao:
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
        with closing(self.conectar()) as conexao, conexao:
            conexao.execute(
                "INSERT OR IGNORE INTO documentos_projetos VALUES (?, ?)", (documento_id, projeto_id)
            )

    def desvincular(self, documento_id: int, projeto_id: int) -> None:
        with closing(self.conectar()) as conexao, conexao:
            conexao.execute(
                "DELETE FROM documentos_projetos WHERE documento_id = ? AND projeto_id = ?",
                (documento_id, projeto_id),
            )

    def registrar_indexacao(
        self, documento_id: int, colecao: str, partes: int, chunks: int, em: datetime
    ) -> None:
        with closing(self.conectar()) as conexao, conexao:
            conexao.execute(
                "UPDATE documentos SET colecao = ?, partes = ?, chunks = ?, indexado_em = ? WHERE id = ?",
                (colecao, partes, chunks, em.isoformat(), documento_id),
            )

    def _selecionar(self, onde: str, parametros: tuple) -> list[Documento]:
        with closing(self.conectar()) as conexao:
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
                enviado_em=data(linha["enviado_em"]),
                projetos=tuple(int(p) for p in linha["projetos"].split(",")) if linha["projetos"] else (),
                colecao=linha["colecao"],
                partes=linha["partes"],
                chunks=linha["chunks"],
                indexado_em=data(linha["indexado_em"]),
                descricao=linha["descricao"],
                versao=linha["versao"],
            )
            for linha in linhas
        ]
