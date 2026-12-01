-- ============================================================================
--  app_kv — generic key-value store for front-end data sync across devices
--
--  Run AFTER schema.neon.sql:
--    psql "$DATABASE_URL" -f db/schema.neon.sql
--    psql "$DATABASE_URL" -f db/schema.app_kv.sql
--
--  The front-end stores hotels, inspections, users, and criteria overrides
--  in this table as JSON blobs. localStorage remains the per-device cache;
--  app_kv is the shared source of truth when the DB is reachable.
-- ============================================================================

CREATE TABLE IF NOT EXISTS app_kv (
  key         text PRIMARY KEY,
  value       jsonb NOT NULL,
  updated_at  timestamptz NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_app_kv_updated ON app_kv(updated_at DESC);

-- Helpful view for admin debugging
CREATE OR REPLACE VIEW app_kv_summary AS
SELECT key, jsonb_array_length(value) AS item_count, updated_at
FROM app_kv
WHERE jsonb_typeof(value) = 'array'
ORDER BY key;
