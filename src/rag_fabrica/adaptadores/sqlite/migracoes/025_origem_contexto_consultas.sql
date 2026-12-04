-- SPEC-057: a origem da consulta (chat ou avaliação) e o contexto fixo lido.
-- As consultas antigas ficam como chat e sem contexto. O painel de uso lê só as de chat.
ALTER TABLE consultas ADD COLUMN origem TEXT NOT NULL DEFAULT 'chat';
-- Os metadados do mapa e da linha do tempo lidos, no formato de `ativos`, separados dos
-- trechos recuperados (pendência "Mapa no registro da consulta").
ALTER TABLE consultas ADD COLUMN contexto TEXT;
