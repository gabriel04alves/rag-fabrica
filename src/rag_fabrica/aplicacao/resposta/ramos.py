"""O ramo nomeado na pergunta no `responder` (SPEC-044).

O reconhecimento fica no núcleo, como o escopo: nenhum agente escolhe o ramo
(ADR-0025). O catálogo é a lista de ramos do escopo na última ingestão.
"""

from collections.abc import Callable, Sequence
from dataclasses import replace

from rag_fabrica.aplicacao.resposta.estrategia import Pedido, Registro
from rag_fabrica.dominio import LIMITE_EM_ANDAMENTO, Fonte, RepositorioIndexado, Resposta, Trecho
from rag_fabrica.dominio.resposta.ramos import RamoReconhecido, SituacaoRamo, reconhecer_ramo, sem_ramo_no_texto

# Quantos ramos o aviso lista por repositório, para não virar inventário.
MAXIMO_RAMOS_NO_AVISO = 8


def catalogo_de_ramos(escopo: Sequence[RepositorioIndexado]) -> list[str]:
    """Os nomes dos ramos do escopo, sem repetir, na ordem dos repositórios."""
    return list(dict.fromkeys(ramo.nome for repositorio in escopo for ramo in repositorio.ramos))


def reconhecer(
    pergunta: str, reescrita: str | None, escopo: Sequence[RepositorioIndexado]
) -> RamoReconhecido | None:
    """O ramo da pergunta; sem ele, o da reescrita, que traz o do histórico ("e na dev?")."""
    catalogo = catalogo_de_ramos(escopo)
    na_pergunta = reconhecer_ramo(pergunta, catalogo)
    if na_pergunta and na_pergunta.no_catalogo:
        return na_pergunta
    na_reescrita = reconhecer_ramo(reescrita, catalogo) if reescrita else None
    if na_reescrita and (na_reescrita.no_catalogo or not na_pergunta):
        return na_reescrita
    return na_pergunta


def sem_o_ramo(ramo: str, escopo: Sequence[RepositorioIndexado]) -> list[str]:
    """Os repositórios do escopo que não têm o ramo do catálogo."""
    return [r.repositorio.nome_completo for r in escopo if all(x.nome != ramo for x in r.ramos)]


def fora_do_indice(ramo: str, escopo: Sequence[RepositorioIndexado]) -> tuple[list[str], bool]:
    """Os repositórios em que o ramo existe e ficou fora do índice, e se é assim em todos (SPEC-043)."""
    com_o_ramo = [(r.repositorio.nome_completo, x) for r in escopo for x in r.ramos if x.nome == ramo]
    fora = [nome for nome, x in com_o_ramo if not x.no_indice]
    return fora, bool(fora) and len(fora) == len(com_o_ramo)


def aviso_fora_do_indice(ramo: str, repositorios: Sequence[str]) -> str:
    return (
        f"O ramo {ramo} existe em {', '.join(repositorios)}, mas não está no índice: entram o principal, "
        f"a integração e os {LIMITE_EM_ANDAMENTO} ramos em andamento de commit mais recente."
    )


def ramos_com_conteudo(trechos: Sequence[Trecho], ramo: str, catalogo: Sequence[str]) -> list[str]:
    """Os outros ramos onde os arquivos achados estão, na ordem do catálogo."""
    achados = {nome for t in trechos if t.chunk.tipo_fonte.e_arquivo for nome in t.chunk.ramos} - {ramo}
    return [nome for nome in catalogo if nome in achados] + sorted(achados - set(catalogo))


def aviso_inexistente(nome: str, escopo: Sequence[RepositorioIndexado]) -> str:
    """O ramo que nenhum repositório do escopo tem, com os ramos de cada um (RF14)."""
    linhas = []
    for repositorio in escopo:
        nomes = [r.nome for r in repositorio.ramos]
        mais = len(nomes) - MAXIMO_RAMOS_NO_AVISO
        lista = ", ".join(nomes[:MAXIMO_RAMOS_NO_AVISO]) + (f" e mais {mais}" if mais > 0 else "")
        linhas.append(f"- {repositorio.repositorio.nome_completo}: {lista or 'nenhum ramo ingerido'}")
    return (
        f"O ramo {nome} não existe nos repositórios do escopo. A resposta abaixo busca em todos os ramos. "
        "Ramos de cada repositório:\n" + "\n".join(linhas)
    )


def aviso_falta_em(ramo: str, repositorios: Sequence[str]) -> str:
    return (
        f"O ramo {ramo} não existe em {', '.join(repositorios)}: a busca nesses repositórios ficou "
        "sem código e documentação."
    )


def aviso_em_outros(ramo: str, outros: Sequence[str]) -> str:
    rotulo = "no ramo" if len(outros) == 1 else "nos ramos"
    return f"No ramo {ramo}, não encontrei esse conteúdo. Ele aparece {rotulo} {', '.join(outros)}."


def nota_em_andamento(fontes: Sequence[Fonte]) -> str | None:
    """A nota fixa da resposta que cita ramo em andamento, sem LLM (RF12, SPEC-043)."""
    ramos = list(dict.fromkeys(f.ramo for f in fontes if f.em_andamento and f.ramo))
    if not ramos:
        return None
    return (
        f"Parte desta resposta vem de ramos em andamento ({', '.join(ramos)}), "
        "que ainda não estão no principal nem na integração."
    )


def aviso_sem_conteudo(ramo: str) -> str:
    return f"O ramo {ramo} existe, mas não encontrei esse conteúdo nele nem nos outros ramos."


def com_aviso_do_ramo(
    resposta: Resposta,
    reconhecido: RamoReconhecido,
    pedido: Pedido,
    registro: Registro,
    recuperar: Callable[..., tuple[list[Trecho], list[Trecho]]],
) -> Resposta:
    """Diz onde está o conteúdo do ramo pedido, sem chamar o LLM (RF14, SPEC-044).

    Na abstenção, uma busca sem o filtro (só embedding e índice, por `recuperar`)
    diz em que ramos o conteúdo aparece; a abstenção continua no registro.
    """
    registro.ramo = reconhecido.nome
    if not reconhecido.no_catalogo:
        registro.ramo_situacao = SituacaoRamo.INEXISTENTE
        aviso = aviso_inexistente(reconhecido.nome, pedido.escopo)
        registro.notas.append(aviso)
        return replace(resposta, texto=f"{aviso}\n\n{resposta.texto}")
    texto = resposta.texto
    if faltam := sem_o_ramo(reconhecido.nome, pedido.escopo):
        registro.notas.append(aviso := aviso_falta_em(reconhecido.nome, faltam))
        texto = f"{aviso}\n\n{texto}"
    # O ramo existe e a regra do ADR-0027 o deixou fora: só os commits e PRs dele estão no índice.
    fora, so_fora = fora_do_indice(reconhecido.nome, pedido.escopo)
    if fora:
        registro.notas.append(aviso := aviso_fora_do_indice(reconhecido.nome, fora))
        texto = f"{aviso}\n\n{texto}"
    if so_fora:
        registro.ramo_situacao = SituacaoRamo.FORA_DO_INDICE
        return replace(resposta, texto=texto)
    if not resposta.abstencao:
        registro.ramo_situacao = SituacaoRamo.NO_RAMO
        return replace(resposta, texto=texto)
    busca = sem_ramo_no_texto(pedido.busca, reconhecido.nome)
    evidencia, _ = recuperar(busca, pedido.escopo, pedido.documentos, pedido.perfil)
    if outros := ramos_com_conteudo(evidencia, reconhecido.nome, catalogo_de_ramos(pedido.escopo)):
        registro.ramo_situacao = SituacaoRamo.EM_OUTRO_RAMO
        aviso = aviso_em_outros(reconhecido.nome, outros)
    else:
        registro.ramo_situacao = SituacaoRamo.SEM_CONTEUDO
        aviso = aviso_sem_conteudo(reconhecido.nome)
    registro.notas.append(aviso)
    return replace(resposta, texto=f"{texto}\n\n{aviso}")
