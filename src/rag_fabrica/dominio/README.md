# `dominio`

Entidades e regras do negócio, sem tecnologia: nada de Streamlit, Chroma, Gemini ou SQL aqui. Entidades são `dataclass`.

| Arquivo | O que tem |
| --- | --- |
| `modelos.py` | Entidades centrais: `Repositorio`, `Chunk`, `Trecho`, `Fonte`, `Resposta`, `Consulta` |
| `taxonomia.py` | Classes de ativo A1 a A5 e tipos de fonte (ADR-0015) |
| `agentes.py` | Modo multiagente: papéis, esforço por papel, `Plano`, `Veredito`, `Etapa`, `ModoResposta`, `Estilo` |
| `depuracao.py` | `EventoDepuracao`: um passo do rastro do modo desenvolvedor |
| `acesso.py` | Usuários e papéis (RF11) |
| `autoria.py` | Autoria pelo handle do GitHub (A5, RF13) |
| `conversa.py` | Conversa com escopo fixo e histórico (RF06) |
| `documentos.py` | Documentos enviados pelo admin (RF04) |
| `perfil.py` | Perfil versionado do `responder`: parâmetros, mapa de modelos e política de resposta (RF09, RF10, RNF03) |
| `jobs.py` | Projetos, a fila do worker (RF01, RF02) e a situação da ingestão para o painel (`FilaCheia`, `SituacaoDaIngestao`; SPEC-049) |
| `diferenca.py` | Diferença entre os chunks do índice e os da ingestão, para embeddar só o que mudou (SPEC-015) |
| `ramos.py` | O ramo nomeado na pergunta: nome oficial e reconhecimento (SPEC-044) |
| `sincronizacao.py` | A agenda da sincronização dos repositórios (SPEC-015, RF03) |
| `inventario.py`, `painel.py`, `feedback.py`, `consentimento.py`, `diagramas.py` | Inventário (KM B2), painel de uso (KM B4), voto nas respostas (RF17), termo (RNF04) e diagramas mermaid (RF07) |
