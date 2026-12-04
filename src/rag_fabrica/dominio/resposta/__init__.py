"""API pública do contexto resposta."""

from rag_fabrica.dominio.resposta.agentes import (
    PapelAgente,
    ESPECIALISTAS,
    ESPECIALIDADES,
    Esforco,
    ESFORCO_POR_PAPEL,
    ModoResposta,
    Estilo,
    Risco,
    MARCA_GERAL,
    contar_marcas_gerais,
    PlanoInvalido,
    VereditoInvalido,
    TarefaAgente,
    Plano,
    SituacaoVeredito,
    Veredito,
    SituacaoEtapa,
    Etapa,
)
from rag_fabrica.dominio.resposta.consulta import (
    Consulta,
    OrigemConsulta,
)
from rag_fabrica.dominio.resposta.depuracao import (
    TipoEvento,
    EventoDepuracao,
)
from rag_fabrica.dominio.resposta.diagramas import (
    LINHAS_MAXIMAS,
    Segmento,
    separar_diagramas,
    diagrama_valido,
)
from rag_fabrica.dominio.resposta.ramos import (
    NOMES_DE_INTEGRACAO,
    SituacaoRamo,
    RamoReconhecido,
    normalizar_ramo,
    reconhecer_ramo,
    sem_ramo_no_texto,
)
from rag_fabrica.dominio.resposta.resposta import (
    OrigemAbstencao,
    Resposta,
    Geracao,
)
from rag_fabrica.dominio.resposta.trecho import (
    Trecho,
)

__all__ = [
    "PapelAgente",
    "ESPECIALISTAS",
    "ESPECIALIDADES",
    "Esforco",
    "ESFORCO_POR_PAPEL",
    "ModoResposta",
    "Estilo",
    "Risco",
    "MARCA_GERAL",
    "contar_marcas_gerais",
    "PlanoInvalido",
    "VereditoInvalido",
    "TarefaAgente",
    "Plano",
    "SituacaoVeredito",
    "Veredito",
    "SituacaoEtapa",
    "Etapa",
    "Consulta",
    "OrigemConsulta",
    "TipoEvento",
    "EventoDepuracao",
    "LINHAS_MAXIMAS",
    "Segmento",
    "separar_diagramas",
    "diagrama_valido",
    "NOMES_DE_INTEGRACAO",
    "SituacaoRamo",
    "RamoReconhecido",
    "normalizar_ramo",
    "reconhecer_ramo",
    "sem_ramo_no_texto",
    "OrigemAbstencao",
    "Resposta",
    "Geracao",
    "Trecho",
]
