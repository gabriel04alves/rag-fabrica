"""O mapa do repositório: um ativo com a estrutura, para situar o modelo (SPEC-038)."""

from collections import Counter
from fnmatch import fnmatchcase
from pathlib import PurePosixPath

from rag_fabrica.aplicacao.ingestao.ativos.mascara import Mascara
from rag_fabrica.aplicacao.ingestao.ativos.utils import contagem
from rag_fabrica.aplicacao.ingestao.selecao import DIRETORIOS_IGNORADOS, classe_da_fonte
from rag_fabrica.dominio import Ativo, Captura, TipoFonte


# Mapa do repositório (SPEC-038): com estes tetos o texto fica em até 57
# linhas, abaixo da janela de 60, e o mapa tende a ser um chunk só. Até 3
# níveis, o maior repositório da organização tem 60 pastas.
PROFUNDIDADE_MAPA = 3


MAXIMO_PASTAS_MAPA = 35


MAXIMO_ARQUIVOS_CHAVE = 12


MAXIMO_EXTENSOES = 8


# Dependências e gerados ficam fora; `migrations/` diz a estrutura de um projeto Django.
PASTAS_FORA_DO_MAPA = DIRETORIOS_IGNORADOS - {"migrations"}


# Pelo nome em minúsculas: documentação de entrada, manifestos, contêiner e build.
ARQUIVOS_CHAVE = (
    "readme*", "contributing*",
    "package.json", "pyproject.toml", "requirements*.txt", "setup.py", "setup.cfg", "pipfile",
    "manage.py", "composer.json", "pom.xml", "build.gradle*", "go.mod", "cargo.toml", "gemfile",
    "dockerfile*", "docker-compose*.yml", "docker-compose*.yaml", "compose.yml", "compose.yaml",
    "makefile", "procfile", "tsconfig.json", "vite.config.*", "vue.config.*", "nuxt.config.*",
    "next.config.*", "webpack.config.*", "angular.json", "quasar.config.*",
)


PASTA_DE_CI = ".github/workflows/"


def de_mapa(captura: Captura, mascara: Mascara) -> Ativo:
    """A estrutura do ramo padrão, sem LLM, para as perguntas sobre o projeto inteiro (SPEC-038).

    O texto não tem data: a mesma captura dá o mesmo texto. O link aponta para
    a árvore do repositório no SHA ingerido (RF12).
    """
    caminhos = sorted(
        c for c in set(captura.arvore)
        if not PASTAS_FORA_DO_MAPA & set(PurePosixPath(c).parts[:-1])
    )
    pastas: Counter[str] = Counter()
    for caminho in caminhos:
        partes = PurePosixPath(caminho).parts[:-1]
        for n in range(1, len(partes) + 1):
            pastas["/".join(partes[:n])] += 1
    na_raiz = sum(1 for c in caminhos if "/" not in c)

    ramo = next((r.nome for r in captura.ramos if r.padrao), "")
    no_ramo = f" no ramo {ramo}" if ramo else ""
    cabecalho = f"Mapa do repositório {captura.repositorio.nome_completo}{no_ramo} (commit {captura.sha[:7]})"
    partes_texto = [
        f"{cabecalho}\n{contagem(len(caminhos), 'arquivo')} em {contagem(len(pastas), 'pasta')}.",
        f"Pastas, até {PROFUNDIDADE_MAPA} níveis, com o número de arquivos:\n"
        + "\n".join(_linhas_pastas(pastas, na_raiz)),
    ]
    if linhas := _linhas_arquivos_chave(caminhos):
        partes_texto.append("Arquivos-chave:\n" + "\n".join(linhas))
    if extensoes := _extensoes(caminhos):
        partes_texto.append(f"Extensões mais comuns: {extensoes}")
    return Ativo(
        tipo_fonte=TipoFonte.MAPA,
        classe=classe_da_fonte(TipoFonte.MAPA),
        caminho="mapa",
        sha=captura.sha,
        texto=mascara("\n\n".join(partes_texto)),
        cabecalho=mascara(cabecalho),
    )


def _linhas_pastas(pastas: Counter[str], na_raiz: int) -> list[str]:
    """As pastas mais cheias até o teto, em ordem de caminho e indentadas.

    A mãe tem pelo menos tantos arquivos quanto a filha e vence o empate pela
    profundidade, então nenhuma filha aparece sem a mãe.
    """
    candidatas = [p for p in pastas if p.count("/") < PROFUNDIDADE_MAPA]
    escolhidas = sorted(candidatas, key=lambda p: (-pastas[p], p.count("/"), p))[:MAXIMO_PASTAS_MAPA]
    linhas = [f"- na raiz: {contagem(na_raiz, 'arquivo')}"] if na_raiz else []
    linhas += [f"{'  ' * p.count('/')}- {p}/ ({pastas[p]})" for p in sorted(escolhidas, key=lambda p: p.split("/"))]
    if excedente := len(candidatas) - len(escolhidas):
        linhas.append(f"- e mais {contagem(excedente, 'pasta')}")
    return linhas


def _linhas_arquivos_chave(caminhos: list[str]) -> list[str]:
    chave = sorted(
        (c for c in caminhos if c.startswith(PASTA_DE_CI) or _e_arquivo_chave(c)),
        key=lambda c: (c.count("/"), c),
    )
    linhas = [f"- {c}" for c in chave[:MAXIMO_ARQUIVOS_CHAVE]]
    if (excedente := len(chave) - MAXIMO_ARQUIVOS_CHAVE) > 0:
        linhas.append(f"- e mais {excedente} arquivo{'s' if excedente > 1 else ''}-chave")
    return linhas


def _e_arquivo_chave(caminho: str) -> bool:
    nome = PurePosixPath(caminho).name.lower()
    return any(fnmatchcase(nome, padrao) for padrao in ARQUIVOS_CHAVE)


def _extensoes(caminhos: list[str]) -> str:
    contagem = Counter(s for c in caminhos if (s := PurePosixPath(c).suffix.lower()))
    ordem = sorted(contagem, key=lambda e: (-contagem[e], e))
    texto = ", ".join(f"{e} ({contagem[e]})" for e in ordem[:MAXIMO_EXTENSOES])
    if (excedente := len(ordem) - MAXIMO_EXTENSOES) > 0:
        texto += f", e outras {excedente}"
    return texto
