"""O painel de uso em séries e linhas de tabela, sem o texto da pergunta (RF16, RNF04)."""

from rag_fabrica.app.formatters.rotulos import rotulo_classe
from rag_fabrica.dominio import ClasseAtivo, ConsultaRegistrada, Painel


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
