-- ============================================================================
--  Hotel Star-Rating Inspection System — PostgreSQL Schema
--  Target: Vercel Postgres (Neon) / any PostgreSQL 14+
--  Version: 2.0  (criteria dataset corrected & expanded from Tài liệu-0.docx)
--
--  Design notes
--  ------------
--  * Criteria are DATA, not code. They live in `criteria_set` + `criterion` so
--    the Directorate can fix the numbering, add criteria, or change weights
--    without a code release. Each Inspection references a frozen criteria_set
--    version, so historical ratings remain computable forever.
--  * An Inspection is immutable once `status = approved`. Edits happen via a
--    new amendment inspection. This is what gives the rating legal defensibility.
--  * Every answer (inspection_item) carries GPS + timestamp + device for
--    anti-fraud auditability.
--  * Row-Level Security enforces least-privilege per role on the API layer.
-- ============================================================================

-- ----------------------------------------------------------------------------
-- Extensions
-- ----------------------------------------------------------------------------
CREATE EXTENSION IF NOT EXISTS "pgcrypto";   -- gen_random_uuid()
CREATE EXTENSION IF NOT EXISTS "postgis"    -- optional, for geo queries
    WITH SCHEMA public;

-- ----------------------------------------------------------------------------
-- Enums
-- ----------------------------------------------------------------------------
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

-- ----------------------------------------------------------------------------
-- audit_meta: shared created_at/updated_at helper
-- ----------------------------------------------------------------------------
-- (used implicitly via triggers below)

-- ----------------------------------------------------------------------------
-- Tables: users & auth
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  email           text NOT NULL UNIQUE,
  full_name       text NOT NULL,
  phone           text,
  role            user_role NOT NULL DEFAULT 'inspector',
  region          text,                      -- e.g. "Oromia", "Addis Ababa"
  is_active       boolean NOT NULL DEFAULT true,
  password_hash   text,                      -- only for email/pwd; Keycloak otherwise
  last_login_at   timestamptz,
  created_at      timestamptz NOT NULL DEFAULT now(),
  updated_at      timestamptz NOT NULL DEFAULT now()
);

-- ----------------------------------------------------------------------------
-- Hotels (master registry)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS hotels (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name            text NOT NULL,
  brand_name      text,                      -- international brand if any
  owner_name      text NOT NULL,
  owner_nationality text,                    -- Ethiopian / foreign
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
  geo             geography(Point,4326),     -- GPS
  year_started    smallint,
  room_inventory  jsonb,                     -- {single:10,double:20,suite:2,presidential:1}
  staff_count     jsonb,                     -- {permanent:30,temporary:5,key:8,support:10}
  status          hotel_status NOT NULL DEFAULT 'active',
  created_at      timestamptz NOT NULL DEFAULT now(),
  updated_at      timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_hotels_region ON hotels(region);
CREATE INDEX IF NOT EXISTS idx_hotels_city   ON hotels(city);
CREATE INDEX IF NOT EXISTS idx_hotels_status ON hotels(status);

-- ----------------------------------------------------------------------------
-- Criteria sets (versioned rules)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS criteria_sets (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  version         text NOT NULL UNIQUE,      -- "2.0", "2.1"...
  effective_date  date NOT NULL,
  status          criteria_set_status NOT NULL DEFAULT 'draft',
  notes           text,
  created_at      timestamptz NOT NULL DEFAULT now(),
  updated_at      timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS sections (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  criteria_set_id uuid NOT NULL REFERENCES criteria_sets(id) ON DELETE CASCADE,
  code            text NOT NULL,             -- "1.1","4.2","14"...
  name_or         text NOT NULL,             -- Afaan Oromoo
  name_am         text,                      -- Amharic
  name_en         text,                      -- English
  display_order   smallint NOT NULL,
  UNIQUE (criteria_set_id, code)
);

CREATE TABLE IF NOT EXISTS criteria (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  criteria_set_id uuid NOT NULL REFERENCES criteria_sets(id) ON DELETE CASCADE,
  section_id      uuid NOT NULL REFERENCES sections(id) ON DELETE CASCADE,
  global_no       smallint NOT NULL,         -- 1..187
  item_no_in_section smallint NOT NULL,
  text_or         text NOT NULL,             -- Afaan Oromoo
  text_am         text,                      -- Amharic (per-item, optional)
  text_en         text,                      -- English
  mandatory       boolean NOT NULL DEFAULT false,
  weight          smallint NOT NULL DEFAULT 1 CHECK (weight >= 0),
  kind            item_kind NOT NULL DEFAULT 'yes_no',
  UNIQUE (criteria_set_id, global_no)
);
CREATE INDEX IF NOT EXISTS idx_criteria_set    ON criteria(criteria_set_id);
CREATE INDEX IF NOT EXISTS idx_criteria_section ON criteria(section_id);

-- ----------------------------------------------------------------------------
-- Scoring thresholds (per criteria_set, per star level)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS star_thresholds (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  criteria_set_id uuid NOT NULL REFERENCES criteria_sets(id) ON DELETE CASCADE,
  star_level      smallint NOT NULL CHECK (star_level IN (1,2)),
  min_score       numeric(5,2) NOT NULL,     -- e.g. 60.00, 75.00
  requires_all_mandatory boolean NOT NULL DEFAULT true,
  UNIQUE (criteria_set_id, star_level)
);

-- ----------------------------------------------------------------------------
-- Inspections (one per hotel visit)
-- ----------------------------------------------------------------------------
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
  inspection_time time,                      -- "Sa'aatti" from the form
  geo             geography(Point,4326),     -- inspector's GPS at submission
  device_id       text,                      -- anti-fraud

  -- computed at submit/approve time
  mandatory_passed boolean,
  weighted_score   numeric(5,2),             -- 0..100
  recommended_star smallint CHECK (recommended_star IN (1,2) OR recommended_star IS NULL),
  final_star       smallint CHECK (final_star IN (1,2) OR final_star IS NULL),

  -- hotel snapshot at inspection time (so historical record is stable)
  hotel_snapshot   jsonb,

  created_at      timestamptz NOT NULL DEFAULT now(),
  updated_at      timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_inspections_hotel   ON inspections(hotel_id);
CREATE INDEX IF NOT EXISTS idx_inspections_status  ON inspections(status);
CREATE INDEX IF NOT EXISTS idx_inspections_date    ON inspections(inspection_date DESC);

-- ----------------------------------------------------------------------------
-- Inspection items (one row per criterion answered)
--   Append-only after inspection status = submitted.
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS inspection_items (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  inspection_id   uuid NOT NULL REFERENCES inspections(id) ON DELETE CASCADE,
  criterion_id    uuid NOT NULL REFERENCES criteria(id),
  result          item_result,               -- yes/no/na (null = unanswered)
  note            text,
  photo_urls      text[],                    -- evidence photos
  geo             geography(Point,4326),
  captured_at     timestamptz NOT NULL DEFAULT now(),
  device_id       text,
  created_at      timestamptz NOT NULL DEFAULT now(),
  UNIQUE (inspection_id, criterion_id)
);
CREATE INDEX IF NOT EXISTS idx_items_inspection ON inspection_items(inspection_id);
CREATE INDEX IF NOT EXISTS idx_items_criterion  ON inspection_items(criterion_id);

-- ----------------------------------------------------------------------------
-- Free-text findings (strengths / corrections) — sections 20 & 21 of the form
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS findings (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  inspection_id   uuid NOT NULL REFERENCES inspections(id) ON DELETE CASCADE,
  type            finding_type NOT NULL,     -- strength | correction
  text_or         text,
  text_am         text,
  text_en         text,
  created_at      timestamptz NOT NULL DEFAULT now()
);

-- ----------------------------------------------------------------------------
-- Approvals / sign-off chain (inspectors + director)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS approvals (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  inspection_id   uuid NOT NULL REFERENCES inspections(id) ON DELETE CASCADE,
  role            user_role NOT NULL,
  user_id         uuid NOT NULL REFERENCES users(id),
  decision        text NOT NULL CHECK (decision IN ('approve','reject','request_changes')),
  comment         text,
  signature_hash  text NOT NULL,             -- cryptographic signature
  decided_at      timestamptz NOT NULL DEFAULT now(),
  UNIQUE (inspection_id, role, user_id)
);

-- ----------------------------------------------------------------------------
-- Certificates (issued after approval)
-- ----------------------------------------------------------------------------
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

-- ----------------------------------------------------------------------------
-- Audit log (append-only, every state change)
-- ----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS audit_log (
  id              bigserial PRIMARY KEY,
  entity          text NOT NULL,             -- 'inspection','hotel','criteria'...
  entity_id       uuid,
  action          text NOT NULL,             -- 'create','submit','approve'...
  actor_id        uuid REFERENCES users(id),
  diff            jsonb,                     -- before/after
  at              timestamptz NOT NULL DEFAULT now()
);

-- ----------------------------------------------------------------------------
-- updated_at trigger
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION trg_set_updated_at() RETURNS trigger AS $$
BEGIN
  NEW.updated_at := now();
  RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DO $$ BEGIN
  CREATE TRIGGER users_updated_at      BEFORE UPDATE ON users      FOR EACH ROW EXECUTE FUNCTION trg_set_updated_at();
  CREATE TRIGGER hotels_updated_at     BEFORE UPDATE ON hotels     FOR EACH ROW EXECUTE FUNCTION trg_set_updated_at();
  CREATE TRIGGER criteria_sets_updated_at BEFORE UPDATE ON criteria_sets FOR EACH ROW EXECUTE FUNCTION trg_set_updated_at();
  CREATE TRIGGER inspections_updated_at BEFORE UPDATE ON inspections FOR EACH ROW EXECUTE FUNCTION trg_set_updated_at();
EXCEPTION WHEN duplicate_object THEN NULL;
END $$;

-- ----------------------------------------------------------------------------
-- Scoring function: recompute an inspection's score & recommendation
--   Pure function of (criteria_set_version, inspection_items) -> (score, star)
-- ----------------------------------------------------------------------------
CREATE OR REPLACE FUNCTION compute_inspection_score(p_inspection uuid)
RETURNS TABLE(mandatory_passed boolean, weighted_score numeric, recommended_star smallint)
LANGUAGE plpgsql AS $$
DECLARE
  v_set uuid;
  v_score numeric;
  v_mand boolean;
  v_rec  smallint;
BEGIN
  SELECT criteria_set_id INTO v_set FROM inspections WHERE id = p_inspection;

  -- mandatory gate: any mandatory item = 'no' -> fail
  SELECT NOT EXISTS (
    SELECT 1 FROM inspection_items ii
    JOIN criteria c ON c.id = ii.criterion_id
    WHERE ii.inspection_id = p_inspection
      AND c.mandatory = true
      AND ii.result = 'no'
  ) INTO v_mand;

  -- weighted score: sum(yes weight) / sum(yes+no weight) * 100
  SELECT COALESCE(
    SUM(CASE WHEN ii.result='yes' THEN c.weight ELSE 0 END)::numeric
    / NULLIF(SUM(CASE WHEN ii.result IN ('yes','no') THEN c.weight ELSE 0 END),0)
    * 100, 0
  )
  INTO v_score
  FROM inspection_items ii
  JOIN criteria c ON c.id = ii.criterion_id
  WHERE ii.inspection_id = p_inspection;

  -- recommended star (highest threshold met)
  SELECT MAX(t.star_level) INTO v_rec
  FROM star_thresholds t
  WHERE t.criteria_set_id = v_set
    AND v_score >= t.min_score
    AND (t.requires_all_mandatory = false OR v_mand = true);

  RETURN QUERY SELECT v_mand, ROUND(v_score,2), v_rec;
END;
$$;

-- ----------------------------------------------------------------------------
-- Row-Level Security (enable per-role policies)
--   Application connects as a role with these policies applied.
-- ----------------------------------------------------------------------------
ALTER TABLE inspections ENABLE ROW LEVEL SECURITY;
ALTER TABLE inspection_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE hotels ENABLE ROW LEVEL SECURITY;

-- Inspectors see only their own inspections; directors/admins see all.
CREATE POLICY inspections_isp ON inspections
  FOR ALL TO inspector
  USING (inspector_id = current_setting('app.user_id')::uuid);

CREATE POLICY inspections_dir ON inspections
  FOR ALL TO director
  USING (true);

-- (Admins bypass RLS)
ALTER TABLE inspections FORCE ROW LEVEL SECURITY;

-- ============================================================================
-- Seed: active criteria set v2.0 (24 sections, 187 criteria)
--   Run AFTER this schema; the seed is generated from criteria_corrected.json
--   by scripts/seed_sql.py -> download/seed_v2.sql
-- ============================================================================
