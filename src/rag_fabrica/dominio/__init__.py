"""Domínio: entidades e taxonomia, sem dependência de tecnologia."""

from rag_fabrica.dominio.contas.acesso import (
    AcessoNegado,
    CadastroInvalido,
    Consentimento,
    ConsentimentoPendente,
    EmailNaoVerificado,
    NaoCadastrado,
    Papel,
    ProjetoNaoPermitido,
    Usuario,
    UsuarioCadastrado,
    UsuarioInativo,
    email_valido,
    normalizar_email,
)
from rag_fabrica.dominio.chat.compartilhamento import (
    Compartilhamento,
    CompartilhamentoInvalido,
    CompartilhamentoRevogado,
    ConversaCompartilhada,
    hash_do_token,
    sem_consulta,
)
from rag_fabrica.dominio.chat.conversa import (
    Conversa,
    Mensagem,
    PapelMensagem,
)
from rag_fabrica.dominio.resposta.diagramas import (
    Segmento,
    diagrama_valido,
    separar_diagramas,
)
from rag_fabrica.dominio.ingestao.diferenca import (
    DiferencaIndice,
    diferenca_do_indice,
)
from rag_fabrica.dominio.ingestao.documentos import (
    CLASSES_DE_DOCUMENTO,
    DESCRICAO_MAXIMA,
    ORIGEM_DOCUMENTOS,
    ROTA_DOCUMENTO,
    Documento,
    DocumentoSemTexto,
    FormatoDocumento,
    FormatoRecusado,
    Parte,
    VersaoDocumento,
)
from rag_fabrica.dominio.chat.feedback import (
    TAMANHO_COMENTARIO,
    Feedback,
    Voto,
)
from rag_fabrica.dominio.ingestao.inventario import (
    LIMITE_EM_ANDAMENTO,
    Atividade,
    ClasseRamo,
    Commit,
    Discussoes,
    LinhaInventario,
    MetadadosRepositorio,
    Ramo,
    ano,
    atividade_por_periodo,
    classificar_ramos,
    ramo_citavel,
    semestre,
)
from rag_fabrica.dominio.gestao.jobs import SEM_SINAL, Job, FilaCheia, MemoriaExcedida, RepositorioOcupado, RepositorioPausado, StatusJob, TipoJob
from rag_fabrica.dominio.gestao.estado import EstadoRepositorio
from rag_fabrica.dominio.gestao.progresso import EtapaIngestao, ProgressoIngestao
from rag_fabrica.dominio.gestao.situacao import JobEmExecucao, SituacaoDaIngestao
from rag_fabrica.dominio.gestao.projetos import Projeto, Visibilidade, expostos
from rag_fabrica.dominio.ingestao.captura import Arquivo, Captura, Comentario, Discussao, MensagemCommit
from rag_fabrica.dominio.ingestao.ativo import Ativo
from rag_fabrica.dominio.ingestao.chunk import Chunk, Estimativa, RepositorioIndexado, ResultadoIngestao
from rag_fabrica.dominio.resposta.consulta import Consulta, OrigemConsulta
from rag_fabrica.dominio.ingestao.fontes import Fonte, TipoFonte
from rag_fabrica.dominio.resposta.resposta import Geracao, OrigemAbstencao, Resposta
from rag_fabrica.dominio.ingestao.repositorio import Repositorio
from rag_fabrica.dominio.resposta.trecho import Trecho
from rag_fabrica.dominio.gestao.painel import (
    ConsultaRegistrada,
    Painel,
)
from rag_fabrica.dominio.perfil.parametros import DISTANCIA_MAXIMA, ParametrosPerfil, Perfil
from rag_fabrica.dominio.perfil.modelos import MapaModelos, ProvedorGeracao
from rag_fabrica.dominio.gestao.sincronizacao import (
    INTERVALO_PADRAO_HORAS,
    INTERVALOS_HORAS,
    SOLICITANTE_AGENDA,
    AgendaSincronizacao,
)
from rag_fabrica.dominio.taxonomia import (
    ClasseAtivo,
)

__all__ = [
    "Compartilhamento",
    "CompartilhamentoInvalido",
    "CompartilhamentoRevogado",
    "ConversaCompartilhada",
    "hash_do_token",
    "sem_consulta",
    "AcessoNegado",
    "CadastroInvalido",
    "Consentimento",
    "ConsentimentoPendente",
    "EmailNaoVerificado",
    "NaoCadastrado",
    "Papel",
    "ProjetoNaoPermitido",
    "Usuario",
    "UsuarioCadastrado",
    "UsuarioInativo",
    "email_valido",
    "normalizar_email",
    "Conversa",
    "Mensagem",
    "PapelMensagem",
    "Segmento",
    "diagrama_valido",
    "separar_diagramas",
    "DiferencaIndice",
    "diferenca_do_indice",
    "CLASSES_DE_DOCUMENTO",
    "DESCRICAO_MAXIMA",
    "ORIGEM_DOCUMENTOS",
    "ROTA_DOCUMENTO",
    "Documento",
    "DocumentoSemTexto",
    "FormatoDocumento",
    "FormatoRecusado",
    "Parte",
    "VersaoDocumento",
    "TAMANHO_COMENTARIO",
    "Feedback",
    "Voto",
    "LIMITE_EM_ANDAMENTO",
    "Atividade",
    "ClasseRamo",
    "Commit",
    "Discussoes",
    "LinhaInventario",
    "MetadadosRepositorio",
    "Ramo",
    "ano",
    "atividade_por_periodo",
    "classificar_ramos",
    "ramo_citavel",
    "semestre",
    "SEM_SINAL",
    "EstadoRepositorio",
    "EtapaIngestao",
    "Job",
    "JobEmExecucao",
    "SituacaoDaIngestao",
    "ProgressoIngestao",
    "Projeto",
    "FilaCheia",
    "MemoriaExcedida",
    "RepositorioOcupado",
    "RepositorioPausado",
    "StatusJob",
    "TipoJob",
    "Visibilidade",
    "expostos",
    "Arquivo",
    "Ativo",
    "Captura",
    "Chunk",
    "Comentario",
    "Consulta",
    "OrigemConsulta",
    "Discussao",
    "Estimativa",
    "Fonte",
    "Geracao",
    "MensagemCommit",
    "OrigemAbstencao",
    "Repositorio",
    "RepositorioIndexado",
    "Resposta",
    "ResultadoIngestao",
    "TipoFonte",
    "Trecho",
    "ConsultaRegistrada",
    "Painel",
    "DISTANCIA_MAXIMA",
    "MapaModelos",
    "ParametrosPerfil",
    "Perfil",
    "ProvedorGeracao",
    "INTERVALO_PADRAO_HORAS",
    "INTERVALOS_HORAS",
    "SOLICITANTE_AGENDA",
    "AgendaSincronizacao",
    "ClasseAtivo",
]
