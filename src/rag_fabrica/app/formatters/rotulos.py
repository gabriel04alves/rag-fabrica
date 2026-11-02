"""Rótulos da tela, com acento (RNF06): papel, visibilidade, classe, etapa da resposta e status do job (SPEC-026, SPEC-030)."""

from rag_fabrica.dominio import ClasseAtivo, Papel, StatusJob, TipoJob, Visibilidade
from rag_fabrica.dominio.resposta.agentes import PapelAgente


ROTULO_PAPEL = {Papel.ADMIN: "Admin", Papel.USUARIO: "Usuário"}


# As etapas da resposta na tela, na ordem do fluxo (SPEC-026).
NOME_PAPEL_AGENTE = {
    PapelAgente.REESCRITA: "Reescrita da pergunta",
    PapelAgente.RESPOSTA: "Resposta do modo simples",
    PapelAgente.ORQUESTRADOR: "Orquestrador",
    PapelAgente.CODIGO: "Especialista em código",
    PapelAgente.DOCUMENTACAO: "Especialista em documentação",
    PapelAgente.PORQUE: "Especialista no porquê",
    PapelAgente.AUTORIA: "Especialista em autoria",
    PapelAgente.COMPOSITOR: "Compositor",
    PapelAgente.VERIFICADOR: "Verificador",
    PapelAgente.REVALIDACAO: "Revalidação",
}


ROTULO_VISIBILIDADE = {Visibilidade.ABERTO: "Aberto a todos", Visibilidade.RESTRITO: "Restrito aos membros"}


# O nome de cada classe na tela, com acento (RNF06); o código da tese vem à parte.
NOME_CLASSE = {
    ClasseAtivo.CODIGO: "Código",
    ClasseAtivo.DOCUMENTACAO: "Documentação",
    ClasseAtivo.RACIOCINIO: "Raciocínio",
    ClasseAtivo.REUNIOES: "Atas e planos",
    ClasseAtivo.AUTORIA: "Autoria",
}


TIPO_JOB = {
    TipoJob.INVENTARIO: "inventário",
    TipoJob.INGESTAO: "ingestão",
    TipoJob.REMOCAO: "remoção",
    TipoJob.DOCUMENTO: "documento",
    TipoJob.REMOCAO_DOCUMENTO: "remoção de documento",
}


STATUS_JOB = {
    StatusJob.PENDENTE: "na fila",
    StatusJob.EXECUTANDO: "executando",
    StatusJob.CONCLUIDO: "concluído",
    StatusJob.ERRO: "erro",
}


def rotulo_classe(classe: ClasseAtivo) -> str:
    """O nome da classe e o código da tese (A1 a A5, na ordem do `Enum`; ADR-0015)."""
    return f"{NOME_CLASSE[classe]} (A{list(ClasseAtivo).index(classe) + 1})"
