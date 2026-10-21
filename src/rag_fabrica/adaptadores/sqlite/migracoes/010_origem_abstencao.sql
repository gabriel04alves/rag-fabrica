-- Revisão da SPEC-007: de qual via veio a abstenção (RF14).
ALTER TABLE consultas ADD COLUMN origem_abstencao TEXT;  -- limiar, modelo ou nula
