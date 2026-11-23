"""API pública do domínio dos agentes (ADR-0025, ADR-0026)."""

from rag_fabrica.dominio.resposta.agentes.papeis import (
    PapelAgente,
    ESPECIALISTAS,
    ESPECIALIDADES,
    Esforco,
    ESFORCO_POR_PAPEL,
    ModoResposta,
    Estilo,
    Risco,
)
from rag_fabrica.dominio.resposta.agentes.plano import (
    PlanoInvalido,
    TarefaAgente,
    Plano,
)
from rag_fabrica.dominio.resposta.agentes.veredito import (
    VereditoInvalido,
    SituacaoVeredito,
    Veredito,
)
from rag_fabrica.dominio.resposta.agentes.etapa import (
    SituacaoEtapa,
    Etapa,
)
from rag_fabrica.dominio.resposta.agentes.variante import (
    Variante,
)
from rag_fabrica.dominio.resposta.agentes.marcas import (
    MARCA_GERAL,
    contar_marcas_gerais,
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
    "PlanoInvalido",
    "TarefaAgente",
    "Plano",
    "VereditoInvalido",
    "SituacaoVeredito",
    "Veredito",
    "SituacaoEtapa",
    "Etapa",
    "MARCA_GERAL",
    "contar_marcas_gerais",
    "Variante",
]
