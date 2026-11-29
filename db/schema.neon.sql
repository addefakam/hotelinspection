-- ============================================================================
--  Hotel Star-Rating Inspection System — Neon-compatible Schema
--  Target: Neon Postgres (serverless)  |  Version: 2.0-neon
--
--  Differences from download/schema.sql (Supabase-flavored original):
--   1. postgis made OPTIONAL — the geography columns fall back to plain
--      double precision (lat/lng) so the schema installs on any Neon project
--      without `CREATE EXTENSION postgis`. If you want geo queries, run
--      `CREATE EXTENSION postgis;` first, then use download/schema.sql.
--   2. Row-Level Security is NOT force-enabled. The original used
--      `FORCE ROW LEVEL SECURITY` + policies scoped to `inspector`/`director`
--      ROLES, which would silently return zero rows to a serverless function
--      connecting as the Neon owner. Auth is enforced in the API layer instead.
--   3. pgcrypto is required (gen_random_uuid). Neon has it pre-installed.
--
--  Run with:
--    psql "$DATABASE_URL" -f db/schema.neon.sql
--    psql "$DATABASE_URL" -f db/seed.neon.sql
-- ============================================================================

CREATE EXTENSION IF NOT EXISTS "pgcrypto";   -- gen_random_uuid()

-- Detect postgis; if absent, we use plain numeric lat/lng columns.
DO $$ BEGIN
  CREATE EXTENSION IF NOT EXISTS "postgis";
EXCEPTION WHEN feature_not_supported OR insufficient_privilege OR undefined_file THEN
  NULL;
END $$;

DO $$ BEGIN
  CREATE TYPE user_role          AS ENUM ('admin','director','senior_inspector','inspector','viewer');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN
  CREATE TYPE hotel_status       AS ENUM ('active','suspended','closed','delisted');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN
  CREATE TYPE criteria_set_status AS ENUM ('draft','active','retired');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN
  CREATE TYPE item_kind          AS ENUM ('yes_no','na');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN
  CREATE TYPE inspection_status  AS ENUM ('draft','submitted','under_review','approved','rejected','certified','revoked');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN
  CREATE TYPE item_result        AS ENUM ('yes','no','na');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;
DO $$ BEGIN
  CREATE TYPE finding_type       AS ENUM ('strength','correction');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;

CREATE TABLE IF NOT EXISTS users (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  email           text NOT NULL UNIQUE,
  full_name       text NOT NULL,
  phone           text,
  role            user_role NOT NULL DEFAULT 'inspector',
  region          text,
  is_active       boolean NOT NULL DEFAULT true,
  password_hash   text,
  last_login_at   timestamptz,
  created_at      timestamptz NOT NULL DEFAULT now(),
  updated_at      timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS hotels (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name            text NOT NULL,
  brand_name      text,
  owner_name      text NOT NULL,
  owner_nationality text,
  star_applied    smallint NOT NULL CHECK (star_applied IN (1,2)),
  license_no      text UNIQUE,
  address_line    text,
  city            text NOT NULL,
  woreda          text,
  region          text,
  phone           text,
  fax             text,
  email           text,
  website         text,
  -- geo stored as plain lat/lng (Neon-safe, no postgis needed)
  geo_lat         double precision,
  geo_lng         double precision,
  year_started    smallint,
  room_inventory  jsonb,
  staff_count     jsonb,
  status          hotel_status NOT NULL DEFAULT 'active',
  created_at      timestamptz NOT NULL DEFAULT now(),
  updated_at      timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_hotels_region ON hotels(region);
CREATE INDEX IF NOT EXISTS idx_hotels_city   ON hotels(city);
CREATE INDEX IF NOT EXISTS idx_hotels_status ON hotels(status);

CREATE TABLE IF NOT EXISTS criteria_sets (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  version         text NOT NULL UNIQUE,
  effective_date  date NOT NULL,
  status          criteria_set_status NOT NULL DEFAULT 'draft',
  notes           text,
  created_at      timestamptz NOT NULL DEFAULT now(),
  updated_at      timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS sections (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  criteria_set_id uuid NOT NULL REFERENCES criteria_sets(id) ON DELETE CASCADE,
  code            text NOT NULL,
  name_or         text NOT NULL,
  name_am         text,
  name_en         text,
  display_order   smallint NOT NULL,
  UNIQUE (criteria_set_id, code)
);

CREATE TABLE IF NOT EXISTS criteria (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  criteria_set_id uuid NOT NULL REFERENCES criteria_sets(id) ON DELETE CASCADE,
  section_id      uuid NOT NULL REFERENCES sections(id) ON DELETE CASCADE,
  global_no       smallint NOT NULL,
  item_no_in_section smallint NOT NULL,
  text_or         text NOT NULL,
  text_am         text,
  text_en         text,
  mandatory       boolean NOT NULL DEFAULT false,
  weight          smallint NOT NULL DEFAULT 1 CHECK (weight >= 0),
  kind            item_kind NOT NULL DEFAULT 'yes_no',
  UNIQUE (criteria_set_id, global_no)
);
CREATE INDEX IF NOT EXISTS idx_criteria_set    ON criteria(criteria_set_id);
CREATE INDEX IF NOT EXISTS idx_criteria_section ON criteria(section_id);

CREATE TABLE IF NOT EXISTS star_thresholds (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  criteria_set_id uuid NOT NULL REFERENCES criteria_sets(id) ON DELETE CASCADE,
  star_level      smallint NOT NULL CHECK (star_level IN (1,2)),
  min_score       numeric(5,2) NOT NULL,
  requires_all_mandatory boolean NOT NULL DEFAULT true,
  UNIQUE (criteria_set_id, star_level)
);

CREATE TABLE IF NOT EXISTS inspections (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  hotel_id        uuid NOT NULL REFERENCES hotels(id),
  inspector_id    uuid NOT NULL REFERENCES users(id),
  criteria_set_id uuid NOT NULL REFERENCES criteria_sets(id),
  status          inspection_status NOT NULL DEFAULT 'draft',
  started_at      timestamptz NOT NULL DEFAULT now(),
  submitted_at    timestamptz,
  reviewed_at     timestamptz,
  certified_at    timestamptz,
  revoked_at      timestamptz,
  inspection_date date NOT NULL,
  inspection_time time,
  geo_lat         double precision,
  geo_lng         double precision,
  device_id       text,
  mandatory_passed boolean,
  weighted_score   numeric(5,2),
  recommended_star smallint CHECK (recommended_star IN (1,2) OR recommended_star IS NULL),
  final_star       smallint CHECK (final_star IN (1,2) OR final_star IS NULL),
  hotel_snapshot   jsonb,
  created_at      timestamptz NOT NULL DEFAULT now(),
  updated_at      timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_inspections_hotel   ON inspections(hotel_id);
CREATE INDEX IF NOT EXISTS idx_inspections_status  ON inspections(status);
CREATE INDEX IF NOT EXISTS idx_inspections_date    ON inspections(inspection_date DESC);

CREATE TABLE IF NOT EXISTS inspection_items (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  inspection_id   uuid NOT NULL REFERENCES inspections(id) ON DELETE CASCADE,
  criterion_id    uuid NOT NULL REFERENCES criteria(id),
  result          item_result,
  note            text,
  photo_urls      text[],
  geo_lat         double precision,
  geo_lng         double precision,
  captured_at     timestamptz NOT NULL DEFAULT now(),
  device_id       text,
  created_at      timestamptz NOT NULL DEFAULT now(),
  UNIQUE (inspection_id, criterion_id)
);
CREATE INDEX IF NOT EXISTS idx_items_inspection ON inspection_items(inspection_id);
CREATE INDEX IF NOT EXISTS idx_items_criterion  ON inspection_items(criterion_id);

CREATE TABLE IF NOT EXISTS findings (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  inspection_id   uuid NOT NULL REFERENCES inspections(id) ON DELETE CASCADE,
  type            finding_type NOT NULL,
  text_or         text,
  text_am         text,
  text_en         text,
  created_at      timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS approvals (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  inspection_id   uuid NOT NULL REFERENCES inspections(id) ON DELETE CASCADE,
  role            user_role NOT NULL,
  user_id         uuid NOT NULL REFERENCES users(id),
  decision        text NOT NULL CHECK (decision IN ('approve','reject','request_changes')),
  comment         text,
  signature_hash  text NOT NULL,
  decided_at      timestamptz NOT NULL DEFAULT now(),
  UNIQUE (inspection_id, role, user_id)
);

CREATE TABLE IF NOT EXISTS certificates (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  inspection_id   uuid NOT NULL REFERENCES inspections(id),
  hotel_id        uuid NOT NULL REFERENCES hotels(id),
  star_granted    smallint NOT NULL CHECK (star_granted IN (1,2)),
  certificate_no  text NOT NULL UNIQUE,
  issued_at       timestamptz NOT NULL DEFAULT now(),
  valid_until     date NOT NULL,
  revoked_at      timestamptz,
  revoke_reason   text
);
CREATE INDEX IF NOT EXISTS idx_certs_hotel ON certificates(hotel_id);

CREATE TABLE IF NOT EXISTS audit_log (
  id              bigserial PRIMARY KEY,
  entity          text NOT NULL,
  entity_id       uuid,
  action          text NOT NULL,
  actor_id        uuid REFERENCES users(id),
  diff            jsonb,
  at              timestamptz NOT NULL DEFAULT now()
);

CREATE OR REPLACE FUNCTION trg_set_updated_at() RETURNS trigger AS $$
BEGIN NEW.updated_at := now(); RETURN NEW; END;
$$ LANGUAGE plpgsql;

DO $$ BEGIN
  CREATE TRIGGER users_updated_at      BEFORE UPDATE ON users      FOR EACH ROW EXECUTE FUNCTION trg_set_updated_at();
  CREATE TRIGGER hotels_updated_at     BEFORE UPDATE ON hotels     FOR EACH ROW EXECUTE FUNCTION trg_set_updated_at();
  CREATE TRIGGER criteria_sets_updated_at BEFORE UPDATE ON criteria_sets FOR EACH ROW EXECUTE FUNCTION trg_set_updated_at();
  CREATE TRIGGER inspections_updated_at BEFORE UPDATE ON inspections FOR EACH ROW EXECUTE FUNCTION trg_set_updated_at();
EXCEPTION WHEN duplicate_object THEN NULL;
END $$;

-- Scoring function (unchanged): pure function of items -> (score, star)
CREATE OR REPLACE FUNCTION compute_inspection_score(p_inspection uuid)
RETURNS TABLE(mandatory_passed boolean, weighted_score numeric, recommended_star smallint)
LANGUAGE plpgsql AS $$
DECLARE v_set uuid; v_score numeric; v_mand boolean; v_rec smallint;
BEGIN
  SELECT criteria_set_id INTO v_set FROM inspections WHERE id = p_inspection;
  SELECT NOT EXISTS (
    SELECT 1 FROM inspection_items ii
    JOIN criteria c ON c.id = ii.criterion_id
    WHERE ii.inspection_id = p_inspection AND c.mandatory = true AND ii.result = 'no'
  ) INTO v_mand;
  SELECT COALESCE(
    SUM(CASE WHEN ii.result='yes' THEN c.weight ELSE 0 END)::numeric
    / NULLIF(SUM(CASE WHEN ii.result IN ('yes','no') THEN c.weight ELSE 0 END),0) * 100, 0
  ) INTO v_score
  FROM inspection_items ii JOIN criteria c ON c.id = ii.criterion_id
  WHERE ii.inspection_id = p_inspection;
  SELECT MAX(t.star_level) INTO v_rec
  FROM star_thresholds t
  WHERE t.criteria_set_id = v_set AND v_score >= t.min_score
    AND (t.requires_all_mandatory = false OR v_mand = true);
  RETURN QUERY SELECT v_mand, ROUND(v_score,2), v_rec;
END;
$$;

-- NOTE: Row-Level Security intentionally NOT enabled on Neon.
-- Authorization is enforced in the /api serverless functions.
