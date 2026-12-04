"""O contrato entre o `Responder` e as estratégias: o `Pedido` e o `Registro` (SPEC-039)."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

from rag_fabrica.aplicacao.resposta.chamadas import Chamadas
from rag_fabrica.dominio import Documento, Mensagem, OrigemConsulta, Perfil, Projeto, RepositorioIndexado, Trecho
from rag_fabrica.dominio.resposta.agentes import Estilo, ModoResposta, PapelAgente, Variante
from rag_fabrica.dominio.resposta.depuracao import EventoDepuracao, TipoEvento
from rag_fabrica.portas import CadeiaModelos, ModeloEscolhido


@dataclass(frozen=True)
class Pedido:
    """O que uma estratégia recebe do `Responder`, depois da reescrita."""

    pergunta: str  # como veio, para o alerta de segredo
    busca: str  # a reescrita, com histórico; senão, a pergunta
    escopo: Sequence[RepositorioIndexado]
    documentos: Sequence[Documento]
    perfil: Perfil
    ramos_padrao: Mapping[str, str]
    historico: Sequence[Mensagem] = ()
    estilo: Estilo = Estilo.DIDATICO
    # O modelo do perfil, para o papel fora do mapa.
    padrao: ModeloEscolhido | None = None
    # As cadeias do mapa da versão do perfil, montadas uma vez por pergunta (SPEC-026).
    cadeias: Mapping[PapelAgente, CadeiaModelos] = field(default_factory=dict)
    # O ramo do catálogo que a pergunta nomeia: a busca de arquivos fica nele (SPEC-044).
    ramo: str | None = None
    # O chat usa sempre a completa; a rodada de avaliação pede as outras (SPEC-057).
    variante: Variante = Variante.COMPLETA

    def modelo(self, papel: PapelAgente) -> CadeiaModelos | ModeloEscolhido:
        """A cadeia do papel no mapa; sem ela, o modelo do perfil."""
        escolhido = self.cadeias.get(papel) or self.padrao
        assert escolhido is not None
        return escolhido


@dataclass
class Registro:
    """O que a consulta acumula até ser registrada, com sucesso ou com erro."""

    pergunta: str
    projeto: Projeto | None
    conversa_id: int | None
    chamadas: Chamadas
    modo: ModoResposta = ModoResposta.SIMPLES
    reescrita: str | None = None
    trechos: list[Trecho] = field(default_factory=list)  # a evidência, na ordem da busca
    proximos: list[Trecho] = field(default_factory=list)  # os mais próximos, para a sugestão
    plano: dict | None = None
    veredito: str | None = None
    instrucoes_hash: str | None = None
    ramo: str | None = None  # o ramo que a pergunta nomeia (SPEC-044)
    ramo_situacao: str | None = None  # uma `SituacaoRamo`
    origem: OrigemConsulta = OrigemConsulta.CHAT  # o chat ou a rodada de avaliação (SPEC-057)
    contexto: list[Trecho] = field(default_factory=list)  # mapa e linha do tempo lidos, fora da busca
    notas: list[str] = field(default_factory=list)  # o texto fixo que o núcleo acrescentou (ramo)

    def avisar(self, tipo: TipoEvento, titulo: str, papel: PapelAgente | None = None, **campos) -> None:
        """Um passo para o modo desenvolvedor; sem observador, nada acontece (SPEC-039)."""
        self.chamadas.avisar(EventoDepuracao(tipo, titulo, papel, **campos))
