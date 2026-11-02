"""Id pseudônimo do usuário para o log de consultas (RNF04).

HMAC-SHA256 com um sal do `.env`: o mesmo usuário tem sempre o mesmo id, e sem
o sal não se volta ao e-mail. O sal é segredo e fica só aqui (RNF05).
"""

import hashlib
import hmac

TAMANHO = 16  # caracteres hexadecimais: 64 bits bastam para não colidir aqui


class PseudonimizadorHmac:
    def __init__(self, sal: str):
        if not sal:
            raise ValueError("O pseudônimo precisa de um sal")
        self._sal = sal.encode()

    def __repr__(self) -> str:
        return "PseudonimizadorHmac()"

    def pseudonimo(self, id_usuario: str) -> str:
        return hmac.new(self._sal, id_usuario.encode(), hashlib.sha256).hexdigest()[:TAMANHO]
