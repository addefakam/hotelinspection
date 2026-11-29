// GET /api/health — verifies DATABASE_URL is set AND the Neon database
// is reachable AND the schema is installed. Used by the front-end status badge.
import { getSql, json, withErrors } from "./_db.js";

export const GET = withErrors(async (req) => {
  const url = process.env.DATABASE_URL;
  if (!url) {
    return json({
      ok: false,
      status: "not_configured",
      message: "DATABASE_URL not set. Add it in Vercel → Settings → Environment Variables.",
      hint: "Neon connection string format: postgresql://user:password@ep-xxx.region.aws.neon.tech/dbname?sslmode=require",
    }, 503);
  }

  const sql = getSql();
  // Check schema by counting rows in a core table.
  const rows = await sql`
    SELECT
      (SELECT COUNT(*) FROM criteria_sets)            AS criteria_sets,
      (SELECT COUNT(*) FROM sections)                 AS sections,
      (SELECT COUNT(*) FROM criteria)                 AS criteria,
      (SELECT COUNT(*) FROM hotels)                   AS hotels,
      (SELECT COUNT(*) FROM inspections)              AS inspections,
      (SELECT COUNT(*) FROM star_thresholds)          AS thresholds
  `;
  const c = rows[0] || {};
  const schemaInstalled =
    Number(c.criteria_sets || 0) > 0 || Number(c.sections || 0) > 0;

  return json({
    ok: true,
    status: schemaInstalled ? "ready" : "schema_missing",
    message: schemaInstalled
      ? "Neon database reachable and schema present."
      : "Neon reachable but schema is not installed. Run: npm run seed",
    counts: {
      criteria_sets: Number(c.criteria_sets || 0),
      sections: Number(c.sections || 0),
      criteria: Number(c.criteria || 0),
      hotels: Number(c.hotels || 0),
      inspections: Number(c.inspections || 0),
      thresholds: Number(c.thresholds || 0),
    },
    time: new Date().toISOString(),
  });
});
