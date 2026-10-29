-- SPEC-026 (ADR-0028): o mapa papel -> cadeia `provedor:modelo` na versão do perfil,
-- em JSON. As versões anteriores ficam sem mapa e usam o modelo do perfil. Os
-- gatilhos da migração 008 continuam recusando UPDATE e DELETE.
ALTER TABLE perfis ADD COLUMN modelos TEXT;
