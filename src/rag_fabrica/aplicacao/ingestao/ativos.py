"""Camada prata: arquivos, issues, PRs, commits, autoria, mapa e linha do tempo viram ativos (RF13, RF15, RF18).

Cada ativo sai daqui com a classe da taxonomia e o texto já mascarado, antes
de qualquer chunk ou embedding. O texto de uma discussão ou de um commit
começa pelo cabeçalho, que o chunking repete nos chunks seguintes.
"""

from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from fnmatch import fnmatchcase
from pathlib import PurePosixPath

from rag_fabrica.aplicacao.segredos import mascarar
from rag_fabrica.aplicacao.ingestao.selecao import (
    DIRETORIOS_IGNORADOS,
    classe_da_fonte,
    classificar,
    tipo_do_arquivo,
)
from rag_fabrica.dominio import (
    Arquivo,
    Ativo,
    Captura,
    ClasseAtivo,
    ClasseRamo,
    Discussao,
    MensagemCommit,
    TipoFonte,
    ramo_citavel,
)
from rag_fabrica.dominio.ingestao.autoria import autores_por_caminho, contribuicoes, handle

# Um commit que toca muitos arquivos não precisa listar todos para ser achado.
MAXIMO_ARQUIVOS_COMMIT = 20

# Ativos A5 de texto: o repositório e os diretórios até esta profundidade, os
# mais mexidos primeiro, para o custo de embedding ficar em poucas dezenas.
PROFUNDIDADE_AUTORIA = 2
MAXIMO_DIRETORIOS_AUTORIA = 40
AUTORES_POR_RESUMO = 10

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

# Linha do tempo (SPEC-025): os meses se juntam em períodos enquanto o texto
# fica abaixo destes tetos, com folga para a janela de 60 linhas e 4.000
# caracteres; com os títulos cortados, um mês sozinho sempre cabe.
LINHAS_POR_PERIODO = 55
CARACTERES_POR_PERIODO = 3500
MAXIMO_TITULOS_MES = 5
MAXIMO_CARACTERES_TITULO = 80


class _Mascara:
    """Mascara cada texto e soma as ocorrências do repositório."""

    def __init__(self):
        self.total = 0

    def __call__(self, texto: str) -> str:
        texto, n = mascarar(texto)
        self.total += n
        return texto


def montar_ativos(
    captura: Captura,
    discussoes: Sequence[Discussao],
    mensagens: Sequence[MensagemCommit],
    logins: Mapping[str, str | None] | None = None,
) -> tuple[list[Ativo], int]:
    """Os ativos do repositório e quantos segredos foram mascarados.

    `logins` leva o id opaco de cada autor de commit ao login do GitHub. Sem
    ele, os ativos saem sem autoria e não há ativos A5.
    """
    logins = logins or {}
    mascara = _Mascara()
    por_caminho = autores_por_caminho(mensagens, logins) if logins else {}
    ativos = [
        _de_arquivo(arquivo, classe, captura, mascara, por_caminho.get(arquivo.caminho, ()))
        for arquivo in captura.arquivos
        if (classe := classificar(arquivo.caminho, arquivo.conteudo)) is not None
    ]
    ativos += [_de_discussao(d, captura.sha, mascara) for d in discussoes]
    ativos += [_de_commit(m, mascara, logins) for m in mensagens]
    if logins:
        ativos += _de_autoria(captura, mensagens, logins)
    if captura.arvore:
        ativos.append(_de_mapa(captura, mascara))
    ativos += _de_linha_do_tempo(captura, discussoes, mensagens, mascara)
    return ativos, mascara.total


def _de_arquivo(
    arquivo: Arquivo, classe: ClasseAtivo, captura: Captura, mascara: _Mascara, autores: tuple[str, ...]
) -> Ativo:
    """Cada versão de arquivo cita a ponta de um ramo onde ela existe (RF12, ADR-0017)."""
    ramo, sha = "", captura.sha
    if arquivo.ramos:
        citado = ramo_citavel(arquivo.ramos, captura.ramos)
        ramo, sha = citado.nome, citado.sha
    # Só em ramos em andamento: a busca o deixa para depois do principal e da integração (SPEC-043).
    classes = {r.nome: r.classe for r in captura.ramos}
    em_andamento = bool(arquivo.ramos) and all(classes.get(n) is ClasseRamo.EM_ANDAMENTO for n in arquivo.ramos)
    return Ativo(
        tipo_fonte=tipo_do_arquivo(classe),
        classe=classe,
        caminho=arquivo.caminho,
        sha=sha,
        texto=mascara(arquivo.conteudo),
        blob=arquivo.blob,
        ramos=arquivo.ramos,
        ramo=ramo,
        em_andamento=em_andamento,
        autores=autores,
    )


def _de_discussao(discussao: Discussao, sha: str, mascara: _Mascara) -> Ativo:
    rotulo = "Issue" if discussao.tipo is TipoFonte.ISSUE else "PR"
    cabecalho = f"{rotulo} #{discussao.numero}: {mascara(discussao.titulo)} ({discussao.estado})"
    # Login nulo é conta apagada ou bruto anterior à SPEC-008: o autor fica de fora.
    por = f" por {handle(discussao.autor)}" if discussao.autor else ""
    partes = [f"{cabecalho}\nAberta{por} em {discussao.criada_em:%Y-%m-%d}."]
    if corpo := discussao.corpo.strip():
        partes.append(mascara(corpo))
    for comentario in discussao.comentarios:
        onde = f"Comentário de revisão em {comentario.caminho}" if comentario.caminho else "Comentário"
        if comentario.autor:
            onde += f" de {handle(comentario.autor)}"
        partes.append(f"{onde}, em {comentario.criado_em:%Y-%m-%d}:\n{mascara(comentario.corpo.strip())}")
    return Ativo(
        tipo_fonte=discussao.tipo,
        classe=classe_da_fonte(discussao.tipo),
        caminho=discussao.localizador,
        sha=sha,
        texto="\n\n".join(partes),
        cabecalho=cabecalho,
        ramos=discussao.ramos,  # só o PR tem; servem ao filtro do ramo nomeado (SPEC-043)
        autores=(handle(discussao.autor),) if discussao.autor else (),
        data=f"{discussao.criada_em:%Y-%m-%d}",
    )


def _de_commit(commit: MensagemCommit, mascara: _Mascara, logins: Mapping[str, str | None]) -> Ativo:
    mensagem = mascara(commit.mensagem)
    titulo, _, resto = mensagem.partition("\n")
    # Só com o autor consultado; sem a consulta, o commit sai sem autoria.
    autores = (handle(logins[commit.autor]),) if commit.autor in logins else ()
    por = f" por {autores[0]}" if autores else ""
    cabecalho = f"Commit {commit.sha[:7]} ({commit.data:%Y-%m-%d}){por}: {titulo}"
    partes = [cabecalho]
    if resto := resto.strip():
        partes.append(resto)
    if commit.arquivos:
        listados = "\n".join(f"- {a}" for a in commit.arquivos[:MAXIMO_ARQUIVOS_COMMIT])
        excedente = len(commit.arquivos) - MAXIMO_ARQUIVOS_COMMIT
        if excedente > 0:
            listados += f"\n- e mais {excedente} arquivos"
        partes.append(f"Arquivos alterados:\n{listados}")
    return Ativo(
        tipo_fonte=TipoFonte.COMMIT,
        classe=classe_da_fonte(TipoFonte.COMMIT),
        caminho=commit.localizador,
        sha=commit.sha,
        texto="\n\n".join(partes),
        cabecalho=cabecalho,
        # O link é do commit, não de um ramo: os ramos servem só ao filtro (SPEC-043).
        ramos=commit.ramos,
        autores=autores,
        data=f"{commit.data:%Y-%m-%d}",
    )


def _de_autoria(
    captura: Captura, mensagens: Sequence[MensagemCommit], logins: Mapping[str, str | None]
) -> list[Ativo]:
    """Resumos A5: quem mais mexeu no repositório e em cada diretório (RF13).

    O texto é recuperável por "quem trabalhou em X?", e o link aponta para o
    histórico do diretório no SHA ingerido (RF12).
    """
    diretorios: dict[str, int] = {}
    for arquivo in captura.arquivos:
        partes = PurePosixPath(arquivo.caminho).parts[:-1]
        for n in range(1, min(len(partes), PROFUNDIDADE_AUTORIA) + 1):
            diretorio = "/".join(partes[:n])
            diretorios[diretorio] = diretorios.get(diretorio, 0) + 1
    escolhidos = sorted(diretorios, key=lambda d: (-diretorios[d], d))[:MAXIMO_DIRETORIOS_AUTORIA]
    ativos = []
    for diretorio in ["", *sorted(escolhidos)]:
        quem = contribuicoes(mensagens, logins, diretorio)[:AUTORES_POR_RESUMO]
        if not quem:
            continue
        de, em = (f"de {diretorio}/", f"em {diretorio}/") if diretorio else ("do repositório", "no repositório")
        cabecalho = f"Autoria {de} em {captura.repositorio.nome_completo}"
        linhas = [
            f"- {c.handle}: {c.commits} commit{'s' if c.commits > 1 else ''}, "
            f"de {c.primeira:%Y-%m} a {c.ultima:%Y-%m}"
            for c in quem
        ]
        ativos.append(
            Ativo(
                tipo_fonte=TipoFonte.AUTORIA,
                classe=ClasseAtivo.AUTORIA,
                caminho=f"autoria/{diretorio}" if diretorio else "autoria",
                sha=captura.sha,
                texto=f"{cabecalho}\nQuem mais fez commits {em}, do que mais fez ao que menos fez:\n"
                + "\n".join(linhas),
                cabecalho=cabecalho,
                autores=tuple(c.handle for c in quem),
            )
        )
    return ativos


def _de_mapa(captura: Captura, mascara: _Mascara) -> Ativo:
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
        f"{cabecalho}\n{_contagem(len(caminhos), 'arquivo')} em {_contagem(len(pastas), 'pasta')}.",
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
    linhas = [f"- na raiz: {_contagem(na_raiz, 'arquivo')}"] if na_raiz else []
    linhas += [f"{'  ' * p.count('/')}- {p}/ ({pastas[p]})" for p in sorted(escolhidas, key=lambda p: p.split("/"))]
    if excedente := len(candidatas) - len(escolhidas):
        linhas.append(f"- e mais {_contagem(excedente, 'pasta')}")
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


def _contagem(n: int, singular: str) -> str:
    return f"{n} {singular}{'s' if n != 1 else ''}"


def _de_linha_do_tempo(
    captura: Captura,
    discussoes: Sequence[Discussao],
    mensagens: Sequence[MensagemCommit],
    mascara: _Mascara,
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
    linhas = [f"{mes}: {_contagem(commits, 'commit') if commits else 'sem commits'}."]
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
