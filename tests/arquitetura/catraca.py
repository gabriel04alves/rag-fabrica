"""Exceções temporárias do retrato inicial, com motivo e teto que não cresce."""

EXCECOES = {
    "modulos": {
        "adaptadores/sqlite/__init__.py": (1211, "Dividir por agregado na tarefa 6."),
        "composicao.py": (655, "Dividir configuração e montagens na tarefa 16."),
        "portas/__init__.py": (608, "Separar portas por área na tarefa 5."),
        "dominio/modelos.py": (439, "Separar entidades por contexto na tarefa 3."),
        "aplicacao/ativos.py": (412, "Separar a camada prata na tarefa 14."),
        "app/tabelas.py": (401, "Separar formatters na tarefa 17."),
    },
    "classes": {
        "adaptadores/sqlite/__init__.py:CatalogoSqlite": (373, "Compor agregados na tarefa 6."),
        "aplicacao/responder.py:Responder": (256, "Extrair passos e registro na tarefa 12."),
    },
    "funcoes": {
        "adaptadores/sqlite/__init__.py:CatalogoSqlite.registrar_consulta": (95, "Extrair passos na tarefa 6."),
        "composicao.py:montar_app": (91, "Montagens por área na tarefa 16."),
        "aplicacao/ingerir.py:Ingerir.__call__": (66, "Extrair passos na tarefa 14."),
        "aplicacao/responder.py:Responder.__call__": (105, "Extrair passos na tarefa 12."),
        "aplicacao/multiagente/fluxo.py:EstrategiaMultiagente.__call__": (131, "Extrair passos na tarefa 13."),
        "app/app_pages/repositorios.py:painel_ingestao": (72, "Extrair funções na tarefa 17."),
    },
    "pastas": {
        "dominio": (18, "Organizar contextos na tarefa 3; sem contar __init__."),
        "aplicacao": (29, "Mover para contextos na tarefa 9; sem contar __init__."),
    },
    "init": {
        "portas/__init__.py": "Definições serão extraídas na tarefa 5.",
        "adaptadores/sqlite/__init__.py": "Implementações serão extraídas na tarefa 6.",
    },
    "all": {
        "dominio/__init__.py": "JobEmExecucao e SituacaoDaIngestao duplicados no __all__; tarefa 3.",
        "portas/__init__.py": "Mistura definições e imports; tarefa 5.",
        "adaptadores/sqlite/__init__.py": "Ainda contém implementações; tarefa 6.",
    },
    "privados": {
        "aplicacao/feedback.py -> rag_fabrica.aplicacao.conversas._da_pessoa": "Mover para acesso na tarefa 10.",
    },
    "type_checking": {
        "dominio/modelos.py": "Remover ciclos de tipos na tarefa 3.",
    },
    "nomes": {
        "dominio/modelos.py": "Entidades misturadas; tarefa 3.",
        "adaptadores/modelos.py": "Renomear para provedores na tarefa 8.",
    },
}


def conferir(regra: str, encontrados: set[str]) -> None:
    """Recusa violações novas e exceções que já podem sair da catraca."""
    esperados = set(EXCECOES.get(regra, {}))
    assert encontrados == esperados, (
        f"{regra}: novas violações={sorted(encontrados - esperados)}; "
        f"remova exceções resolvidas={sorted(esperados - encontrados)}"
    )
    assert all(EXCECOES[regra].values()), f"{regra}: exceção sem motivo"
