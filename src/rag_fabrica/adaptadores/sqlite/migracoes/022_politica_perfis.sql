-- SPEC-017 (RF10): a política de resposta na versão do perfil. As versões anteriores ficam
-- com a política vazia. Os gatilhos da migração 008 continuam recusando UPDATE e DELETE.
ALTER TABLE perfis ADD COLUMN politica TEXT NOT NULL DEFAULT '';
