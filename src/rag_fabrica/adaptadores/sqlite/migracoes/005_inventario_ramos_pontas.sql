-- Segunda revisão da SPEC-002: a ponta de cada ramo, para reproduzir as
-- contagens de todos os ramos (RNF03). Sai junto com a linha do inventário.
CREATE TABLE inventario_ramos (
    repositorio_id INTEGER NOT NULL REFERENCES inventario (repositorio_id) ON DELETE CASCADE,
    nome           TEXT NOT NULL,
    sha            TEXT,
    ultimo_commit  TEXT NOT NULL,  -- ISO 8601
    padrao         INTEGER NOT NULL,
    PRIMARY KEY (repositorio_id, nome)
);
