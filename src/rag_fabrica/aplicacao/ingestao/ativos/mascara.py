"""A máscara de segredos de um repositório: mascara cada texto e soma as ocorrências (RF18)."""

from rag_fabrica.aplicacao.segredos import mascarar


class Mascara:
    """Mascara cada texto e soma as ocorrências do repositório."""

    def __init__(self):
        self.total = 0

    def __call__(self, texto: str) -> str:
        texto, n = mascarar(texto)
        self.total += n
        return texto
