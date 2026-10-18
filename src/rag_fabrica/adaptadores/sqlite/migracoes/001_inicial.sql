-- Fatia vertical (SPEC-001): o mínimo de repositorios e consultas.
-- As SPEC-002 e SPEC-006 estendem estas tabelas.

CREATE TABLE repositorios (
    id                INTEGER PRIMARY KEY,
    owner             TEXT NOT NULL,
    nome              TEXT NOT NULL,
    sha               TEXT NOT NULL,
    colecao           TEXT NOT NULL,
    chunks_por_classe TEXT NOT NULL,  -- JSON {classe: contagem}
    ingerido_em       TEXT NOT NULL,  -- ISO 8601
    UNIQUE (owner, nome)
);

CREATE TABLE consultas (
    id          INTEGER PRIMARY KEY,
    criada_em   TEXT NOT NULL,     -- ISO 8601
    pergunta    TEXT NOT NULL,
    escopo      TEXT NOT NULL,     -- JSON [owner/nome]
    ativos      TEXT NOT NULL,     -- JSON [{repositorio, caminho, linhas, classe, sha, distancia}]
    modelo      TEXT NOT NULL,
    latencia_ms INTEGER NOT NULL
);
