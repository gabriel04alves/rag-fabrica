# Imagem única do app e do worker (SPEC-009): mesmo uv.lock e Python 3.13 (RNF08).
# O PyTorch vem do índice CPU (pyproject.toml): o embedder local roda em CPU (ADR-0023).
# Sem .env: as chaves chegam em tempo de execução pelo compose.yaml (RNF05).
# Construída da raiz do repositório: docker build -f docker/Dockerfile .
# Fixada por digest (lista de manifestos multiplataforma): a tag muda com o tempo.
# Para atualizar: docker pull python:3.13-slim-bookworm e o RepoDigests do inspect.
FROM python:3.13-slim-bookworm@sha256:a1165e272e578941b84abc79e4ab38a0305cd12803a5c4247979ac7655f4d641

# O coletor chama o binário `git` (ADR-0011).
RUN apt-get update \
    && apt-get install -y --no-install-recommends git ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Mesma versão do uv do desenvolvimento.
COPY --from=ghcr.io/astral-sh/uv:0.13.1 /uv /usr/local/bin/uv

# O fuso da Fábrica para os logs e a hora do sistema; a interface converte por conta própria.
ENV PYTHONUNBUFFERED=1 \
    TZ=America/Sao_Paulo \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    PATH="/app/.venv/bin:$PATH" \
    RAG_DIR_DADOS=/dados

WORKDIR /app

# Dependências numa camada própria, reaproveitada enquanto o lock não muda.
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --locked --no-dev --no-group avaliacao --no-install-project

COPY src ./src
RUN uv sync --locked --no-dev --no-group avaliacao

# Usuário sem privilégio, dono de /dados, para o volume nascer com o dono certo.
RUN useradd --create-home --uid 1000 rag \
    && mkdir /dados /modelos \
    && chown rag:rag /dados /modelos
USER rag

VOLUME ["/dados", "/modelos"]
