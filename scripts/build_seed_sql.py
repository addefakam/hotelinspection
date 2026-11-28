#!/usr/bin/env python3
"""Generate seed_v2.sql from criteria_corrected.json — inserts the active
criteria set v2.0 (24 sections, 187 criteria) + star thresholds + a demo
admin user + a demo hotel. Idempotent (uses ON CONFLICT)."""
import json

DATA = json.load(open("/home/z/my-project/scripts/criteria_corrected.json", encoding="utf-8"))

def q(s):
    if s is None: return "NULL"
    return "'" + str(s).replace("'", "''") + "'"

out = []
out.append("-- ============================================================================")
out.append("--  SEED: criteria set v2.0 — 24 sections, 187 criteria (54 mandatory)")
out.append("--  Generated from criteria_corrected.json")
out.append("--  Idempotent: safe to re-run. Run AFTER schema.sql.")
out.append("-- ============================================================================")
out.append("BEGIN;")
out.append("")

# --- criteria set ---
out.append("INSERT INTO criteria_sets (id, version, effective_date, status, notes)")
out.append("VALUES (gen_random_uuid(), '2.0', '2025-01-01', 'active',")
out.append("        'Corrected dataset: deduped items, closed section-14 gap, bilingual OR/EN, weights added.')")
out.append("ON CONFLICT (version) DO UPDATE SET status='active', notes=EXCLUDED.notes;")
# capture its id
out.append("")
out.append("DO $$ DECLARE v_set uuid;")
out.append("BEGIN")
out.append("  SELECT id INTO v_set FROM criteria_sets WHERE version='2.0';")

# --- sections (build a code->uuid map via a CTE pattern) ---
out.append("")
out.append("  -- sections --------------------------------------------------------------")
for i, s in enumerate(DATA["sections"]):
    out.append(f"  INSERT INTO sections (id, criteria_set_id, code, name_or, name_am, name_en, display_order)")
    out.append(f"  VALUES (gen_random_uuid(), v_set, {q(s['code'])}, {q(s['name_or'])}, {q(s['name_am'])}, {q(s['name_en'])}, {i+1})")
    out.append(f"  ON CONFLICT (criteria_set_id, code) DO NOTHING;")

# --- criteria (join to section by code) ---
out.append("")
out.append("  -- criteria --------------------------------------------------------------")
for c in DATA["criteria"]:
    out.append(f"  INSERT INTO criteria (id, criteria_set_id, section_id, global_no, item_no_in_section, text_or, text_am, text_en, mandatory, weight, kind)")
    out.append(f"  SELECT gen_random_uuid(), v_set, s.id, {c['global_no']}, {c['item_no_in_section']},")
    out.append(f"         {q(c['text_or'])}, {q(c.get('text_am'))}, {q(c['text_en'])},")
    out.append(f"         {'true' if c['mandatory'] else 'false'}, {c['weight']}, 'yes_no'")
    out.append(f"  FROM sections s WHERE s.criteria_set_id=v_set AND s.code={q(c['section_code'])}")
    out.append(f"  ON CONFLICT (criteria_set_id, global_no) DO NOTHING;")

# --- star thresholds ---
out.append("")
out.append("  -- star thresholds -------------------------------------------------------")
out.append("  INSERT INTO star_thresholds (id, criteria_set_id, star_level, min_score, requires_all_mandatory)")
out.append("  VALUES (gen_random_uuid(), v_set, 1, 60.00, true)")
out.append("  ON CONFLICT (criteria_set_id, star_level) DO NOTHING;")
out.append("  INSERT INTO star_thresholds (id, criteria_set_id, star_level, min_score, requires_all_mandatory)")
out.append("  VALUES (gen_random_uuid(), v_set, 2, 75.00, true)")
out.append("  ON CONFLICT (criteria_set_id, star_level) DO NOTHING;")

out.append("")
out.append("END $$;")

# --- demo admin user + demo hotel (so the app has something to show) ---
out.append("")
out.append("-- demo admin user (change password_hash in production)")
out.append("INSERT INTO users (id, email, full_name, role, region, is_active, password_hash)")
out.append("VALUES (gen_random_uuid(), 'admin@tourism.gov.et', 'System Administrator', 'admin', 'Addis Ababa', true,")
out.append("        'REPLACE_WITH_BCRYPT_HASH')")
out.append("ON CONFLICT (email) DO NOTHING;")
out.append("")
out.append("-- demo inspector")
out.append("INSERT INTO users (id, email, full_name, role, region, is_active, password_hash)")
out.append("VALUES (gen_random_uuid(), 'inspector@tourism.gov.et', 'Demo Inspector', 'inspector', 'Oromia', true,")
out.append("        'REPLACE_WITH_BCRYPT_HASH')")
out.append("ON CONFLICT (email) DO NOTHING;")
out.append("")
out.append("-- demo hotel")
out.append("INSERT INTO hotels (id, name, owner_name, star_applied, city, region, year_started, status)")
out.append("VALUES (gen_random_uuid(), 'Demo Lake View Hotel', 'Demo Owner PLC', 1, 'Hawassa', 'Sidama', 2020, 'active')")
out.append("ON CONFLICT (license_no) DO NOTHING;")

out.append("")
out.append("COMMIT;")
out.append("")
out.append("-- verify")
out.append("SELECT 'criteria_sets' t, count(*) n FROM criteria_sets")
out.append("UNION ALL SELECT 'sections', count(*) FROM sections")
out.append("UNION ALL SELECT 'criteria', count(*) FROM criteria")
out.append("UNION ALL SELECT 'star_thresholds', count(*) FROM star_thresholds;")
out.append("")

path = "/home/z/my-project/download/seed_v2.sql"
with open(path, "w", encoding="utf-8") as f:
    f.write("\n".join(out))
print("Saved:", path)
print(f"Lines: {len(out)}")
