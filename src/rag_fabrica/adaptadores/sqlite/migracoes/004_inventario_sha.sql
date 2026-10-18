-- Revisão da SPEC-002: o SHA do ramo padrão medido, para reproduzir a tabela (RNF03).
ALTER TABLE inventario ADD COLUMN sha TEXT;
