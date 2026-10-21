-- SPEC-029: o último progresso da ingestão, que o worker grava durante o job.
-- Só etapa e contagens em JSON, nunca texto ingerido (RF18).
ALTER TABLE jobs ADD COLUMN progresso TEXT;
ALTER TABLE jobs ADD COLUMN progresso_em TEXT;
