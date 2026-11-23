"""Operações do catálogo SQLite para consultas."""

import json
import math
import sqlite3
from contextlib import closing
from typing import Any
from datetime import UTC, datetime
from rag_fabrica.dominio import Consulta, ConsultaRegistrada, OrigemConsulta, Resposta, Trecho
from ..database import Banco
from ..mappers import consulta_registrada, do_documento


class ConsultasSqlite(Banco):
    """Persistência de consultas sobre o banco operacional."""

    def registrar_consulta(self, consulta: Consulta) -> int:
        ativos = [self._ativo(t) for t in consulta.trechos]
        resposta = consulta.resposta
        fontes = self._fontes(resposta)
        with closing(self.conectar()) as conexao, conexao:
            cursor = self._inserir_consulta(conexao, consulta, ativos, resposta, fontes)
            self._registrar_etapas(conexao, cursor, consulta)
        return cursor.lastrowid

    @staticmethod
    def _ativo(t: Trecho) -> dict[str, Any]:
        """Os metadados do trecho, sem o texto; o contexto fixo não tem distância (nula)."""
        return (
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
                "distancia": None if math.isnan(t.distancia) else t.distancia,
            }
            | ({"agente": t.agente} if t.agente else {})
            | do_documento(t.chunk)
        )

    @staticmethod
    def _fontes(resposta: Resposta | None) -> str | None:
        return (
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

    def _inserir_consulta(
        self, conexao: sqlite3.Connection, consulta: Consulta, ativos: list[dict[str, Any]],
        resposta: Resposta | None, fontes: str | None,
    ) -> sqlite3.Cursor:
        """Insere os campos da consulta na transação aberta pelo registro."""
        cursor = conexao.execute(
            """
                INSERT INTO consultas
                    (criada_em, pergunta, escopo, ativos, modelo, latencia_ms, usuario,
                     perfil_versao, embedder, resposta, fontes, fontes_citadas,
                     tokens_entrada, tokens_saida, erro, abstencao, projeto_id, projeto,
                     conversa_id, pergunta_reescrita, origem_abstencao,
                     embedder_revisao, embedder_dimensao, modo, plano, veredito, chamadas,
                     instrucoes_hash, marcas_gerais, ramo, ramo_situacao, origem, contexto)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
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
                consulta.origem.value,
                json.dumps([self._ativo(t) for t in consulta.contexto], ensure_ascii=False)
                if consulta.contexto
                else None,
            ),
        )
        return cursor

    def _registrar_etapas(
        self, conexao: sqlite3.Connection, cursor: sqlite3.Cursor, consulta: Consulta
    ) -> None:
        """Grava as etapas depois da consulta, na mesma transação."""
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

    def listar_consultas(self, desde: datetime | None) -> list[ConsultaRegistrada]:
        # O banco grava em UTC; a data inicial vai em UTC para a comparação de texto valer.
        # As consultas da rodada de avaliação ficam fora do painel de uso (SPEC-057).
        filtro, parametros = "WHERE c.origem = ?", (OrigemConsulta.CHAT.value,)
        if desde:
            filtro += " AND c.criada_em >= ?"
            parametros += (desde.astimezone(UTC).isoformat(),)
        # Do feedback (RF17), só o voto e se há comentário: o texto não sai do banco.
        with closing(self.conectar()) as conexao:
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
        return [consulta_registrada(linha) for linha in linhas]
