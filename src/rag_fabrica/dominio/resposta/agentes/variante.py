"""As variantes do `responder` que a avaliação compara (RF19, SPEC-057).

O chat usa sempre a completa; só a rodada de avaliação pede outra. A Base
responde sem índice, como piso de referência; a sem raciocínio tira o
especialista do porquê, a classe A3 (Decisão) e a linha do tempo, que é a
ablação da classe e do seu caminho, com os fatores confundidos (guia de
conceitos, seção 6.1).
"""

from enum import StrEnum

from rag_fabrica.dominio.ingestao.fontes import TipoFonte
from rag_fabrica.dominio.resposta.agentes.papeis import ESPECIALIDADES, ESPECIALISTAS, PapelAgente


class Variante(StrEnum):
    COMPLETA = "completa"
    SEM_INDICE = "sem-indice"  # a Base: uma chamada, sem índice nem mapa
    SEM_RACIOCINIO = "sem-raciocinio"  # sem o especialista do porquê e sem a classe A3

    @property
    def com_indice(self) -> bool:
        return self is not Variante.SEM_INDICE

    @property
    def especialistas(self) -> tuple[PapelAgente, ...]:
        """Os especialistas que o orquestrador pode acionar."""
        if self is Variante.SEM_INDICE:
            return ()
        if self is Variante.SEM_RACIOCINIO:
            return tuple(p for p in ESPECIALISTAS if p is not PapelAgente.PORQUE)
        return ESPECIALISTAS

    @property
    def tipos_fora(self) -> frozenset[TipoFonte]:
        """Os tipos de fonte que nenhuma busca da variante traz: na sem raciocínio, os do porquê."""
        if self is Variante.SEM_RACIOCINIO:
            return ESPECIALIDADES[PapelAgente.PORQUE]
        return frozenset()

    @property
    def linha_do_tempo(self) -> bool:
        """A linha do tempo é classe A3 e só o porquê a lê: sai junto com ele."""
        return self is Variante.COMPLETA
