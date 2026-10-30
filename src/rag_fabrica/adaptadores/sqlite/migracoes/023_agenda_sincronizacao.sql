-- SPEC-015 (RF03): a agenda da sincronização, uma linha só. Começa desligada, a cada 24 h.
-- As datas ficam em UTC, como em `jobs`.
CREATE TABLE agenda_sincronizacao (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    ativa INTEGER NOT NULL DEFAULT 0,
    intervalo_horas INTEGER NOT NULL DEFAULT 24,
    ultima_em TEXT,
    alterada_por TEXT NOT NULL DEFAULT '',
    alterada_em TEXT
);
INSERT INTO agenda_sincronizacao (id) VALUES (1);
