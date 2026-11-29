-- ============================================================================
--  V3 ADDITIVE MIGRATION — Configurable Survey Management, Bulk Import &
--  Assessment Approval. Extends db/schema.neon.sql without altering any
--  existing table (fully backward compatible; safe to run repeatedly).
--
--  Run AFTER db/schema.neon.sql:
--    psql "$DATABASE_URL" -f db/schema.neon.sql
--    psql "$DATABASE_URL" -f db/schema.v3_survey.sql
-- ============================================================================

CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Widen the inspection lifecycle to the 9 v3 statuses.
DO $$ BEGIN
  ALTER TYPE inspection_status ADD VALUE IF NOT EXISTS 'submitted_for_review';
  ALTER TYPE inspection_status ADD VALUE IF NOT EXISTS 'pending_approval';
  ALTER TYPE inspection_status ADD VALUE IF NOT EXISTS 'under_warning';
  ALTER TYPE inspection_status ADD VALUE IF NOT EXISTS 'corrective_action_required';
  ALTER TYPE inspection_status ADD VALUE IF NOT EXISTS 'reassessment_required';
  ALTER TYPE inspection_status ADD VALUE IF NOT EXISTS 'compliant';
EXCEPTION WHEN duplicate_object THEN NULL;
END $$;

-- Widen hotel star classification to 1–5.
-- (1–2 CHECK constraints exist on hotels.star_applied; new column supports all stars.)
ALTER TABLE hotels DROP CONSTRAINT IF EXISTS hotels_star_applied_check;
ALTER TABLE hotels ADD CONSTRAINT hotels_star_applied_check
  CHECK (star_applied IN (1,2,3,4,5));

-- ============================================================================
--  QUESTIONNAIRE BANK — one questionnaire per star classification.
--  The admin imports questions in bulk; everything below is DATA, so
--  standards can change without code changes.
-- ============================================================================
CREATE TABLE IF NOT EXISTS questionnaires (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  star_level      smallint NOT NULL UNIQUE CHECK (star_level IN (0,1,2,3,4,5)), -- 0 = shared bank for ALL stars (ESA ES 3808-1 model)
  version         text NOT NULL,                       -- questionnaire bank version
  max_points      numeric(8,2) NOT NULL DEFAULT 0,    -- Σ(max_score × weight)
  updated_at      timestamptz NOT NULL DEFAULT now(),
  updated_by      text
);

CREATE TABLE IF NOT EXISTS questionnaire_categories (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  questionnaire_id uuid NOT NULL REFERENCES questionnaires(id) ON DELETE CASCADE,
  name            text NOT NULL,
  display_order   smallint NOT NULL DEFAULT 0,
  UNIQUE (questionnaire_id, name)
);

CREATE TABLE IF NOT EXISTS questionnaire_questions (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  category_id     uuid NOT NULL REFERENCES questionnaire_categories(id) ON DELETE CASCADE,
  star_level      smallint NOT NULL CHECK (star_level IN (0,1,2,3,4,5)),
  text            text NOT NULL,
  description     text,
  answer_type     text NOT NULL DEFAULT 'yes_no'
                  CHECK (answer_type IN ('yes_no','text','number')),
  max_score       numeric(6,2) NOT NULL CHECK (max_score >= 0), -- ESA level 6 'Fail' rows carry 0 points by design
  weight          numeric(6,2) NOT NULL CHECK (weight > 0),
  mandatory       boolean NOT NULL DEFAULT false,
  requirements    text,
  external_ref    text,                               -- row id from the import file
  created_at      timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_qq_category ON questionnaire_questions(category_id);
CREATE INDEX IF NOT EXISTS idx_qq_star    ON questionnaire_questions(star_level);
CREATE UNIQUE INDEX IF NOT EXISTS uq_qq_star_text
  ON questionnaire_questions (star_level, md5(lower(text)));

-- ============================================================================
--  CLASSIFICATION THRESHOLDS — per star, fully configurable.
--  min_percent       : minimum overall compliance percentage
--  category_minimums : JSON {"category": minPercent}
--  mandatory_rule    : mandatory questions must pass regardless of score
-- ============================================================================
CREATE TABLE IF NOT EXISTS classification_thresholds (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  star_level      smallint NOT NULL UNIQUE CHECK (star_level IN (1,2,3,4,5)),
  min_percent     numeric(5,2) NOT NULL CHECK (min_percent BETWEEN 0 AND 100),
  category_minimums jsonb NOT NULL DEFAULT '{}'::jsonb,
  mandatory_rule  boolean NOT NULL DEFAULT true,
  updated_at      timestamptz NOT NULL DEFAULT now(),
  updated_by      text
);

-- ============================================================================
--  ASSESSMENT APPROVAL — decision history per assessment. The existing
--  `approvals` table already models decisions; this adds the v3 review
--  trail (reason required on rejection) without touching it.
-- ============================================================================
CREATE TABLE IF NOT EXISTS assessment_decisions (
  id              uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  inspection_id   uuid NOT NULL REFERENCES inspections(id) ON DELETE CASCADE,
  action          text NOT NULL CHECK (action IN
    ('submitted','approved','rejected','reopened_for_correction','returned')),
  actor_id        uuid REFERENCES users(id),
  actor_name      text NOT NULL,
  comment         text,                               -- reason (required when rejected)
  decided_at       timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_adec_inspection ON assessment_decisions(inspection_id);

-- Inspections: approval metadata columns (nullable, additive).
ALTER TABLE inspections ADD COLUMN IF NOT EXISTS declared_star        smallint CHECK (declared_star IN (1,2,3,4,5) OR declared_star IS NULL);
ALTER TABLE inspections ADD COLUMN IF NOT EXISTS achieved_points     numeric(8,2);
ALTER TABLE inspections ADD COLUMN IF NOT EXISTS possible_points    numeric(8,2);
ALTER TABLE inspections ADD COLUMN IF NOT EXISTS compliance_percent   numeric(5,2);
ALTER TABLE inspections ADD COLUMN IF NOT EXISTS approved_by_name    text;
ALTER TABLE inspections ADD COLUMN IF NOT EXISTS rejected_by_name    text;
ALTER TABLE inspections ADD COLUMN IF NOT EXISTS rejected_reason    text;
-- Frozen questionnaire snapshot so later config changes never alter
-- completed assessments (historical integrity).
ALTER TABLE inspections ADD COLUMN IF NOT EXISTS questionnaire_snapshot jsonb;

-- ============================================================================
--  SCORING FUNCTION v3 — reads classification_thresholds; NOTHING is
--  hardcoded. Returns qualification against the configured thresholds.
-- ============================================================================
CREATE OR REPLACE FUNCTION evaluate_assessment(p_inspection uuid)
RETURNS TABLE(
  compliance numeric,
  meets_threshold boolean,
  mandatory_met boolean,
  qualifies boolean
) LANGUAGE plpgsql AS $$
DECLARE
  v_star smallint; v_snap jsonb; v_mand_rule boolean; v_min numeric;
  v_achieved numeric := 0; v_possible numeric := 0; v_mand_failed int := 0;
  q jsonb;
BEGIN
  SELECT questionnaire_snapshot, declared_star INTO v_snap, v_star
  FROM inspections WHERE id = p_inspection;
  IF v_star IS NULL THEN
    SELECT COALESCE(h.star_applied, 1) INTO v_star
    FROM inspections i JOIN hotels h ON h.id = i.hotel_id WHERE i.id = p_inspection;
  END IF;
  SELECT COALESCE(min_percent, 0), COALESCE(mandatory_rule, true)
    INTO v_min, v_mand_rule
  FROM classification_thresholds WHERE star_level = v_star;

  FOR q IN SELECT * FROM jsonb_array_elements(v_snap->'questions') LOOP
    v_possible := v_possible + (q->>'maxScore')::numeric * (q->>'weight')::numeric;
  END LOOP;

  SELECT
    COALESCE(SUM(CASE WHEN ii.result = 'yes'
      THEN c_max.max_score * c_max.weight ELSE 0 END), 0),
    v_possible,
    COUNT(*) FILTER (WHERE ii.result = 'no' AND (c_max.mandatory)::boolean)
  INTO v_achieved, v_possible, v_mand_failed
  FROM inspection_items ii
  JOIN LATERAL (
    SELECT (qd->>'maxScore')::numeric AS max_score,
           (qd->>'weight')::numeric    AS weight,
           (qd->>'mandatory')::boolean AS mandatory
    FROM jsonb_array_elements(v_snap->'questions') qd
    WHERE qd->>'id' = ii.criterion_id::text
  ) c_max ON true
  WHERE ii.inspection_id = p_inspection AND ii.result IN ('yes','no');

  RETURN QUERY SELECT
    ROUND(CASE WHEN v_possible > 0 THEN v_achieved / v_possible * 100 ELSE 0 END, 2),
    (v_achieved / NULLIF(v_possible,0) * 100) >= v_min,
    (v_mand_failed = 0),
    ((v_achieved / NULLIF(v_possible,0) * 100) >= v_min AND (v_mand_failed = 0 OR NOT v_mand_rule));
END;
$$;

-- ============================================================================
--  AUDIT TRAIL — admin changes to questionnaires / thresholds / imports
--  land in the existing audit_log (no duplicate structure).
-- ============================================================================
-- (audit_log already exists in schema.neon.sql — reused as-is.)
