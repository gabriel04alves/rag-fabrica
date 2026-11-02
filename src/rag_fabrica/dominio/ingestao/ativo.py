"""Ativo classificado da camada prata, com texto mascarado (RF15, RF18)."""

from dataclasses import dataclass

from rag_fabrica.dominio.ingestao.fontes import TipoFonte
from rag_fabrica.dominio.taxonomia import ClasseAtivo


@dataclass(frozen=True)
class Ativo:
    """Ativo da camada prata: classificado e com o texto já mascarado (RF15, RF18)."""

    tipo_fonte: TipoFonte
    classe: ClasseAtivo
    caminho: str  # arquivo, ou `issues/N`, `pull/N`, `commit/<sha>`
    sha: str
    texto: str
    # Repetido no início de cada chunk depois do primeiro, como "Issue #12: título".
    cabecalho: str = ""
    # Só de arquivo: o blob, os ramos que o contêm e o ramo cujo SHA é citado.
    blob: str = ""
    ramos: tuple[str, ...] = ()
    ramo: str = ""
    em_andamento: bool = False  # o arquivo só está em ramos em andamento (SPEC-043)
    autores: tuple[str, ...] = ()  # de arquivo e de commit, pelo handle (RF13)
    data: str = ""  # `AAAA-MM-DD`, só dos A3: abertura da discussão, data do commit, início do período
