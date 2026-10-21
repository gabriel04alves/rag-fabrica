-- SPEC-018: o voto do usuário em cada resposta (RF17, C4).
-- Uma linha por consulta: votar de novo troca o voto, e desmarcar apaga a linha.
CREATE TABLE feedback (
    consulta_id   INTEGER PRIMARY KEY REFERENCES consultas (id) ON DELETE CASCADE,
    usuario       TEXT NOT NULL,     -- id pseudônimo (RNF04)
    voto          INTEGER NOT NULL CHECK (voto IN (0, 1)),  -- o do st.feedback("thumbs")
    comentario    TEXT NOT NULL DEFAULT '',  -- segredos mascarados pelo núcleo (RF18)
    criado_em     TEXT NOT NULL,     -- ISO 8601
    atualizado_em TEXT NOT NULL
);
