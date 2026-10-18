-- SPEC-005: um repositório pausado não é sincronizado nem reindexado pelo worker.
ALTER TABLE repositorios ADD COLUMN pausado INTEGER NOT NULL DEFAULT 0;
