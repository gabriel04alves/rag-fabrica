-- SPEC-002: inventário da organização, projetos e a fila de jobs.

-- `repositorios` passa a guardar todo repositório conhecido, ingerido ou não.
-- O SQLite não relaxa NOT NULL com ALTER, então a tabela é reconstruída.
CREATE TABLE repositorios_nova (
    id                INTEGER PRIMARY KEY,
    owner             TEXT NOT NULL,
    nome              TEXT NOT NULL,
    sha               TEXT,           -- nulo enquanto não ingerido
    colecao           TEXT,
    chunks_por_classe TEXT,           -- JSON {classe: contagem}
    ingerido_em       TEXT,           -- ISO 8601
    UNIQUE (owner, nome)
);
INSERT INTO repositorios_nova (id, owner, nome, sha, colecao, chunks_por_classe, ingerido_em)
    SELECT id, owner, nome, sha, colecao, chunks_por_classe, ingerido_em FROM repositorios;
DROP TABLE repositorios;
ALTER TABLE repositorios_nova RENAME TO repositorios;

-- Métricas do levantamento (C1). Sem descrição, e-mail ou nome de pessoa (RNF04).
CREATE TABLE inventario (
    repositorio_id    INTEGER PRIMARY KEY REFERENCES repositorios (id) ON DELETE CASCADE,
    visibilidade      TEXT NOT NULL,
    linguagem         TEXT,
    arquivos          INTEGER NOT NULL,
    linhas_codigo     INTEGER NOT NULL,
    tem_readme        INTEGER NOT NULL,
    tem_docs          INTEGER NOT NULL,
    tem_adr           INTEGER NOT NULL,
    issues_discutidas INTEGER NOT NULL,
    prs_discutidos    INTEGER NOT NULL,
    primeiro_commit   TEXT,           -- ISO 8601
    ultimo_commit     TEXT,
    semestres         TEXT NOT NULL,  -- JSON {"AAAA.S": {commits, contribuidores}}
    anos              TEXT NOT NULL,  -- JSON {"AAAA": {commits, contribuidores}}
    erro              TEXT,
    levantado_em      TEXT NOT NULL
);

CREATE TABLE projetos (
    id        INTEGER PRIMARY KEY,
    nome      TEXT NOT NULL UNIQUE,
    criado_em TEXT NOT NULL
);

CREATE TABLE projeto_repositorios (
    projeto_id     INTEGER NOT NULL REFERENCES projetos (id) ON DELETE CASCADE,
    repositorio_id INTEGER NOT NULL REFERENCES repositorios (id) ON DELETE CASCADE,
    PRIMARY KEY (projeto_id, repositorio_id)
);

-- Pedidos da interface que o worker executa (RF02, RNF02). Nunca guarda segredo.
CREATE TABLE jobs (
    id             INTEGER PRIMARY KEY,
    tipo           TEXT NOT NULL,     -- inventario | ingestao
    parametros     TEXT NOT NULL,     -- JSON
    status         TEXT NOT NULL,     -- pendente | executando | concluido | erro
    solicitado_por TEXT NOT NULL,
    criado_em      TEXT NOT NULL,
    iniciado_em    TEXT,
    concluido_em   TEXT,
    resultado      TEXT,              -- JSON com as contagens
    erro           TEXT
);
CREATE INDEX jobs_status ON jobs (status, id);
