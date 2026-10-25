-- SPEC-032: a revisão dos pesos e a dimensão do embedder da consulta (RNF03).
-- O nome já vinha em `embedder`; com os modelos locais, a revisão fixa o modelo.
ALTER TABLE consultas ADD COLUMN embedder_revisao TEXT;
ALTER TABLE consultas ADD COLUMN embedder_dimensao INTEGER;
