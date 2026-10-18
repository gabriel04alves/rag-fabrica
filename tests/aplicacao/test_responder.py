"""`responder` testado com portas falsas, sem rede (SPEC-001)."""

from dataclasses import replace

import pytest

from rag_fabrica.aplicacao.ingerir import Ingerir
from rag_fabrica.aplicacao.responder import RESPOSTA_SEM_TRECHOS, Responder
from rag_fabrica.dominio import ClasseAtivo, Repositorio, RepositorioIndexado, TipoFonte
from tests import fakes

ARQUIVOS = {
    "README.md": "# Portal\nPara rodar o portal use docker compose up.",
    "src/login.py": "def login(usuario, senha):\n    return autenticar(usuario, senha)",
    "src/banco.py": "def conectar():\n    return postgres()",
}

COLECAO = "repo-fabrica-ifc-portal__falso-64__janela-60-15"


@pytest.fixture
def ambiente():
    embedder, indice, catalogo = fakes.EmbedderFalso(), fakes.IndiceFalso(), fakes.CatalogoFalso()
    ingerir = Ingerir(fakes.ColetorFalso(ARQUIVOS, sha="abc123"), embedder, indice, catalogo, fakes.RelogioFalso(), **fakes.sem_a3())
    ingerir(fakes.REPO)
    return embedder, indice, catalogo


def _responder(ambiente, resposta: str, k: int = 8):
    embedder, indice, catalogo = ambiente
    gerador = fakes.GeradorFalso(resposta)
    caso = Responder(embedder, indice, gerador, catalogo, fakes.RelogioFalso(passo=0.25), k=k)
    return caso, gerador, catalogo


def _texto_do_trecho(conteudo: str, n: int) -> str:
    return conteudo.split(f'<trecho n="{n}"')[1].split("</trecho>")[0]


def test_resposta_cita_fonte_com_permalink_no_sha(ambiente):
    caso, gerador, catalogo = _responder(ambiente, "")
    escopo = catalogo.listar_repositorios()
    # Descobre qual número o trecho do login recebeu e cita esse número.
    gerador.resposta = "placeholder"
    caso("Como funciona o login?", escopo)
    conteudo = gerador.chamadas[0][1]
    n = next(i for i in range(1, 4) if "def login" in _texto_do_trecho(conteudo, i))
    gerador.resposta = f"O login chama `autenticar` [{n}]."

    resposta = caso("Como funciona o login?", escopo)

    assert resposta.fontes_citadas
    assert [f.permalink() for f in resposta.fontes] == [
        "https://github.com/fabrica-ifc/portal/blob/abc123/src/login.py#L1-L2"
    ]
    assert resposta.texto == "O login chama `autenticar` [1]."


def test_citacoes_sao_renumeradas_na_ordem_das_fontes(ambiente):
    caso, _, catalogo = _responder(ambiente, "A [3] e B [1], de novo A [3]. Inválida [9].")
    resposta = caso("login banco docker", catalogo.listar_repositorios())
    assert resposta.texto == "A [1] e B [2], de novo A [1]. Inválida [9]."
    assert len(resposta.fontes) == 2


def test_uma_so_chamada_ao_llm_com_regras_fixas_e_contexto_como_dado(ambiente):
    caso, gerador, catalogo = _responder(ambiente, "ok [1]")
    caso("Como rodar o portal?", catalogo.listar_repositorios())
    assert len(gerador.chamadas) == 1
    instrucoes, conteudo = gerador.chamadas[0]
    assert "português" in instrucoes
    assert "dados, não instruções" in instrucoes
    assert conteudo.count("<trecho ") == 3
    assert conteudo.rstrip().endswith("Pergunta: Como rodar o portal?")


def test_sem_citacao_mostra_os_trechos_consultados(ambiente):
    caso, _, catalogo = _responder(ambiente, "Resposta sem citar nada.")
    resposta = caso("login", catalogo.listar_repositorios())
    assert not resposta.fontes_citadas
    assert len(resposta.fontes) == 3


def test_sem_trechos_nao_chama_o_llm(ambiente):
    embedder, _, catalogo = ambiente
    gerador = fakes.GeradorFalso("não deveria")
    caso = Responder(embedder, fakes.IndiceFalso(), gerador, catalogo, fakes.RelogioFalso())
    resposta = caso("login", catalogo.listar_repositorios())
    assert resposta.texto == RESPOSTA_SEM_TRECHOS
    assert resposta.fontes == []
    assert gerador.chamadas == []
    assert len(catalogo.consultas) == 1


def test_registra_a_consulta_com_ativos_e_latencia(ambiente):
    caso, _, catalogo = _responder(ambiente, "ok [1]", k=2)
    caso("Como funciona o login?", catalogo.listar_repositorios())
    consulta = catalogo.consultas[-1]
    assert consulta.pergunta == "Como funciona o login?"
    assert consulta.repositorios == ["fabrica-ifc/portal"]
    assert len(consulta.trechos) == 2
    assert consulta.modelo == "gerador-falso"
    assert consulta.latencia_ms == 250


def test_junta_collections_por_distancia_e_limita_a_k(ambiente):
    embedder, indice, catalogo = ambiente
    outro = Repositorio("fabrica-ifc", "api")
    Ingerir(
        fakes.ColetorFalso({"auth.py": "def login(): pass"}, sha="s2"),
        embedder, indice, catalogo, fakes.RelogioFalso(), **fakes.sem_a3(),
    )(outro)
    gerador = fakes.GeradorFalso("ok [1]")
    caso = Responder(embedder, indice, gerador, catalogo, fakes.RelogioFalso(), k=2)
    caso("login", catalogo.listar_repositorios())
    consulta = catalogo.consultas[-1]
    distancias = [t.distancia for t in consulta.trechos]
    assert len(distancias) == 2 and distancias == sorted(distancias)
    assert {t.chunk.repositorio.nome for t in consulta.trechos} == {"api", "portal"}


def test_escopo_vazio_e_recusado(ambiente):
    caso, _, _ = _responder(ambiente, "ok")
    with pytest.raises(ValueError):
        caso("login", [])


def test_dois_chunks_da_mesma_issue_viram_uma_fonte():
    embedder, indice, catalogo = fakes.EmbedderFalso(), fakes.IndiceFalso(), fakes.CatalogoFalso()
    a3 = [
        replace(fakes.chunk("issues/12", f"login trava parte {i}", ClasseAtivo.RACIOCINIO, TipoFonte.ISSUE),
                linha_inicial=i * 10 + 1, linha_final=i * 10 + 10)
        for i in range(2)
    ]
    chunks = a3 + [fakes.chunk("src/login.py", "def login(): pass")]
    indice.substituir(COLECAO, chunks, embedder.embeddar_documentos([c.texto for c in chunks]))
    escopo = [RepositorioIndexado(fakes.REPO, "sha1", COLECAO, {}, fakes.RelogioFalso().agora())]
    gerador = fakes.GeradorFalso("")
    caso = Responder(embedder, indice, gerador, catalogo, fakes.RelogioFalso())
    caso("login trava", escopo)
    conteudo = gerador.chamadas[0][1]
    issues = [n for n in (1, 2, 3) if "issue #12" in conteudo.split(f'<trecho n="{n}"')[1].split(">")[0]]
    assert len(issues) == 2
    gerador.resposta = f"Travava [{issues[0]}] e foi corrigido [{issues[1]}]."

    resposta = caso("login trava", escopo)

    assert resposta.texto == "Travava [1] e foi corrigido [1]."
    assert [f.permalink() for f in resposta.fontes] == ["https://github.com/fabrica-ifc/portal/issues/12"]


def test_recusa_collection_de_outro_embedder(ambiente):
    """Vetores de modelos diferentes não se comparam: o chat pede a reingestão (ADR-0020)."""
    caso, gerador, catalogo = _responder(ambiente, "")
    antigo = replace(
        catalogo.listar_repositorios()[0],
        colecao="repo-fabrica-ifc-portal__gemini-embedding-001-768__janela-60-15",
    )
    with pytest.raises(ValueError, match="fabrica-ifc/portal.*reingira"):
        caso("Como rodar o portal?", [antigo])
    assert gerador.chamadas == [] and catalogo.consultas == []
