-- SPEC-014: quem pode entrar, com que papel, e o consentimento (RF11, RNF04).
-- O e-mail fica só aqui; o log de uso e as conversas usam o id pseudônimo.
CREATE TABLE usuarios (
    email                TEXT PRIMARY KEY,  -- normalizado: minúsculo, sem espaços
    papel                TEXT NOT NULL CHECK (papel IN ('admin', 'usuario')),
    ativo                INTEGER NOT NULL CHECK (ativo IN (0, 1)),
    criado_em            TEXT NOT NULL,     -- ISO 8601
    atualizado_em        TEXT NOT NULL,
    consentimento_versao INTEGER,           -- versão do termo aceita
    consentido_em        TEXT
);
