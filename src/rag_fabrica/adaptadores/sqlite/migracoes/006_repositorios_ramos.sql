-- SPEC-024: os ramos da última ingestão, com a ponta de cada um, para
-- reproduzir o índice (RNF03). Cada ingestão substitui a lista; o histórico
-- por ingestão fica no resultado do job.
CREATE TABLE repositorios_ramos (
    repositorio_id INTEGER NOT NULL REFERENCES repositorios (id) ON DELETE CASCADE,
    nome           TEXT NOT NULL,
    sha            TEXT,
    ultimo_commit  TEXT NOT NULL,  -- ISO 8601
    padrao         INTEGER NOT NULL,
    PRIMARY KEY (repositorio_id, nome)
);
