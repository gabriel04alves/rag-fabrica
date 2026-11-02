"""Painel de uso: consultas por dia, projeto e classe, as abstenções e o feedback (RF16, RF17, KM B4).

As abstenções apontam lacunas de documentação da Fábrica (objetivo específico 6),
por projeto, escopo e classe; o texto da pergunta não chega ao admin.
"""

from collections import Counter
from dataclasses import replace
from datetime import date, datetime, time, timedelta, tzinfo
from statistics import median

from rag_fabrica.aplicacao.acesso import exigir_admin
from rag_fabrica.dominio import ClasseAtivo, ConsultaRegistrada, Painel, Usuario, Voto
from rag_fabrica.portas import RegistroConsultas, Relogio

SEM_PROJETO = "Sem projeto"


class PainelDeUso:
    """O dia é o do fuso da Fábrica: o banco grava em UTC, e uma pergunta às 22 h
    cairia no dia seguinte."""

    def __init__(self, catalogo: RegistroConsultas, relogio: Relogio, fuso: tzinfo):
        self._catalogo = catalogo
        self._relogio = relogio
        self._fuso = fuso

    def __call__(self, usuario: Usuario, dias: int | None) -> Painel:
        """`dias`: hoje e os dias anteriores, até completar o número; `None` é tudo."""
        exigir_admin(usuario)
        hoje = self._relogio.agora().astimezone(self._fuso).date()
        inicio = hoje - timedelta(days=dias - 1) if dias else None
        desde = datetime.combine(inicio, time(), self._fuso) if inicio else None
        # PENDENTE: sem a coluna `origem`, as consultas da avaliação entrariam aqui e
        # distorceriam o KM B4. O filtro chega com a SPEC-010.
        consultas = [
            replace(c, criada_em=c.criada_em.astimezone(self._fuso))
            for c in self._catalogo.listar_consultas(desde)
        ]
        validas = [c for c in consultas if not c.erro]
        conhecidas = [c for c in consultas if c.abstencao is not None]
        avaliadas = [c for c in consultas if c.voto is not None]
        sem_resposta = sorted(
            (c for c in consultas if c.abstencao), key=lambda c: c.criada_em, reverse=True
        )
        return Painel(
            total=len(consultas),
            abstencoes=len(sem_resposta),
            erros=len(consultas) - len(validas),
            taxa_abstencao=len(sem_resposta) / len(conhecidas) if conhecidas else None,
            mediana_latencia_ms=_mediana(c.latencia_ms for c in validas),
            mediana_tokens_entrada=_mediana(c.tokens_entrada for c in validas),
            mediana_tokens_saida=_mediana(c.tokens_saida for c in validas),
            avaliadas=len(avaliadas),
            comentadas=sum(c.comentada for c in avaliadas),
            taxa_positiva=(
                sum(c.voto is Voto.POSITIVO for c in avaliadas) / len(avaliadas) if avaliadas else None
            ),
            por_dia=_por_dia(consultas, inicio, hoje),
            por_projeto=_por_projeto(consultas),
            por_classe=_por_classe(consultas),
            sem_resposta=sem_resposta,
        )


def _mediana(valores) -> float | None:
    presentes = [v for v in valores if v is not None]
    return median(presentes) if presentes else None


def _por_dia(consultas: list[ConsultaRegistrada], inicio: date | None, hoje: date) -> list[tuple[date, int]]:
    """Os dias sem consulta entram com zero, para o gráfico não esconder lacunas."""
    contagem = Counter(c.criada_em.date() for c in consultas)
    if inicio is None:
        if not contagem:
            return []
        inicio = min(contagem)
    return [
        (inicio + timedelta(days=i), contagem[inicio + timedelta(days=i)])
        for i in range((hoje - inicio).days + 1)
    ]


def _por_projeto(consultas: list[ConsultaRegistrada]) -> list[tuple[str, int]]:
    """Agrupa pelo id; o rótulo é o nome da consulta mais recente, porque projetos são renomeados."""
    contagem: Counter[int | None] = Counter()
    nomes: dict[int | None, str] = {None: SEM_PROJETO}
    for consulta in sorted(consultas, key=lambda c: c.criada_em):
        contagem[consulta.projeto_id] += 1
        if consulta.projeto_id is not None:
            nomes[consulta.projeto_id] = consulta.projeto or SEM_PROJETO
    return [(nomes[projeto], n) for projeto, n in contagem.most_common()]


def _por_classe(consultas: list[ConsultaRegistrada]) -> list[tuple[ClasseAtivo, int]]:
    """Quantas consultas recuperaram ao menos um trecho de cada classe, na ordem A1 a A5."""
    contagem = Counter(classe for c in consultas for classe in c.classes)
    return [(classe, contagem[classe]) for classe in ClasseAtivo]
