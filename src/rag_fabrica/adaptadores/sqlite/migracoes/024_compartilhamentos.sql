-- SPEC-056: conversa compartilhada por link interno, só leitura e revogável (RF20, ADR-0034).
-- Sem e-mail, sem quem recebeu e sem contagem de aberturas: nada liga as pessoas (RNF04).
CREATE TABLE compartilhamentos (
    id           INTEGER PRIMARY KEY,
    conversa_id  INTEGER NOT NULL REFERENCES conversas (id) ON DELETE CASCADE,
    token_hash   TEXT NOT NULL UNIQUE,  -- SHA-256 do token; o token só existe no link
    ate_mensagem INTEGER NOT NULL,      -- id da última mensagem incluída (a fotografia)
    criado_em    TEXT NOT NULL,         -- ISO 8601
    revogado_em  TEXT                   -- nulo enquanto o link vale
);

-- No máximo um link ativo por conversa; gerar outro revoga o anterior.
CREATE UNIQUE INDEX compartilhamentos_ativo ON compartilhamentos (conversa_id) WHERE revogado_em IS NULL;
