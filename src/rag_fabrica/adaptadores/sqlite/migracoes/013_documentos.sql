-- SPEC-016: documentos enviados pelo admin e seus vínculos com projetos (RF04).
-- O documento é guardado uma vez, pelo hash do original; a classe é A2 ou A4 (ADR-0022).
CREATE TABLE documentos (
    id          INTEGER PRIMARY KEY,
    hash        TEXT NOT NULL UNIQUE,  -- sha256 do original
    nome        TEXT NOT NULL,         -- nome do arquivo no primeiro envio
    formato     TEXT NOT NULL CHECK (formato IN ('pdf', 'docx', 'markdown')),
    classe      TEXT NOT NULL CHECK (classe IN ('documentacao', 'reunioes')),
    tamanho     INTEGER NOT NULL,      -- bytes
    enviado_em  TEXT NOT NULL,         -- ISO 8601
    colecao     TEXT,                  -- nulos até o worker indexar
    partes      INTEGER NOT NULL DEFAULT 0,
    chunks      INTEGER NOT NULL DEFAULT 0,
    indexado_em TEXT
);

CREATE TABLE documentos_projetos (
    documento_id INTEGER NOT NULL REFERENCES documentos (id) ON DELETE CASCADE,
    projeto_id   INTEGER NOT NULL REFERENCES projetos (id) ON DELETE CASCADE,
    PRIMARY KEY (documento_id, projeto_id)
);
