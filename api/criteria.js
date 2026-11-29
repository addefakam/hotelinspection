// GET /api/criteria?version=2.0
// Returns the active criteria set, its sections, criteria, and star thresholds.
// Used by the front-end to verify the DB matches the embedded dataset.
import { getSql, json, withErrors } from "./_db.js";

export const GET = withErrors(async (req) => {
  const sql = getSql();
  const url = new URL(req.url);
  const version = url.searchParams.get("version") || "2.0";

  const sets = await sql`
    SELECT id, version, effective_date, status, notes
    FROM criteria_sets
    WHERE version = ${version}
    LIMIT 1
  `;
  if (sets.length === 0) {
    return json({ ok: false, error: `criteria set '${version}' not found. Run: npm run seed` }, 404);
  }
  const setId = sets[0].id;

  const [sections, criteria, thresholds] = await Promise.all([
    sql`SELECT id, code, name_or, name_am, name_en, display_order
        FROM sections WHERE criteria_set_id = ${setId}
        ORDER BY display_order`,
    sql`SELECT c.id, c.global_no, c.item_no_in_section, c.section_id,
               s.code AS section_code,
               c.text_or, c.text_am, c.text_en,
               c.mandatory, c.weight, c.kind
        FROM criteria c
        JOIN sections s ON s.id = c.section_id
        WHERE c.criteria_set_id = ${setId}
        ORDER BY c.global_no`,
    sql`SELECT star_level, min_score, requires_all_mandatory
        FROM star_thresholds WHERE criteria_set_id = ${setId}
        ORDER BY star_level`,
  ]);

  return json({
    ok: true,
    criteria_set: sets[0],
    sections,
    criteria,
    star_thresholds: thresholds,
    stats: {
      sections: sections.length,
      criteria: criteria.length,
      mandatory: criteria.filter((c) => c.mandatory).length,
    },
  });
});
