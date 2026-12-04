"""CLI da avaliação: só lê o índice e chama os casos de uso (RF19, SPEC-057).

    uv run rag-avaliacao validar
    uv run rag-avaliacao rodar [--rodada ID] [--configuracoes base,agentico,sem-a3,cruzado] [--versao-perfil N] [--estimar]
    uv run rag-avaliacao julgar --rodada ID [--estimar]
    uv run rag-avaliacao relatorio --rodada ID
    uv run rag-avaliacao uso --banco CAMINHO --desde AAAA-MM-DD --ate AAAA-MM-DD

`validar` confere cada ativo de referência do golden (`RAG_GOLDEN`) contra o
catálogo do índice: caminho em algum ramo, issue, PR, commit por prefixo,
período da linha do tempo e diretório de autoria. Sai com 1 se houver problema
grave; o aviso (o ativo do ramo fora do índice) não impede a rodada.

`rodar` roda as quatro configurações pelo mesmo `responder` do app, com o
modo multiagente e sem fallback (RF19), e guarda as saídas em
`RAG_DIR_DADOS/avaliacao/<rodada>/`. Sem `--rodada`, começa uma rodada nova
com a data e a hora no nome; com ela, retoma a rodada e refaz só as pendentes.
Sai com 2 quando para numa pendência de cota ou sobrecarga: rode de novo
depois. Carrega o embedder: rode com o app e o worker parados. `--estimar` só
mostra as chamadas ao LLM previstas e máximas por modelo, das perguntas
pendentes, sem chamar o LLM nem carregar o embedder.

`julgar` passa as saídas ao juiz do RAGAS (`RAG_MODELO_JUIZ`, ADR-0035): a
fidelidade e a correção factual, com cache por entrada e por juiz. Recusa o
juiz que é modelo da rodada. Sai com 2 numa pendência de cota: rode de novo.
`--estimar` mostra os itens, as chamadas e os tokens que faltam, sem o LLM.

`relatorio` grava `relatorio.md` e `relatorio.json` na pasta da rodada, das
saídas guardadas e do cache dos julgamentos, sem chamar o LLM nem o Chroma.

`uso` lê uma cópia do `catalogo.db` da versão de teste, só para leitura, e
imprime em Markdown as consultas do chat por projeto no período (as datas no
fuso de São Paulo, o fim inclusive), sem o texto das perguntas nem dos
comentários (RNF04).
"""

import argparse
import sys
from collections import Counter
from datetime import date, datetime, time, timedelta
from pathlib import Path

from rag_fabrica.composicao import FUSO, carregar_configuracao
from rag_fabrica.aplicacao.avaliacao.congelamento import RodadaRecusada
from rag_fabrica.aplicacao.avaliacao.julgamento import JuizRecusado
from rag_fabrica.composicao.servicos_avaliacao import (
    montar_estimativa,
    montar_julgamento,
    montar_relatorio,
    montar_rodada,
    montar_uso,
    montar_validacao,
)
from rag_fabrica.dominio.avaliacao import Configuracao, GoldenInvalido, Saida, SituacaoRodada


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="rag-avaliacao", description="Avaliação do RAG (SPEC-057)")
    comandos = parser.add_subparsers(dest="comando", required=True)
    comandos.add_parser("validar", help="Confere o golden contra o catálogo do índice")
    rodar = comandos.add_parser("rodar", help="Roda as quatro configurações, retomando as pendentes")
    rodar.add_argument("--rodada", help="Nome da rodada a retomar; sem ele, começa uma nova")
    rodar.add_argument("--configuracoes", type=_configuracoes, default=tuple(Configuracao),
                       help="Separadas por vírgula: base, agentico, sem-a3, cruzado")
    rodar.add_argument("--versao-perfil", type=int, help="Versão do perfil; sem ela, a ativa")
    rodar.add_argument("--estimar", action="store_true", help="Só mostra as chamadas previstas, sem o LLM")
    julgar = comandos.add_parser("julgar", help="Julga as saídas com o RAGAS, retomando o que falta")
    julgar.add_argument("--rodada", required=True, help="Nome da rodada")
    julgar.add_argument("--estimar", action="store_true", help="Só mostra o que falta julgar, sem o LLM")
    relatorio = comandos.add_parser("relatorio", help="Grava o relatório da rodada, sem chamar o LLM")
    relatorio.add_argument("--rodada", required=True, help="Nome da rodada")
    uso = comandos.add_parser("uso", help="Relatório de uso de uma cópia do banco, sem texto")
    uso.add_argument("--banco", type=Path, required=True, help="A cópia do catalogo.db")
    uso.add_argument("--desde", type=date.fromisoformat, required=True, help="AAAA-MM-DD, inclusive")
    uso.add_argument("--ate", type=date.fromisoformat, required=True, help="AAAA-MM-DD, inclusive")
    args = parser.parse_args(argv)
    if args.comando == "uso":
        return _uso(args.banco, args.desde, args.ate)
    if args.comando == "relatorio":
        return _relatorio(args.rodada)
    if args.comando == "julgar":
        return _julgar(args.rodada, args.estimar)
    if args.comando == "validar":
        return _validar()
    if args.comando == "rodar" and args.estimar:
        return _estimar(args.rodada, args.configuracoes, args.versao_perfil)
    if args.comando == "rodar":
        return _rodar(args.rodada or datetime.now().strftime("%Y%m%d-%H%M%S"), args.configuracoes, args.versao_perfil)
    return 2  # pragma: no cover - o argparse exige um comando


def _configuracoes(texto: str) -> tuple[Configuracao, ...]:
    try:
        return tuple(Configuracao(c.strip()) for c in texto.split(",") if c.strip())
    except ValueError:
        raise argparse.ArgumentTypeError(f"use {', '.join(c.value for c in Configuracao)}") from None


def _uso(banco: Path, desde: date, ate: date) -> int:
    from rag_fabrica.aplicacao.avaliacao.uso import uso_em_markdown

    inicio = datetime.combine(desde, time(), FUSO)
    fim = datetime.combine(ate + timedelta(days=1), time(), FUSO)
    try:
        relatorio = montar_uso(banco)(inicio, fim)
    except (FileNotFoundError, ValueError) as erro:
        print(f"Relatório de uso: {erro}", file=sys.stderr)
        return 1
    print(uso_em_markdown(relatorio), end="")
    return 0


def _julgar(rodada: str, estimar: bool) -> int:
    try:
        julgar = montar_julgamento(carregar_configuracao())
        if estimar:
            e = julgar.estimar(rodada)
            print(f"juiz {e.juiz}: " + ", ".join(f"{m} {n}" for m, n in e.itens.items()))
            print(f"{e.chamadas} chamadas, cerca de {e.tokens_entrada} tokens de entrada")
            return 0
        resumo = julgar(rodada, lambda j: print(
            f"{j.pergunta} · {j.configuracao.value} · {j.metrica.value} · {j.valor}", file=sys.stderr
        ))
    except (JuizRecusado, ValueError, GoldenInvalido) as erro:
        print(str(erro), file=sys.stderr)
        return 1
    print(f"juiz {resumo.juiz}: {resumo.julgados} julgados, {resumo.sem_juiz} sem o juiz, "
          f"{resumo.do_cache} do cache, {resumo.erros} com erro")
    if resumo.pendente:
        print(f"Parou na pendência {resumo.pendente}: rode de novo", file=sys.stderr)
        return 2
    return 0


def _relatorio(rodada: str) -> int:
    try:
        relatorio = montar_relatorio(carregar_configuracao())(rodada)
    except (ValueError, GoldenInvalido) as erro:
        print(str(erro), file=sys.stderr)
        return 1
    for arquivo in relatorio.arquivos:
        print(arquivo)
    return 0


def _estimar(rodada: str | None, configuracoes: tuple[Configuracao, ...], versao_perfil: int | None) -> int:
    estimativa = montar_estimativa(carregar_configuracao())(rodada, configuracoes, versao_perfil)
    print(f"perfil versão {estimativa.perfil_versao}")
    print("pendentes: " + ", ".join(f"{c.value} {n}" for c, n in estimativa.pendentes.items()))
    print("chamadas ao LLM por modelo (previstas · máximas):")
    for modelo in sorted(estimativa.maximas):
        print(f"  {modelo}: {estimativa.previstas.get(modelo, 0):.0f} · {estimativa.maximas[modelo]}")
    print(f"total: {estimativa.total_previsto:.0f} previstas, {estimativa.total_maximo} no máximo")
    return 0


def _rodar(rodada: str, configuracoes: tuple[Configuracao, ...], versao_perfil: int | None) -> int:
    def progresso(saida: Saida) -> None:
        desfecho = saida.erro or ("abstenção" if saida.abstencao else f"{len(saida.fontes)} fontes")
        print(f"{saida.pergunta} · {saida.configuracao.value} · {saida.situacao.value} · {desfecho}", file=sys.stderr)

    try:
        resumo = montar_rodada(carregar_configuracao())(rodada, configuracoes, versao_perfil, progresso)
    except (RodadaRecusada, GoldenInvalido) as erro:
        print(f"Rodada recusada: {erro}", file=sys.stderr)
        return 1
    print(f"rodada {resumo.rodada}: {resumo.respondidas} respondidas, {resumo.erros} com erro, "
          f"{resumo.restantes} restantes, situação {resumo.situacao.value}")
    for divergencia in resumo.divergencias:
        print(f"divergência: {divergencia}")
    if resumo.pendente:
        print(f"Parou na pendência {resumo.pendente}: rode de novo com --rodada {resumo.rodada}", file=sys.stderr)
        return 2
    return 1 if resumo.situacao is SituacaoRodada.INVALIDA else 0


def _validar() -> int:
    try:
        validacao = montar_validacao(carregar_configuracao())()
    except GoldenInvalido as erro:
        print(str(erro), file=sys.stderr)
        return 1
    except FileNotFoundError as erro:
        print(f"Golden não encontrado: {erro.filename}", file=sys.stderr)
        return 1
    perguntas = validacao.perguntas
    por_categoria = Counter(p.categoria.value for p in perguntas)
    por_projeto = Counter(p.projeto for p in perguntas)
    print(f"{len(perguntas)} perguntas")
    print("por projeto: " + ", ".join(f"{k} {v}" for k, v in sorted(por_projeto.items())))
    print("por categoria: " + ", ".join(f"{k} {v}" for k, v in sorted(por_categoria.items())))
    for problema in validacao.problemas:
        rotulo = "ERRO" if problema.grave else "aviso"
        print(f"{rotulo} {problema.pergunta}: {problema.motivo}")
    if not validacao.valido:
        print("O golden não confere com o índice.", file=sys.stderr)
        return 1
    print("O golden confere com o índice.")
    return 0
