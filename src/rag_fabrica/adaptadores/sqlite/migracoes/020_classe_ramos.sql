-- SPEC-043 (ADR-0027): a classe de cada ramo e se ele entrou no índice.
-- A lista segue com todos os ramos do remoto. Os ramos registrados antes
-- ficam sem classe e no índice, que era a regra do ADR-0017.
ALTER TABLE repositorios_ramos ADD COLUMN classe TEXT;  -- principal, integracao ou em_andamento
ALTER TABLE repositorios_ramos ADD COLUMN no_indice INTEGER NOT NULL DEFAULT 1;
