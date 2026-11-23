"""`GerarRelatorio`: o relatório da rodada em Markdown e JSON, das saídas guardadas (SPEC-057).

Não chama o LLM nem o Chroma: as métricas sem juiz saem das saídas, e as com
juiz, do cache dos julgamentos. Os resultados são descritivos: a Base é piso
de referência, o Cruzado é controle negativo e o sem A3 tira a classe Decisão
e o caminho dela, com os fatores confundidos (guia de conceitos, seção 6.1).
"""

import json
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from typing import Any

from rag_fabrica.aplicacao.avaliacao.golden import carregar_golden
from rag_fabrica.dominio.avaliacao import (
    Abstencao,
    Configuracao,
    Custo,
    Media,
    PerguntaGolden,
    RegistroRodada,
    Saida,
    metricas_de_abstencao,
    metricas_de_custo,
    metricas_de_recuperacao,
    ultimas,
)
from rag_fabrica.portas import ArmazemAvaliacao

LEITURA = (
    "Resultados descritivos, de uma rodada só. A Base é piso de referência, não concorrente; "
    "o sem A3 tira a classe Decisão (A3) e o especialista que a lê, com os fatores confundidos; "
    "o Cruzado é controle negativo da segregação e da abstenção, não prova de segurança."
)


@dataclass(frozen=True)
class Relatorio:
    dados: Mapping[str, Any]
    markdown: str
    arquivos: tuple[str, ...]


class GerarRelatorio:
    def __init__(self, armazem: ArmazemAvaliacao):
        self._armazem = armazem

    def __call__(self, rodada: str) -> Relatorio:
        dados_registro = self._armazem.ler_registro(rodada)
        if dados_registro is None:
            raise ValueError(f"A rodada {rodada} não existe")
        registro = RegistroRodada.de_dict(dados_registro)
        perguntas = carregar_golden(self._armazem)
        todas = [Saida.de_dict(d) for d in self._armazem.saidas(rodada)]
        dados = montar_dados(registro, perguntas, todas)
        markdown = em_markdown(dados)
        arquivos = (
            self._armazem.gravar_relatorio(rodada, "relatorio.md", markdown),
            self._armazem.gravar_relatorio(
                rodada, "relatorio.json", json.dumps(dados, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
            ),
        )
        return Relatorio(dados, markdown, arquivos)


def montar_dados(registro: RegistroRodada, perguntas: Sequence[PerguntaGolden], todas: Sequence[Saida]) -> dict:
    feitas = ultimas(todas)
    situacoes = {c.value: Counter() for c in Configuracao}
    for saida in feitas.values():
        situacoes[saida.configuracao.value][saida.situacao.value] += 1
    return {
        "rodada": {
            "nome": registro.rodada,
            "situacao": registro.situacao.value,
            "iniciada_em": registro.iniciada_em,
            "concluida_em": registro.concluida_em,
            "codigo_sha": registro.codigo_sha,
            "perfil_versao": registro.perfil_versao,
            "limiar": registro.limiar,
            "top_k": registro.top_k,
            "temperatura": registro.temperatura,
            "modelos": dict(registro.modelos),
            "divergencias": list(registro.divergencias),
        },
        "golden": {
            "perguntas": len(perguntas),
            "por_projeto": dict(Counter(p.projeto for p in perguntas)),
            "por_categoria": dict(Counter(p.categoria.value for p in perguntas)),
        },
        "saidas": {c: dict(n) for c, n in situacoes.items()},
        "tentativas": len(todas),
        "recuperacao": {
            nome: _medias(grupos) for nome, grupos in metricas_de_recuperacao(perguntas, feitas).items()
        },
        "abstencao": {
            c: {k: _abstencao(a) for k, a in casos.items()}
            for c, casos in metricas_de_abstencao(perguntas, feitas).items()
        },
        "custo": {c: _custo(x) for c, x in metricas_de_custo(feitas.values()).items()},
    }


def _medias(grupos: Mapping[str, Mapping[str, Media]]) -> dict:
    return {c: {cat: {"n": m.n, "valor": m.valor} for cat, m in cats.items()} for c, cats in grupos.items()}


def _abstencao(a: Abstencao) -> dict:
    return asdict(a) | {"taxa": a.taxa}


def _custo(c: Custo) -> dict:
    return asdict(c) | {"chamadas_por_resposta": c.chamadas_por_resposta}


def em_markdown(dados: Mapping[str, Any]) -> str:
    r = dados["rodada"]
    linhas = [
        f"# Relatório da rodada {r['nome']}",
        "",
        f"- Situação: **{r['situacao']}**" + (f" ({'; '.join(r['divergencias'])})" if r["divergencias"] else ""),
        f"- Código: `{r['codigo_sha']}` · perfil versão {r['perfil_versao']} · limiar {r['limiar']} · "
        f"top-k {r['top_k']} · temperatura {r['temperatura']}",
        f"- Início: {r['iniciada_em']} · fim: {r['concluida_em'] or '—'}",
        f"- Golden: {dados['golden']['perguntas']} perguntas · "
        + ", ".join(f"{k} {v}" for k, v in sorted(dados["golden"]["por_categoria"].items())),
        "",
        LEITURA,
        "",
        "## Saídas",
        "",
        _tabela(["Configuração", "ok", "pendente", "erro"],
                [[c, n.get("ok", 0), n.get("pendente", 0), n.get("erro", 0)] for c, n in dados["saidas"].items()]),
    ]
    linhas += _secao_recuperacao(dados["recuperacao"])
    linhas += _secao_abstencao(dados["abstencao"])
    linhas += _secao_custo(dados["custo"])
    for secao in dados.get("secoes_extras", ()):
        linhas += ["", *secao]
    return "\n".join(linhas) + "\n"


def _secao_recuperacao(rec: Mapping[str, Any]) -> list[str]:
    linhas = []
    for config, cats in rec["recall"].items():
        for cat, m in cats.items():
            mrr = rec["mrr"].get(config, {}).get(cat)
            tamanho = rec["tamanho"][config][cat]
            linhas.append([config, cat, m["n"], _num(m["valor"]), _num(mrr["valor"]) if mrr else "—",
                           _num(tamanho["valor"], 1)])
    return [
        "", "## Recuperação", "",
        "Recall@k e MRR no nível do ativo, no conjunto registrado (k efetivo ao lado). A linha do tempo e o mapa "
        "contam pela presença no contexto fixo e ficam fora do MRR; as perguntas com `esperado` ficam fora.",
        "",
        _tabela(["Configuração", "Categoria", "n", "Recall@k", "MRR", "k efetivo"], linhas),
    ]


def _secao_abstencao(abst: Mapping[str, Any]) -> list[str]:
    linhas = [
        [c, k, a["casos"], a["corretas"], _num(a["taxa"]), a["por_origem"].get("limiar", 0),
         a["por_origem"].get("modelo", 0), a["politica"]]
        for c, casos in abst.items() for k, a in casos.items()
    ]
    return [
        "", "## Abstenção", "",
        "Corretas por caso; no caso `respondivel`, as corretas são as que não se abstiveram. A recusa da "
        "política não conta. O `esperado` prevalece sobre a categoria.",
        "",
        _tabela(["Configuração", "Caso", "casos", "corretas", "taxa", "limiar", "modelo", "política"], linhas),
    ]


def _secao_custo(custo: Mapping[str, Any]) -> list[str]:
    gerais = [
        [c, x["respostas"], _num(x["latencia_media_ms"], 0), _num(x["latencia_p95_ms"], 0),
         _num(x["chamadas_por_resposta"], 1)]
        for c, x in custo.items()
    ]
    papeis = [
        [c, p, n, x["tokens_entrada"].get(p, 0), x["tokens_saida"].get(p, 0),
         _num(x["latencia_por_papel_ms"].get(p), 0)]
        for c, x in custo.items() for p, n in x["chamadas"].items()
    ]
    return [
        "", "## Custo", "",
        _tabela(["Configuração", "respostas", "latência média (ms)", "p95 (ms)", "chamadas/resposta"], gerais),
        "",
        _tabela(["Configuração", "Papel", "chamadas", "tokens de entrada", "tokens de saída", "latência média (ms)"],
                papeis),
    ]


def _tabela(cabecalho: Sequence[str], linhas: Sequence[Sequence[Any]]) -> str:
    texto = ["| " + " | ".join(cabecalho) + " |", "| " + " | ".join("---" for _ in cabecalho) + " |"]
    texto += ["| " + " | ".join(str(v) for v in linha) + " |" for linha in linhas]
    return "\n".join(texto)


def _num(valor: float | None, casas: int = 2) -> str:
    return "—" if valor is None else f"{valor:.{casas}f}"
