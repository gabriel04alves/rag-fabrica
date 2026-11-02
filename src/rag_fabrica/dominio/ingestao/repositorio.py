"""Identidade e URL de um repositório."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Repositorio:
    owner: str
    nome: str

    @classmethod
    def de_nome_completo(cls, nome_completo: str) -> "Repositorio":
        partes = nome_completo.split("/")
        if len(partes) != 2 or not all(partes):
            raise ValueError(f"Repositório deve ser 'owner/nome': {nome_completo!r}")
        return cls(*partes)

    @property
    def nome_completo(self) -> str:
        return f"{self.owner}/{self.nome}"

    @property
    def url(self) -> str:
        return f"https://github.com/{self.nome_completo}"
