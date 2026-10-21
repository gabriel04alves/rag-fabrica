-- SPEC-007: conversas com escopo fixo e histórico salvo (RF06, B3).

CREATE TABLE conversas (
    id           INTEGER PRIMARY KEY,
    usuario      TEXT NOT NULL,     -- id pseudônimo (RNF04)
    projeto_id   INTEGER NOT NULL,  -- sem FK: a conversa sobrevive à remoção do projeto
    projeto      TEXT NOT NULL,     -- o nome quando a conversa começou
    repositorios TEXT NOT NULL,     -- JSON [owner/nome], o escopo fixo
    titulo       TEXT NOT NULL,
    criada_em    TEXT NOT NULL      -- ISO 8601
);

CREATE INDEX conversas_usuario ON conversas (usuario, criada_em);

CREATE TABLE mensagens (
    id          INTEGER PRIMARY KEY,
    conversa_id INTEGER NOT NULL REFERENCES conversas (id) ON DELETE CASCADE,
    papel       TEXT NOT NULL,      -- user ou assistant
    texto       TEXT NOT NULL,
    resposta    TEXT,               -- JSON da resposta, só do assistente
    criada_em   TEXT NOT NULL
);

CREATE INDEX mensagens_conversa ON mensagens (conversa_id, id);

-- Campos que faltavam em `consultas` (revisão da SPEC-006).
ALTER TABLE consultas ADD COLUMN abstencao INTEGER;          -- RF14; nula quando houve erro
ALTER TABLE consultas ADD COLUMN projeto_id INTEGER;
ALTER TABLE consultas ADD COLUMN projeto TEXT;               -- o nome na hora da consulta
ALTER TABLE consultas ADD COLUMN conversa_id INTEGER;              -- sem FK: o log não depende da conversa
ALTER TABLE consultas ADD COLUMN pergunta_reescrita TEXT;    -- nula sem histórico
