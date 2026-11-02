"""Converte entidades em linhas de tabela para `st.dataframe`, sem Streamlit.

Os valores crus do domínio (`codigo`, `concluido`, `publico`) ganham aqui o
rótulo da tela, com acento (RNF06, SPEC-030).
"""

import unicodedata
from collections.abc import Sequence
from datetime import datetime, timedelta

from rag_fabrica.aplicacao.gestao.documentos import EstadoDocumento

from rag_fabrica.dominio import (
    ClasseAtivo,
    ClasseRamo,
    ConsultaRegistrada,
    Conversa,
    Documento,
    EstadoRepositorio,
    Job,
    LinhaInventario,
    Painel,
    Papel,
    Projeto,
    ProvedorGeracao,
    SOLICITANTE_AGENDA,
    StatusJob,
    Ramo,
    TipoJob,
    UsuarioCadastrado,
    Visibilidade,
)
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

_TIPO_JOB = {
    TipoJob.INVENTARIO: "inventário",
    TipoJob.INGESTAO: "ingestão",
    TipoJob.REMOCAO: "remoção",
    TipoJob.DOCUMENTO: "documento",
    TipoJob.REMOCAO_DOCUMENTO: "remoção de documento",
}
_STATUS_JOB = {
    StatusJob.PENDENTE: "na fila",
    StatusJob.EXECUTANDO: "executando",
    StatusJob.CONCLUIDO: "concluído",
    StatusJob.ERRO: "erro",
}
TAMANHO_DO_ERRO = 160


def rotulo_classe(classe: ClasseAtivo) -> str:
    """O nome da classe e o código da tese (A1 a A5, na ordem do `Enum`; ADR-0015)."""
    return f"{NOME_CLASSE[classe]} (A{list(ClasseAtivo).index(classe) + 1})"


def duracao(valor: timedelta) -> str:
    """Uma duração curta para o painel de ingestão: segundos, minutos ou horas."""
    segundos = max(int(valor.total_seconds()), 0)
    horas, resto = divmod(segundos, 3600)
    minutos, segundos = divmod(resto, 60)
    if horas:
        return f"{horas} h {minutos} min"
    if minutos:
        return f"{minutos} min {segundos} s"
    return f"{segundos} s"


def resumo_do_erro(erro: str | None) -> str:
    """O erro do worker em uma linha; a cota esgotada da API ganha uma frase em português."""
    if not erro:
        return ""
    if "RESOURCE_EXHAUSTED" in erro or erro.startswith("429"):
        return "Cota da API esgotada (429): o pedido volta a funcionar quando a cota renovar."
    linha = erro.strip().splitlines()[0]
    return linha if len(linha) <= TAMANHO_DO_ERRO else linha[: TAMANHO_DO_ERRO - 1] + "…"


def tabela_jobs(jobs: list[Job]) -> list[dict]:
    return [
        {
            "Job": j.id,
            "Tipo": acao_do_job(j),
            "Pedido": ", ".join(str(v) for v in j.parametros.values()),
            "Status": _STATUS_JOB[j.status],
            "Criado em": j.criado_em,
            "Concluído em": j.concluido_em,
            "Resultado ou erro": resumo_do_erro(j.erro) or _resumo(j.resultado),
        }
        for j in jobs
    ]


def tabela_sincronizacoes(jobs: list[Job]) -> list[dict]:
    """Os jobs de sincronização, com o que a diferença fez no índice (SPEC-015)."""
    linhas = []
    for j in jobs:
        r = j.resultado or {}
        if j.erro:
            resumo = resumo_do_erro(j.erro)
        elif r.get("sem_mudancas"):
            resumo = "sem mudanças"
        else:
            resumo = "indexação completa" if r and not r.get("incremental") else ""
        linhas.append(
            {
                "Job": j.id,
                "Repositório": j.parametros.get("repositorio", ""),
                "Pedido por": "agenda" if j.solicitado_por == SOLICITANTE_AGENDA else "manual",
                "Criado em": j.criado_em,
                "Status": _STATUS_JOB[j.status],
                "Novos": r.get("chunks_novos"),
                "Atualizados": r.get("chunks_atualizados"),
                "Removidos": r.get("chunks_removidos"),
                "Resultado ou erro": resumo,
            }
        )
    return linhas


def _resumo(resultado: dict | None) -> str:
    if not resultado:
        return ""
    return ", ".join(f"{k}: {v}" for k, v in resultado.items() if k != "erros")


def acao_do_job(job: Job) -> str:
    """O nome da ação na página, a partir do tipo e dos parâmetros do job."""
    if job.tipo is TipoJob.REMOCAO:
        return "remover"
    if job.tipo is TipoJob.INGESTAO and "reprocessar" in job.parametros:
        return "reindexar" if job.parametros["reprocessar"] else "sincronizar"
    return "ingerir" if job.tipo is TipoJob.INGESTAO else _TIPO_JOB[job.tipo]


def _situacao(estado: EstadoRepositorio) -> str:
    partes = []
    if estado.pausado:
        partes.append("pausado")
    if estado.ocupado:
        partes.append(_STATUS_JOB[estado.ultimo_job.status])
    if not partes:
        partes.append("ativo" if estado.indexado else "fora do índice")
    return ", ".join(partes)


def tabela_repositorios(estados: list[EstadoRepositorio]) -> list[dict]:
    linhas = []
    for e in estados:
        indexado, job = e.indexado, e.ultimo_job
        padrao = next((r for r in indexado.ramos if r.padrao), None) if indexado else None
        linhas.append(
            {
                "Repositório": e.repositorio.nome_completo,
                "Situação": _situacao(e),
                "Ramos": len(indexado.ramos) if indexado else None,
                "Ponta do ramo padrão": f"{padrao.nome}@{(padrao.sha or '')[:7]}" if padrao else "",
                "Ingerido em": indexado.ingerido_em if indexado else None,
                "Chunks por classe": " · ".join(
                    f"{NOME_CLASSE[c]}: {n}" for c, n in sorted(indexado.chunks_por_classe.items())
                ) if indexado else "",
                "Último job": f"{acao_do_job(job)} ({_STATUS_JOB[job.status]})" if job else "",
                # O último progresso fica visível também depois de um erro (SPEC-029, RNF02).
                "Progresso": job.progresso.descricao if job and job.progresso else "",
                "Erro": resumo_do_erro(e.erro),
            }
        )
    return linhas


# O que o levantamento leu sem erro e ainda não está no índice: pode ser ingerido (SPEC-049).
DISPONIVEL = "disponível para ingerir"
FORA_DO_INDICE = "fora do índice"


def tabela_da_organizacao(inventario: list[LinhaInventario], estados: list[EstadoRepositorio]) -> list[dict]:
    """Toda a organização numa tabela: o índice primeiro, depois o resto, por nome (SPEC-030).

    Junta o levantamento (linguagem, tamanho, último commit) e o estado no índice.
    As métricas do levantamento por período e por discussão ficam no CSV.
    """
    no_indice = {e.repositorio.nome_completo: linha for e, linha in zip(estados, tabela_repositorios(estados))}
    levantamento = {l.repositorio.nome_completo: l for l in inventario}
    indexados = {e.repositorio.nome_completo for e in estados if e.indexado}
    linhas = []
    for nome in sorted(set(no_indice) | set(levantamento), key=lambda n: (n not in indexados, n)):
        estado, l = no_indice.get(nome, {}), levantamento.get(nome)
        linhas.append(
            {
                "Repositório": nome,
                "Situação": estado.get("Situação") or (
                    FORA_DO_INDICE if l is None or l.erro else DISPONIVEL
                ),
                "Linguagem": (l.linguagem or "") if l else "",
                "Linhas de código": l.linhas_codigo if l else None,
                "Último commit": l.ultimo_commit if l and l.ultimo_commit else None,
                "Ramos": estado.get("Ramos"),
                "Ponta do ramo padrão": estado.get("Ponta do ramo padrão", ""),
                "Ingerido em": estado.get("Ingerido em"),
                "Chunks por classe": estado.get("Chunks por classe", ""),
                "Último job": estado.get("Último job", ""),
                "Progresso": estado.get("Progresso", ""),
                "Erro": estado.get("Erro") or resumo_do_erro(l.erro if l else None),
            }
        )
    return linhas


# No upload, a classe aparece pelo nome e pelo código da tese (ADR-0022).
ROTULO_CLASSE_DOCUMENTO = {c: rotulo_classe(c) for c in (ClasseAtivo.DOCUMENTACAO, ClasseAtivo.REUNIOES)}

_SITUACAO_DOCUMENTO = {
    StatusJob.PENDENTE: "na fila",
    StatusJob.EXECUTANDO: "indexando",
    StatusJob.ERRO: "erro",
}


def situacao_documento(estado: EstadoDocumento) -> str:
    if estado.removendo:
        return "removendo"
    job = estado.ultimo_job
    if job and job.status in _SITUACAO_DOCUMENTO:
        return _SITUACAO_DOCUMENTO[job.status]
    return "indexado" if estado.documento.indexado else "sem índice"


def tabela_documentos(
    estados: list[EstadoDocumento], projetos: dict[int, str] | None = None
) -> list[dict]:
    """Os documentos, sem o texto (RF18). Com `projetos` (id: nome), mostra os vínculos."""
    linhas = []
    for e in estados:
        d = e.documento
        linha = {
            "Documento": d.nome,
            "Classe": ROTULO_CLASSE_DOCUMENTO.get(d.classe, d.classe.value),
            "Formato": d.formato.value,
            "Versão": d.versao,
            "Descrição": d.descricao,
        }
        if projetos is not None:
            linha["Projetos"] = ", ".join(sorted(projetos.get(p, str(p)) for p in d.projetos))
        linha |= {
            "Situação": situacao_documento(e),
            "Partes": d.partes or None,
            "Chunks": d.chunks or None,
            "Indexado em": d.indexado_em,
            "Erro": resumo_do_erro(e.erro),
        }
        linhas.append(linha)
    return linhas


def tabela_projetos(projetos: list[Projeto], documentos: list[Documento]) -> list[dict]:
    """O resumo de cada projeto: acesso, repositórios e documentos vinculados."""
    linhas = []
    for p in projetos:
        acesso = ROTULO_VISIBILIDADE[p.visibilidade]
        if p.visibilidade is Visibilidade.RESTRITO:
            acesso = f"Restrito · {len(p.membros)} {'membro' if len(p.membros) == 1 else 'membros'}"
        linhas.append(
            {
                "Projeto": p.nome,
                "Acesso": acesso,
                "Repositórios": len(p.repositorios),
                "Documentos": sum(1 for d in documentos if p.id in d.projetos),
            }
        )
    return linhas


_CLASSE_RAMO = {
    ClasseRamo.PRINCIPAL: "principal",
    ClasseRamo.INTEGRACAO: "integração",
    ClasseRamo.EM_ANDAMENTO: "em andamento",
}


def tabela_ramos(ramos: list[Ramo]) -> list[dict]:
    """A ponta de cada ramo na última ingestão, para reproduzir o índice (RNF03).

    A classe e "No índice" mostram a regra do ADR-0027; o ramo registrado antes
    da SPEC-043 fica sem classe.
    """
    return [
        {
            "Ramo": r.nome,
            "Padrão": r.padrao,
            "Classe": _CLASSE_RAMO.get(r.classe, ""),
            "No índice": r.no_indice,
            "SHA da ponta": r.sha or "",
            "Último commit": r.ultimo_commit,
        }
        for r in ramos
    ]


def titulo_dos_ramos(ramos: list[Ramo]) -> str:
    """Quantos ramos há e, se algum ficou fora, quantos entraram no índice (SPEC-043)."""
    no_indice = sum(r.no_indice for r in ramos)
    return f"Ramos ({len(ramos)})" if no_indice == len(ramos) else f"Ramos ({len(ramos)}, {no_indice} no índice)"


def series_do_painel(painel: Painel) -> dict[str, list[dict]]:
    """As três séries dos gráficos de barras do painel de uso."""
    return {
        "dia": [{"Dia": d, "Consultas": n} for d, n in painel.por_dia],
        "projeto": [{"Projeto": p, "Consultas": n} for p, n in painel.por_projeto],
        "classe": [{"Classe": rotulo_classe(c), "Consultas": n} for c, n in painel.por_classe],
    }


def tabela_sem_resposta(consultas: list[ConsultaRegistrada]) -> list[dict]:
    """Sem o texto da pergunta, que o caso de uso nem recebe (RNF04, RF18)."""
    return [
        {
            "Data": c.criada_em.replace(tzinfo=None),
            "Projeto": c.projeto or "",
            "Escopo": ", ".join(c.escopo),
            "Classes": ", ".join(rotulo_classe(k) for k in ClasseAtivo if k in c.classes),
            "Via": c.origem_abstencao.value if c.origem_abstencao else "",
        }
        for c in consultas
    ]


def consentimento_em_texto(usuario: UsuarioCadastrado) -> str:
    c = usuario.consentimento
    return f"versão {c.versao}, em {c.em:%d/%m/%Y}" if c else "pendente"


def tabela_provedores(provedores: Sequence[ProvedorGeracao]) -> list[dict]:
    """A variável da chave e se ela existe, nunca o valor (RNF05)."""
    return [
        {
            "Provedor": p.nome,
            "Variável no .env": p.variavel_chave,
            "Chave": "sem chave" if p.variavel_chave is None else ("definida" if p.configurado else f"falta {p.variavel_chave}"),
        }
        for p in provedores
    ]


def tabela_usuarios(usuarios: list[UsuarioCadastrado]) -> list[dict]:
    return [
        {
            "E-mail": u.email,
            "Papel": ROTULO_PAPEL[u.papel],
            "Ativo": u.ativo,
            "Consentimento": consentimento_em_texto(u),
            "Cadastrado em": u.criado_em,
        }
        for u in usuarios
    ]


def faixa_de_data(quando: datetime, agora: datetime) -> str:
    """O cabeçalho da conversa na barra lateral, pelo dia no fuso de `agora` (SPEC-030)."""
    dias = (agora.date() - quando.astimezone(agora.tzinfo).date()).days
    if dias <= 0:
        return "Hoje"
    if dias == 1:
        return "Ontem"
    return "Últimos 7 dias" if dias <= 7 else "Mais antigas"


def _sem_acento(texto: str) -> str:
    decomposto = unicodedata.normalize("NFKD", texto.casefold())
    return "".join(c for c in decomposto if not unicodedata.combining(c))


def filtrar_conversas(conversas: list[Conversa], termo: str) -> list[Conversa]:
    """As conversas cujo título ou projeto contém o termo, sem acento e sem caixa."""
    busca = _sem_acento(termo.strip())
    return [c for c in conversas if busca in _sem_acento(f"{c.titulo} {c.projeto}")]
