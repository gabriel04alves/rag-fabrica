"""`RelatorioDeUso`: o resultado naturalístico, das consultas e dos votos da versão de teste (SPEC-057).

Lê uma cópia do banco, só para leitura, num período. O texto das perguntas e dos
comentários não sai (RNF04, decisão da SPEC-013); os usuários entram só na
contagem de distintos.
"""

from datetime import datetime

from rag_fabrica.dominio.avaliacao import RelatorioUso, UsoDoGrupo, agregar_uso
from rag_fabrica.portas import LeituraUso


class RelatorioDeUso:
    def __init__(self, leitura: LeituraUso):
        self._leitura = leitura

    def __call__(self, desde: datetime, ate: datetime) -> RelatorioUso:
        if ate <= desde:
            raise ValueError("O fim do período precisa vir depois do início")
        return agregar_uso(self._leitura.consultas(desde, ate), desde, ate)


def uso_em_markdown(relatorio: RelatorioUso) -> str:
    linhas = [
        "# Relatório de uso",
        "",
        f"Consultas do chat de {relatorio.desde:%Y-%m-%d %H:%M} a {relatorio.ate:%Y-%m-%d %H:%M} "
        f"({relatorio.desde:%Z}), fim exclusivo. Sem o texto das perguntas nem dos comentários (RNF04).",
        "",
        "| Projeto | consultas | usuários distintos | erros | abstenções (por origem) | taxa de abstenção | "
        "avaliadas | votos positivos |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for nome, grupo in [*relatorio.por_projeto.items(), ("**Total**", relatorio.total)]:
        linhas.append(_linha(nome, grupo))
    return "\n".join(linhas) + "\n"


def _linha(nome: str, g: UsoDoGrupo) -> str:
    origens = ", ".join(f"{o} {n}" for o, n in g.abstencoes.items()) or "0"
    return (
        f"| {nome} | {g.consultas} | {g.usuarios} | {g.erros} | {origens} | {_taxa(g.taxa_abstencao)} | "
        f"{g.avaliadas} | {g.positivas} ({_taxa(g.taxa_positiva)}) |"
    )


def _taxa(valor: float | None) -> str:
    return "—" if valor is None else f"{valor:.0%}"
