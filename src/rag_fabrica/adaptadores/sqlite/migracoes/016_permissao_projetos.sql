-- SPEC-022: projeto aberto ou restrito, e quem vê o restrito (ADR-0016, RF11).
-- Os membros só valem no projeto restrito; ficam guardados se ele volta a ser aberto.
ALTER TABLE projetos ADD COLUMN visibilidade TEXT NOT NULL DEFAULT 'aberto'
    CHECK (visibilidade IN ('aberto', 'restrito'));

-- O e-mail é o id do usuário (SPEC-014); a tabela é operacional, fora do log (RNF04).
CREATE TABLE projetos_usuarios (
    projeto_id INTEGER NOT NULL REFERENCES projetos (id) ON DELETE CASCADE,
    email      TEXT NOT NULL REFERENCES usuarios (email) ON DELETE CASCADE,
    PRIMARY KEY (projeto_id, email)
);
