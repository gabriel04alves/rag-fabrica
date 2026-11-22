"""Os fakes de teste cumprem as portas, o que garante que os testes do núcleo
exercitam os mesmos contratos dos adaptadores reais."""

import pytest

from rag_fabrica import portas
from rag_fabrica.adaptadores.chroma import IndiceChroma
from rag_fabrica.adaptadores.git import ColetorGit
from rag_fabrica.adaptadores.github import OrganizacaoGitHub, RastreadorGitHub
from rag_fabrica.adaptadores.sqlite import CatalogoSqlite, FilaSqlite
from tests import fakes


@pytest.mark.parametrize(
    ("fake", "porta"),
    [
        (fakes.ColetorFalso({}), portas.Coletor),
        (fakes.EmbedderFalso(), portas.Embedder),
        (fakes.IndiceFalso(), portas.IndiceVetorial),
        (fakes.GeradorFalso("ok"), portas.Gerador),
        (fakes.CatalogoFalso(), portas.Catalogo),
        (fakes.RelogioFalso(), portas.Relogio),
        (fakes.OrganizacaoFalsa([]), portas.Organizacao),
        (fakes.HistoricoFalso({}), portas.Historico),
        (fakes.FilaFalsa(), portas.Fila),
        (fakes.RastreadorFalso(), portas.Rastreador),
        (fakes.PerfisFalso(), portas.Perfis),
        (fakes.PseudonimizadorFalso(), portas.Pseudonimizador),
        (fakes.UsuariosFalsos(), portas.Usuarios),
        (fakes.DocumentosFalsos(), portas.Documentos),
        (fakes.ArmazemFalso(), portas.ArmazemDocumentos),
        (fakes.ExtratorFalso(), portas.Extrator),
        (fakes.FeedbacksFalsos(fakes.CatalogoFalso()), portas.Feedbacks),
        (fakes.ConversasFalsas(), portas.Conversas),
        (fakes.CompartilhamentosFalsos(), portas.Compartilhamentos),
        (fakes.ProvedoresFalsos(), portas.ProvedoresGeracao),
        (fakes.ObservadorFalso(), portas.Observador),
    ],
)
def test_fake_cumpre_a_porta(fake, porta):
    assert isinstance(fake, porta)


def test_embedder_gemini_cumpre_a_porta():
    from rag_fabrica.adaptadores.gemini import EmbedderGemini

    assert isinstance(EmbedderGemini(object()), portas.Embedder)


def test_porta_embedder_exige_revisao_e_dimensao():
    class SoNome:
        nome = "x"

        def embeddar_documentos(self, textos): ...

        def embeddar_consulta(self, texto): ...

    assert not isinstance(SoNome(), portas.Embedder)


def test_adaptadores_sqlite_cumprem_as_portas(tmp_path):
    assert isinstance(CatalogoSqlite(tmp_path / "c.db"), portas.Catalogo)
    assert isinstance(FilaSqlite(tmp_path / "c.db"), portas.Fila)


def test_indice_chroma_cumpre_a_porta(tmp_path):
    assert isinstance(IndiceChroma(tmp_path / "chroma"), portas.IndiceVetorial)


def test_indice_falso_ordena_por_distancia():
    embedder = fakes.EmbedderFalso()
    indice = fakes.IndiceFalso()
    chunks = [fakes.chunk("a.py", "banco de dados"), fakes.chunk("b.py", "tela de login")]
    indice.substituir("c", chunks, embedder.embeddar_documentos([c.texto for c in chunks]))
    trechos = indice.buscar("c", embedder.embeddar_consulta("login"), k=2)
    assert [t.chunk.caminho for t in trechos] == ["b.py", "a.py"]
    assert trechos[0].distancia < trechos[1].distancia


def test_adaptadores_do_inventario_cumprem_as_portas(tmp_path):
    assert isinstance(OrganizacaoGitHub("t"), portas.Organizacao)
    coletor = ColetorGit(tmp_path, token=None)
    assert isinstance(coletor, portas.Historico) and isinstance(coletor, portas.Coletor)
    assert isinstance(RastreadorGitHub("t", tmp_path), portas.Rastreador)


def test_catalogo_falso_lista_consultas_desde_uma_data():
    from datetime import UTC, datetime

    from rag_fabrica.dominio import ClasseAtivo, Consulta, OrigemAbstencao, Resposta, Trecho

    catalogo = fakes.CatalogoFalso()
    antiga = datetime(2026, 9, 1, tzinfo=UTC)
    nova = datetime(2026, 10, 18, tzinfo=UTC)
    catalogo.registrar_consulta(Consulta("antiga", ["fabrica-ifc/portal"], [], "m", 10, antiga))
    catalogo.registrar_consulta(
        Consulta(
            "nova",
            ["fabrica-ifc/portal"],
            [Trecho(fakes.chunk("README.md", "texto", ClasseAtivo.DOCUMENTACAO), 0.1)],
            "m",
            20,
            nova,
            resposta=Resposta("Não sei", [], abstencao=True, origem_abstencao=OrigemAbstencao.LIMIAR),
            projeto_id=1,
            projeto="Portal",
        )
    )

    assert [c.latencia_ms for c in catalogo.listar_consultas(None)] == [10, 20]
    [registrada] = catalogo.listar_consultas(datetime(2026, 10, 1, tzinfo=UTC))
    assert registrada.classes == frozenset({ClasseAtivo.DOCUMENTACAO})
    assert registrada.abstencao is True
    assert registrada.origem_abstencao is OrigemAbstencao.LIMIAR
    assert (registrada.projeto_id, registrada.projeto) == (1, "Portal")


def test_gerador_falso_registra_o_pedido_de_json():
    gerador = fakes.GeradorFalso("{}")

    gerador.gerar("i", "c", "m", 0.0)
    gerador.gerar("i", "c", "m", 0.0, formato_json=True)

    assert gerador.formatos_json == [False, True]


def test_indice_falso_filtra_por_tipo_de_fonte():
    indice = fakes.IndiceFalso()
    codigo = fakes.chunk("a.py", "login")
    issue = fakes.chunk("issues/1", "login", fakes.ClasseAtivo.RACIOCINIO, fakes.TipoFonte.ISSUE)
    indice.substituir("c", [codigo, issue], [[1.0], [1.0]])

    assert [t.chunk for t in indice.buscar("c", [1.0], 5, tipos=[fakes.TipoFonte.ISSUE])] == [issue]
    assert indice.por_tipo("c", fakes.TipoFonte.CODIGO) == [codigo]
