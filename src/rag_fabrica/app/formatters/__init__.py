"""Entidades em linhas e rótulos de exibição, sem Streamlit (RNF06, SPEC-030)."""

from rag_fabrica.app.formatters.rotulos import (
    NOME_CLASSE,
    NOME_PAPEL_AGENTE,
    ROTULO_PAPEL,
    ROTULO_VISIBILIDADE,
    STATUS_JOB,
    TIPO_JOB,
    rotulo_classe,
)
from rag_fabrica.app.formatters.jobs import (
    TAMANHO_DO_ERRO,
    acao_do_job,
    ajuda_da_cpu,
    cpu_do_worker,
    dica_de_threads,
    duracao,
    resumo_do_erro,
    tabela_jobs,
    tabela_sincronizacoes,
)
from rag_fabrica.app.formatters.repositorios import (
    DISPONIVEL,
    FORA_DO_INDICE,
    tabela_da_organizacao,
    tabela_ramos,
    tabela_repositorios,
    titulo_dos_ramos,
)
from rag_fabrica.app.formatters.documentos import (
    ROTULO_CLASSE_DOCUMENTO,
    situacao_documento,
    tabela_documentos,
)
from rag_fabrica.app.formatters.projetos import (
    tabela_projetos,
)
from rag_fabrica.app.formatters.painel import (
    series_do_painel,
    tabela_sem_resposta,
)
from rag_fabrica.app.formatters.usuarios import (
    consentimento_em_texto,
    tabela_usuarios,
)
from rag_fabrica.app.formatters.provedores import (
    tabela_provedores,
)
from rag_fabrica.app.formatters.conversas import (
    ROTA_COMPARTILHADA,
    conversa_em_json,
    faixa_de_data,
    filtrar_conversas,
    link_da_conversa,
    nome_do_arquivo,
)

__all__ = [
    "ROTA_COMPARTILHADA",
    "conversa_em_json",
    "nome_do_arquivo",
    "ajuda_da_cpu",
    "cpu_do_worker",
    "dica_de_threads",
    "DISPONIVEL",
    "FORA_DO_INDICE",
    "NOME_CLASSE",
    "NOME_PAPEL_AGENTE",
    "ROTULO_CLASSE_DOCUMENTO",
    "ROTULO_PAPEL",
    "ROTULO_VISIBILIDADE",
    "STATUS_JOB",
    "TAMANHO_DO_ERRO",
    "TIPO_JOB",
    "acao_do_job",
    "consentimento_em_texto",
    "duracao",
    "faixa_de_data",
    "filtrar_conversas",
    "link_da_conversa",
    "resumo_do_erro",
    "rotulo_classe",
    "series_do_painel",
    "situacao_documento",
    "tabela_da_organizacao",
    "tabela_documentos",
    "tabela_jobs",
    "tabela_projetos",
    "tabela_provedores",
    "tabela_ramos",
    "tabela_repositorios",
    "tabela_sem_resposta",
    "tabela_sincronizacoes",
    "tabela_usuarios",
    "titulo_dos_ramos",
]
