"""Origem dos ativos e citações clicáveis (RF12)."""

import calendar
from dataclasses import dataclass
from enum import StrEnum

from rag_fabrica.dominio.ingestao.documentos import ORIGEM_DOCUMENTOS, ROTA_DOCUMENTO
from rag_fabrica.dominio.ingestao.repositorio import Repositorio
from rag_fabrica.dominio.taxonomia import ClasseAtivo


class TipoFonte(StrEnum):
    """De onde veio o ativo. Define o link da citação (RF12)."""

    CODIGO = "codigo"
    DOC = "doc"
    ISSUE = "issue"
    PR = "pr"
    COMMIT = "commit"
    AUTORIA = "autoria"  # resumo de quem trabalhou no repositório ou num diretório (A5)
    DOCUMENTO = "documento"  # enviado pelo admin, fora do GitHub (RF04)
    MAPA = "mapa"  # estrutura do repositório no ramo padrão: pastas, arquivos-chave, extensões (A1)
    LINHA_DO_TEMPO = "linha-do-tempo"  # atividade por mês num período, montada por regras (A3)

    @property
    def e_arquivo(self) -> bool:
        return self in (TipoFonte.CODIGO, TipoFonte.DOC)

    @property
    def tem_ramo(self) -> bool:
        """O que o filtro de ramo restringe: arquivo, commit e PR (SPEC-043); os demais são do repositório."""
        return self.e_arquivo or self in (TipoFonte.COMMIT, TipoFonte.PR)


@dataclass(frozen=True)
class Fonte:
    """Ativo citado numa resposta, com link permanente (RF12).

    O documento enviado não tem repositório: o link leva à página do app que
    mostra a parte citada.
    """

    repositorio: Repositorio | None
    caminho: str
    sha: str
    linha_inicial: int
    linha_final: int
    classe: ClasseAtivo
    tipo_fonte: TipoFonte
    ramo: str = ""  # só quando não é o padrão: código de outro ramo não parece o atual
    autores: tuple[str, ...] = ()  # handles do GitHub (RF13)
    data: str = ""  # `AAAA-MM-DD`, só dos A3
    em_andamento: bool = False  # o arquivo só está em ramos em andamento (SPEC-043)
    # Só de documento: o id, o nome, o número da parte e o rótulo dela.
    documento_id: int | None = None
    documento: str = ""
    parte: int = 0
    rotulo_parte: str = ""

    @property
    def origem(self) -> str:
        return self.repositorio.nome_completo if self.repositorio else ORIGEM_DOCUMENTOS

    def permalink(self) -> str:
        if self.tipo_fonte is TipoFonte.DOCUMENTO:
            return f"{ROTA_DOCUMENTO}?id={self.documento_id}&parte={self.parte}"
        assert self.repositorio is not None
        if self.tipo_fonte is TipoFonte.AUTORIA:
            # O histórico do diretório no SHA ingerido; sem diretório, o do repositório.
            diretorio = self.caminho.removeprefix("autoria").strip("/")
            return f"{self.repositorio.url}/commits/{self.sha}" + (f"/{diretorio}" if diretorio else "")
        if self.tipo_fonte is TipoFonte.MAPA:
            return f"{self.repositorio.url}/tree/{self.sha}"
        if self.tipo_fonte is TipoFonte.LINHA_DO_TEMPO:
            # Os commits do ramo padrão no período; o texto conta os de todos os ramos.
            inicio, fim = self._periodo()
            ano, mes = (int(p) for p in fim.split("-"))
            ultimo = calendar.monthrange(ano, mes)[1]
            return f"{self.repositorio.url}/commits/{self.sha}?since={inicio}-01&until={fim}-{ultimo:02d}"
        if not self.tipo_fonte.e_arquivo:
            # O caminho de issue, PR e commit já é o caminho no GitHub.
            return f"{self.repositorio.url}/{self.caminho}"
        return (
            f"{self.repositorio.url}/blob/{self.sha}/{self.caminho}"
            f"#L{self.linha_inicial}-L{self.linha_final}"
        )

    def rotulo(self) -> str:
        """Texto curto do link, sem o repositório."""
        numero = self.caminho.rsplit("/", 1)[-1]
        data = f", {self.data}" if self.data else ""
        match self.tipo_fonte:
            case TipoFonte.ISSUE:
                return f"issue #{numero}{data}"
            case TipoFonte.PR:
                return f"PR #{numero}{data}"
            case TipoFonte.COMMIT:
                return f"commit {numero[:7]}{data}"
            case TipoFonte.LINHA_DO_TEMPO:
                inicio, fim = self._periodo()
                return f"linha do tempo, {inicio}" + (f" a {fim}" if fim != inicio else "")
            case TipoFonte.AUTORIA:
                diretorio = self.caminho.removeprefix("autoria").strip("/")
                return f"autoria de {diretorio}/" if diretorio else "autoria do repositório"
            case TipoFonte.MAPA:
                return "mapa do repositório"
            case TipoFonte.DOCUMENTO:
                return f"{self.documento}, {self.rotulo_parte}" if self.rotulo_parte else self.documento
        rotulo = f"{self.caminho}, L{self.linha_inicial}–L{self.linha_final}"
        if not self.ramo:
            return rotulo
        return f"{rotulo} (ramo {self.ramo}{', em andamento' if self.em_andamento else ''})"

    def _periodo(self) -> tuple[str, str]:
        """Primeiro e último mês (`AAAA-MM`) do caminho `linha-do-tempo/<início>/<fim>`."""
        _, inicio, fim = self.caminho.split("/")
        return inicio, fim
