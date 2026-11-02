"""RF18 de ponta a ponta: um token plantado no repositório não chega ao índice
nem ao SQLite, com Chroma e SQLite reais e a coleta falsa."""

from datetime import UTC, datetime

import chromadb

from rag_fabrica.adaptadores.chroma import IndiceChroma
from rag_fabrica.adaptadores.sqlite import CatalogoSqlite, FilaSqlite, PerfisSqlite
from rag_fabrica.aplicacao.ingestao.execucao import ExecutarProximoJob
from rag_fabrica.aplicacao.ingestao.remocao import RemoverRepositorio
from rag_fabrica.aplicacao.ingestao.ingerir import Ingerir
from rag_fabrica.aplicacao.resposta.responder import Responder
from rag_fabrica.dominio import Discussao, MensagemCommit, Papel, StatusJob, TipoFonte, TipoJob, Usuario
from tests import fakes

# Token falso no formato do GitHub, montado em partes.
TOKEN = "ghp_" + "PlAnTaDo00" * 3 + "Teste1"
DATA = datetime(2026, 3, 1, tzinfo=UTC)


def test_token_plantado_nao_chega_ao_indice_nem_ao_sqlite(tmp_path):
    banco = tmp_path / "catalogo.db"
    catalogo, fila = CatalogoSqlite(banco), FilaSqlite(banco)
    indice = IndiceChroma(tmp_path / "chroma")
    embedder = fakes.EmbedderFalso()
    ingerir = Ingerir(
        fakes.ColetorFalso(por_ramo={
            "main": {
                "README.md": "# Portal\nComo configurar o login.",
                "src/config.py": f"GITHUB_TOKEN = '{TOKEN}'\n",
            },
            # o segredo só no dev também é mascarado (SPEC-024)
            "dev": {
                "README.md": "# Portal\nComo configurar o login.",
                "src/deploy.py": f"TOKEN_DEPLOY = '{TOKEN}'\n",
            },
        }),
        embedder, indice, catalogo, fakes.RelogioFalso(),
        historico=fakes.HistoricoFalso({}, mensagens={fakes.REPO.nome_completo: [
            MensagemCommit("c0ffee1234", DATA, f"Remove o token {TOKEN} do login", ["src/config.py"]),
        ]}),
        rastreador=fakes.RastreadorFalso([
            Discussao(TipoFonte.ISSUE, 3, "Login quebrou", f"Testei com {TOKEN} e o login falhou.",
                      "closed", DATA, []),
        ]),
    )
    executar = ExecutarProximoJob(
        fila, fakes.RelogioFalso(), lambda org: {}, ingerir, catalogo, RemoverRepositorio(indice, catalogo)
    )
    job = fila.enfileirar(TipoJob.INGESTAO, {"repositorio": fakes.REPO.nome_completo}, "admin-local", DATA)
    concluido = executar()
    assert concluido.status is StatusJob.CONCLUIDO
    # dois arquivos, issue e commit: a contagem entra no diagnóstico (Cap. 5)
    assert concluido.resultado["segredos_mascarados"] == 4

    # uma consulta também passa pelo SQLite
    perfis = PerfisSqlite(banco)
    perfis.criar_versao(fakes.PARAMETROS, DATA)
    Responder(
        embedder, indice, fakes.GeradorFalso("Veja [1]."), catalogo, fakes.RelogioFalso(),
        perfis, fakes.PseudonimizadorFalso(),
    )(Usuario("admin-local", Papel.ADMIN), "Por que o login quebrou?", catalogo.listar_repositorios())

    [indexado] = catalogo.listar_repositorios()
    colecao = chromadb.PersistentClient(path=str(tmp_path / "chroma")).get_collection(
        indexado.colecao, embedding_function=None
    )
    tudo = colecao.get(include=["documents", "metadatas"])
    assert {m["tipo_fonte"] for m in tudo["metadatas"]} == {"doc", "codigo", "issue", "commit", "linha-do-tempo"}
    assert all(TOKEN not in d for d in tudo["documents"])
    assert all(TOKEN not in str(m) for m in tudo["metadatas"])
    deploy = [m for m in tudo["metadatas"] if m["caminho"] == "src/deploy.py"]
    assert deploy and all(m["classe"] == "codigo" and m["sha"] == "ponta-dev" for m in deploy)

    for arquivo in tmp_path.glob("catalogo.db*"):  # inclui o -wal
        assert TOKEN.encode() not in arquivo.read_bytes(), arquivo.name
    assert TOKEN not in str(fila.obter(job.id))
