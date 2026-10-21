-- SPEC-016, mudanças do humano: descrição opcional e versões de um documento.
-- `documentos` guarda a versão atual; as anteriores ficam para reproduzir consultas (RNF03).
ALTER TABLE documentos ADD COLUMN descricao TEXT NOT NULL DEFAULT '';
ALTER TABLE documentos ADD COLUMN versao INTEGER NOT NULL DEFAULT 1;

CREATE TABLE documentos_versoes (
    documento_id INTEGER NOT NULL REFERENCES documentos (id) ON DELETE CASCADE,
    versao       INTEGER NOT NULL,
    hash         TEXT NOT NULL,
    formato      TEXT NOT NULL CHECK (formato IN ('pdf', 'docx', 'markdown')),
    tamanho      INTEGER NOT NULL,
    enviada_em   TEXT NOT NULL,
    PRIMARY KEY (documento_id, versao)
);
INSERT INTO documentos_versoes (documento_id, versao, hash, formato, tamanho, enviada_em)
    SELECT id, 1, hash, formato, tamanho, enviado_em FROM documentos;
