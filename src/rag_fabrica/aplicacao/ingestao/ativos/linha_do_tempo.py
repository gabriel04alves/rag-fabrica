"""A linha do tempo por período: PRs e issues por mês, juntos enquanto cabem num chunk (SPEC-025)."""

from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence

from rag_fabrica.aplicacao.ingestao.ativos.mascara import Mascara
from rag_fabrica.aplicacao.ingestao.ativos.utils import contagem
from rag_fabrica.aplicacao.ingestao.selecao import classe_da_fonte
from rag_fabrica.aplicacao.segredos import mascarar
from rag_fabrica.dominio import Ativo, Captura, Discussao, MensagemCommit, TipoFonte


# Linha do tempo (SPEC-025): os meses se juntam em períodos enquanto o texto
# fica abaixo destes tetos, com folga para a janela de 60 linhas e 4.000
# caracteres; com os títulos cortados, um mês sozinho sempre cabe.
LINHAS_POR_PERIODO = 55


CARACTERES_POR_PERIODO = 3500


MAXIMO_TITULOS_MES = 5


MAXIMO_CARACTERES_TITULO = 80


def de_linha_do_tempo(
    captura: Captura,
    discussoes: Sequence[Discussao],
    mensagens: Sequence[MensagemCommit],
    mascara: Mascara,
) -> list[Ativo]:
    """A atividade por mês, sem LLM, para as perguntas de histórico (SPEC-025).

    Mês sem atividade fica de fora. Os meses se juntam em períodos
    consecutivos que cabem num chunk, e o link de cada um aponta para a página
    de commits do período no ramo padrão (RF12). A mesma camada bruta dá o
    mesmo texto (RNF03).
    """
    commits = Counter(f"{m.data:%Y-%m}" for m in {m.sha: m for m in mensagens}.values())
    titulos: dict[str, dict[str, list[tuple[int, str]]]] = defaultdict(lambda: defaultdict(list))
    for d in discussoes:
        if d.tipo is TipoFonte.PR and d.estado != "merged":
            continue  # PR fechado sem integrar não fez parte do desenvolvimento
        # O título já foi contado no ativo da discussão; aqui só se mascara.
        item = (d.numero, _titulo(mascarar(d.titulo)[0]))
        # Na camada bruta anterior à SPEC-025 não há as datas: fica o mês de abertura.
        if d.tipo is TipoFonte.PR:
            titulos[f"{d.integrada_em or d.criada_em:%Y-%m}"]["PRs integrados"].append(item)
            continue
        titulos[f"{d.criada_em:%Y-%m}"]["Issues abertas"].append(item)
        if d.estado == "closed":
            titulos[f"{d.fechada_em or d.criada_em:%Y-%m}"]["Issues fechadas"].append(item)

    periodos: list[list[tuple[str, list[str]]]] = []
    for mes in sorted(commits.keys() | titulos.keys()):
        bloco = (mes, _bloco_do_mes(mes, commits[mes], titulos.get(mes, {})))
        if periodos and _cabe_num_chunk(captura, [*periodos[-1], bloco]):
            periodos[-1].append(bloco)
        else:
            periodos.append([bloco])

    ativos = []
    for periodo in periodos:
        inicio, fim = periodo[0][0], periodo[-1][0]
        cabecalho, texto = _texto_do_periodo(captura, periodo)
        ativos.append(
            Ativo(
                tipo_fonte=TipoFonte.LINHA_DO_TEMPO,
                classe=classe_da_fonte(TipoFonte.LINHA_DO_TEMPO),
                caminho=f"linha-do-tempo/{inicio}/{fim}",
                sha=captura.sha,
                texto=mascara(texto),
                cabecalho=mascara(cabecalho),
                data=f"{inicio}-01",  # para ordenar com os outros A3
            )
        )
    return ativos


CATEGORIAS_LINHA_DO_TEMPO = ("PRs integrados", "Issues abertas", "Issues fechadas")


def _bloco_do_mes(mes: str, commits: int, titulos: Mapping[str, list[tuple[int, str]]]) -> list[str]:
    linhas = [f"{mes}: {contagem(commits, 'commit') if commits else 'sem commits'}."]
    for categoria in CATEGORIAS_LINHA_DO_TEMPO:
        if not (itens := sorted(titulos.get(categoria, []))):
            continue
        texto = "; ".join(f"#{n} {t}" for n, t in itens[:MAXIMO_TITULOS_MES])
        if (excedente := len(itens) - MAXIMO_TITULOS_MES) > 0:
            texto += f"; e mais {excedente}"
        linhas.append(f"  {categoria}: {texto}.")
    return linhas


def _titulo(titulo: str) -> str:
    titulo = " ".join(titulo.split())
    if len(titulo) > MAXIMO_CARACTERES_TITULO:
        return titulo[: MAXIMO_CARACTERES_TITULO - 1] + "…"
    return titulo


def _texto_do_periodo(captura: Captura, periodo: list[tuple[str, list[str]]]) -> tuple[str, str]:
    inicio, fim = periodo[0][0], periodo[-1][0]
    quando = f"em {inicio}" if inicio == fim else f"de {inicio} a {fim}"
    # "Linha do tempo", "histórico" e "desenvolvimento" ajudam a busca a achá-la (Riscos da spec).
    cabecalho = f"Linha do tempo (histórico do desenvolvimento) de {captura.repositorio.nome_completo}, {quando}"
    linhas = [
        cabecalho,
        "Por mês: commits em todos os ramos, PRs integrados e issues abertas e fechadas.",
        "",
        *(linha for _, bloco in periodo for linha in bloco),
    ]
    return cabecalho, "\n".join(linhas)


def _cabe_num_chunk(captura: Captura, periodo: list[tuple[str, list[str]]]) -> bool:
    _, texto = _texto_do_periodo(captura, periodo)
    return texto.count("\n") + 1 <= LINHAS_POR_PERIODO and len(texto) <= CARACTERES_POR_PERIODO
