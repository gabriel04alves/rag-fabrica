-- SPEC-006: perfil versionado e registro completo de consultas (RF16, RNF03).

-- Uma versão nunca muda: alterar um parâmetro grava a versão seguinte.
CREATE TABLE perfis (
    versao      INTEGER PRIMARY KEY,
    modelo      TEXT NOT NULL,
    temperatura REAL NOT NULL,
    top_k       INTEGER NOT NULL,
    limiar      REAL NOT NULL,
    criado_em   TEXT NOT NULL  -- ISO 8601
);

CREATE TRIGGER perfis_sem_update BEFORE UPDATE ON perfis
BEGIN
    SELECT RAISE(ABORT, 'versão do perfil é imutável');
END;

CREATE TRIGGER perfis_sem_delete BEFORE DELETE ON perfis
BEGIN
    SELECT RAISE(ABORT, 'versão do perfil é imutável');
END;

-- As consultas da fatia vertical ficam com estas colunas nulas.
ALTER TABLE consultas ADD COLUMN usuario TEXT;            -- id pseudônimo (RNF04)
ALTER TABLE consultas ADD COLUMN perfil_versao INTEGER REFERENCES perfis (versao);
ALTER TABLE consultas ADD COLUMN embedder TEXT;           -- modelo que gerou o índice
ALTER TABLE consultas ADD COLUMN resposta TEXT;           -- nula quando houve erro
ALTER TABLE consultas ADD COLUMN fontes TEXT;             -- JSON [{permalink, classe, tipo_fonte}]
ALTER TABLE consultas ADD COLUMN fontes_citadas INTEGER;
ALTER TABLE consultas ADD COLUMN tokens_entrada INTEGER;
ALTER TABLE consultas ADD COLUMN tokens_saida INTEGER;
ALTER TABLE consultas ADD COLUMN erro TEXT;
