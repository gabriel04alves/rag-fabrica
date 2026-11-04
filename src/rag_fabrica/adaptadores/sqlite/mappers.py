"""Conversões de linhas e JSON do SQLite em entidades e de volta."""

import json
import sqlite3
from dataclasses import replace
from datetime import datetime
from typing import Any
from rag_fabrica.dominio import (
    Atividade,
    Chunk,
    ClasseAtivo,
    ClasseRamo,
    Consentimento,
    ConsultaRegistrada,
    Conversa,
    EtapaIngestao,
    Fonte,
    Job,
    MapaModelos,
    OrigemAbstencao,
    Papel,
    ParametrosPerfil,
    Perfil,
    ProgressoIngestao,
    Ramo,
    Repositorio,
    Resposta,
    StatusJob,
    TipoFonte,
    TipoJob,
    UsuarioCadastrado,
    Voto,
)


def data(texto: str | None) -> datetime | None:
    return datetime.fromisoformat(texto) if texto else None


def iso(data: datetime | None) -> str | None:
    return data.isoformat() if data else None


def ramo(linha: sqlite3.Row) -> Ramo:
    return Ramo(linha["nome"], datetime.fromisoformat(linha["ultimo_commit"]), bool(linha["padrao"]), linha["sha"])


def ramo_indexado(linha: sqlite3.Row) -> Ramo:
    """O ramo da última ingestão; o registrado antes da SPEC-043 vem sem classe."""
    classe = ClasseRamo(linha["classe"]) if linha["classe"] else None
    return replace(ramo(linha), classe=classe, no_indice=bool(linha["no_indice"]))


def atividades_json(atividades: dict[str, Atividade]) -> str:
    return json.dumps(
        {p: {"commits": a.commits, "contribuidores": a.contribuidores} for p, a in atividades.items()}
    )


def atividades(texto: str) -> dict[str, Atividade]:
    return {p: Atividade(**a) for p, a in json.loads(texto).items()}


def progresso_json(progresso: ProgressoIngestao) -> dict[str, Any]:
    return {
        "etapa": progresso.etapa.value,
        "ramos": progresso.ramos,
        "textos_embeddados": progresso.textos_embeddados,
        "textos_total": progresso.textos_total,
        "memoria_mb": progresso.memoria_mb,
        "cpu_pct": progresso.cpu_pct,
        "threads": progresso.threads,
        "nucleos": progresso.nucleos,
    }


def progresso(bruto: str | None) -> ProgressoIngestao | None:
    if not bruto:
        return None
    dados = json.loads(bruto)
    return ProgressoIngestao(
        etapa=EtapaIngestao(dados["etapa"]),
        ramos=dados["ramos"],
        textos_embeddados=dados["textos_embeddados"],
        textos_total=dados["textos_total"],
        memoria_mb=dados.get("memoria_mb"),  # jobs gravados antes da SPEC-049 não têm
        cpu_pct=dados.get("cpu_pct"),  # nem a CPU, antes da SPEC-054
        threads=dados.get("threads"),
        nucleos=dados.get("nucleos"),
    )


def consulta_registrada(linha: sqlite3.Row) -> ConsultaRegistrada:
    """Linhas da fatia vertical têm as colunas da SPEC-006 em diante nulas."""
    return ConsultaRegistrada(
        criada_em=datetime.fromisoformat(linha["criada_em"]),
        escopo=tuple(json.loads(linha["escopo"])),
        latencia_ms=linha["latencia_ms"],
        classes=frozenset(ClasseAtivo(a["classe"]) for a in json.loads(linha["ativos"])),
        projeto_id=linha["projeto_id"],
        projeto=linha["projeto"],
        abstencao=None if linha["abstencao"] is None else bool(linha["abstencao"]),
        origem_abstencao=OrigemAbstencao(linha["origem_abstencao"]) if linha["origem_abstencao"] else None,
        erro=linha["erro"] is not None,
        tokens_entrada=linha["tokens_entrada"],
        tokens_saida=linha["tokens_saida"],
        voto=None if linha["voto"] is None else Voto(linha["voto"]),
        comentada=bool(linha["comentada"]),
    )


def do_documento(ativo: Chunk | Fonte) -> dict[str, Any]:
    """Os campos do documento enviado; vazio para o ativo de repositório."""
    if ativo.documento_id is None:
        return {}
    return {
        "documento_id": ativo.documento_id,
        "documento": ativo.documento,
        "parte": ativo.parte,
        "rotulo_parte": ativo.rotulo_parte,
    } | ({"documento_versao": ativo.documento_versao} if isinstance(ativo, Chunk) else {})


def resposta_json(resposta: Resposta) -> str:
    return json.dumps(
        {
            "texto": resposta.texto,
            "fontes_citadas": resposta.fontes_citadas,
            "abstencao": resposta.abstencao,
            "origem_abstencao": resposta.origem_abstencao.value if resposta.origem_abstencao else None,
            "autores_sugeridos": list(resposta.autores_sugeridos),
            "consulta_id": resposta.consulta_id,
            "fontes": [
                {
                    "repositorio": [f.repositorio.owner, f.repositorio.nome] if f.repositorio else None,
                    "caminho": f.caminho,
                    "sha": f.sha,
                    "linha_inicial": f.linha_inicial,
                    "linha_final": f.linha_final,
                    "classe": f.classe.value,
                    "tipo_fonte": f.tipo_fonte.value,
                    "ramo": f.ramo,
                    "autores": list(f.autores),
                    "data": f.data,
                    "em_andamento": f.em_andamento,
                }
                | do_documento(f)
                for f in resposta.fontes
            ],
        },
        ensure_ascii=False,
    )


def resposta(texto: str) -> Resposta:
    dados = json.loads(texto)
    fontes = [
        Fonte(
            repositorio=Repositorio(*f["repositorio"]) if f["repositorio"] else None,
            caminho=f["caminho"],
            sha=f["sha"],
            linha_inicial=f["linha_inicial"],
            linha_final=f["linha_final"],
            classe=ClasseAtivo(f["classe"]),
            tipo_fonte=TipoFonte(f["tipo_fonte"]),
            ramo=f["ramo"],
            autores=tuple(f.get("autores", ())),
            data=f.get("data", ""),  # as mensagens de antes da SPEC-025 não têm
            em_andamento=f.get("em_andamento", False),  # nem as de antes da SPEC-043
            documento_id=f.get("documento_id"),
            documento=f.get("documento", ""),
            parte=f.get("parte", 0),
            rotulo_parte=f.get("rotulo_parte", ""),
        )
        for f in dados["fontes"]
    ]
    origem = dados.get("origem_abstencao")
    return Resposta(
        dados["texto"],
        fontes,
        dados["fontes_citadas"],
        dados["abstencao"],
        OrigemAbstencao(origem) if origem else None,
        tuple(dados.get("autores_sugeridos", ())),
        dados.get("consulta_id"),  # as mensagens de antes da SPEC-018 não têm
    )


def perfil(linha: sqlite3.Row) -> Perfil:
    return Perfil(
        versao=linha["versao"],
        parametros=ParametrosPerfil(
            modelo=linha["modelo"],
            temperatura=linha["temperatura"],
            top_k=linha["top_k"],
            limiar=linha["limiar"],
            modelos=MapaModelos.de_dict(json.loads(linha["modelos"])) if linha["modelos"] is not None else None,
            politica=linha["politica"],
        ),
        criado_em=datetime.fromisoformat(linha["criado_em"]),
    )


def usuario(linha: sqlite3.Row) -> UsuarioCadastrado:
    consentimento = None
    if linha["consentimento_versao"] is not None:
        consentimento = Consentimento(linha["consentimento_versao"], datetime.fromisoformat(linha["consentido_em"]))
    return UsuarioCadastrado(
        email=linha["email"],
        papel=Papel(linha["papel"]),
        ativo=bool(linha["ativo"]),
        criado_em=datetime.fromisoformat(linha["criado_em"]),
        consentimento=consentimento,
    )


def job(linha: sqlite3.Row) -> Job:
    return Job(
        id=linha["id"],
        tipo=TipoJob(linha["tipo"]),
        parametros=json.loads(linha["parametros"]),
        status=StatusJob(linha["status"]),
        solicitado_por=linha["solicitado_por"],
        criado_em=datetime.fromisoformat(linha["criado_em"]),
        iniciado_em=data(linha["iniciado_em"]),
        concluido_em=data(linha["concluido_em"]),
        resultado=json.loads(linha["resultado"]) if linha["resultado"] else None,
        erro=linha["erro"],
        progresso=progresso(linha["progresso"]),
        progresso_em=data(linha["progresso_em"]),
    )


def conversa(linha: sqlite3.Row) -> Conversa:
    return Conversa(
        id=linha["id"],
        usuario=linha["usuario"],
        projeto_id=linha["projeto_id"],
        projeto=linha["projeto"],
        repositorios=tuple(Repositorio(*r) for r in json.loads(linha["repositorios"])),
        titulo=linha["titulo"],
        criada_em=datetime.fromisoformat(linha["criada_em"]),
    )
