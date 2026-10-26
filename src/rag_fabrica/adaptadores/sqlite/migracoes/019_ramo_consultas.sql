-- SPEC-044: o ramo que a pergunta nomeia e onde estava o conteúdo (RNF03).
-- As consultas sem ramo, e as anteriores, ficam com estas colunas nulas.
ALTER TABLE consultas ADD COLUMN ramo TEXT;           -- como no GitHub; o inexistente, como na pergunta
ALTER TABLE consultas ADD COLUMN ramo_situacao TEXT;  -- no_ramo, em_outro_ramo, sem_conteudo ou inexistente
