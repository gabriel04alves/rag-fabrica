-- SPEC-039: o modo de resposta e as etapas de cada pergunta (RNF03, RNF09, C4).
-- As consultas anteriores ficam com estas colunas nulas.
ALTER TABLE consultas ADD COLUMN modo TEXT;             -- simples, multiagente ou simples-por-falha
ALTER TABLE consultas ADD COLUMN plano TEXT;            -- JSON do orquestrador, sem repositório
ALTER TABLE consultas ADD COLUMN veredito TEXT;         -- do verificador
ALTER TABLE consultas ADD COLUMN chamadas INTEGER;      -- chamadas ao LLM na pergunta
ALTER TABLE consultas ADD COLUMN instrucoes_hash TEXT;  -- o comportamento fixo que respondeu
ALTER TABLE consultas ADD COLUMN marcas_gerais INTEGER; -- marcas [geral] na resposta (ADR-0026)

-- Uma linha por chamada ao LLM, na ordem: quem, com que modelo, quanto custou.
CREATE TABLE consultas_etapas (
    consulta_id    INTEGER NOT NULL REFERENCES consultas (id) ON DELETE CASCADE,
    ordem          INTEGER NOT NULL,
    papel          TEXT NOT NULL,
    esforco        TEXT,          -- nulo no modo simples
    modelo         TEXT NOT NULL, -- provedor:modelo, ou o modelo do perfil
    situacao       TEXT NOT NULL,
    tokens_entrada INTEGER,
    tokens_saida   INTEGER,
    latencia_ms    INTEGER,       -- nula no modo simples
    trechos        INTEGER NOT NULL DEFAULT 0,
    erro           TEXT,
    PRIMARY KEY (consulta_id, ordem)
);
