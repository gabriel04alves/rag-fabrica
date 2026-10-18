-- Revisão da SPEC-002: o inventário registra os ramos de cada repositório.
-- Commits e contribuidores passam a vir de todos os ramos (ADR-0017).
ALTER TABLE inventario ADD COLUMN ramos INTEGER NOT NULL DEFAULT 0;
ALTER TABLE inventario ADD COLUMN ramo_padrao TEXT;
ALTER TABLE inventario ADD COLUMN ramo_mais_recente TEXT;
