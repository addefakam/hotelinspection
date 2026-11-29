// GET /api/reports?type=portfolio|regional|distribution|mandatory|section|reinspection|inspector
//
// Server-side mirror of the front-end Reports module. Reads aggregated
// analytics from Neon Postgres so the same decision-support reports can
// run against the canonical DB (multi-inspector deployments).
//
// Returns JSON shaped for direct rendering — same field names the front-end
// report renderers expect, so a future SSR / refresh-from-server path is
// a drop-in.
import { getSql, json, withErrors } from "./_db.js";

export const GET = withErrors(async (req) => {
  const sql = getSql();
  const url = new URL(req.url);
  const type = url.searchParams.get("type") || "portfolio";

  // Common joins used across reports
  const baseSelect = `
    i.id, i.status, i.inspection_date, i.weighted_score, i.recommended_star,
    i.mandatory_passed, i.submitted_at,
    h.name AS hotel_name, h.city, h.region, h.license_no, h.star_applied,
    u.full_name AS inspector_name
  `;

  switch (type) {
    case "portfolio":
      return portfolio(sql);
    case "regional":
      return regional(sql);
    case "distribution":
      return distribution(sql);
    case "mandatory":
      return mandatoryFails(sql);
    case "section":
      return sectionPerf(sql);
    case "reinspection":
      return reinspection(sql);
    case "inspector":
      return inspector(sql);
    case "list":
      return reportList();
    default:
      return json({ ok: false, error: `unknown report type '${type}'`, available: ["portfolio","regional","distribution","mandatory","section","reinspection","inspector","list"] }, 400);
  }

  // ---- handlers (hoisted) ----
  async function portfolio(sql) {
    const [totals, byMonth] = await Promise.all([
      sql`
        SELECT
          COUNT(*) AS total,
          COUNT(*) FILTER (WHERE status <> 'draft') AS submitted,
          COUNT(*) FILTER (WHERE status = 'draft') AS drafts,
          COUNT(*) FILTER (WHERE status = 'approved') AS approved,
          COUNT(*) FILTER (WHERE status = 'rejected') AS rejected,
          COALESCE(ROUND(AVG(weighted_score) FILTER (WHERE status <> 'draft'), 2), 0) AS avg_score,
          COUNT(*) FILTER (WHERE mandatory_passed = true) AS mandatory_passed,
          COUNT(*) FILTER (WHERE mandatory_passed = false AND status <> 'draft') AS mandatory_failed,
          COUNT(*) FILTER (WHERE recommended_star = 1) AS eligible_1star,
          COUNT(*) FILTER (WHERE recommended_star = 2) AS eligible_2star
        FROM inspections
      `,
      sql`
        SELECT TO_CHAR(inspection_date, 'YYYY-MM') AS month,
               COUNT(*) AS count,
               ROUND(AVG(weighted_score), 2) AS avg_score
        FROM inspections
        WHERE status <> 'draft'
        GROUP BY month
        ORDER BY month
      `,
    ]);
    const t = totals[0] || {};
    const submitted = Number(t.submitted || 0);
    const mandFail = Number(t.mandatory_failed || 0);
    return json({
      ok: true,
      type: "portfolio",
      kpis: {
        total: Number(t.total || 0),
        submitted,
        drafts: Number(t.drafts || 0),
        approved: Number(t.approved || 0),
        rejected: Number(t.rejected || 0),
        avg_score: Number(t.avg_score || 0),
        pass_rate: submitted ? Math.round((submitted - mandFail) / submitted * 100) : 0,
        mandatory_failures: mandFail,
        eligible_1star: Number(t.eligible_1star || 0),
        eligible_2star: Number(t.eligible_2star || 0),
      },
      by_month: byMonth,
    });
  }

  async function regional(sql) {
    const rows = await sql`
      SELECT
        COALESCE(NULLIF(h.region, ''), 'Unknown') AS region,
        COUNT(*) AS total,
        COUNT(*) FILTER (WHERE i.status <> 'draft') AS submitted,
        ROUND(AVG(i.weighted_score) FILTER (WHERE i.status <> 'draft'), 2) AS avg_score,
        COUNT(*) FILTER (WHERE i.recommended_star IS NOT NULL) AS eligible,
        COUNT(*) FILTER (WHERE i.mandatory_passed = false AND i.status <> 'draft') AS mandatory_failures
      FROM inspections i
      JOIN hotels h ON h.id = i.hotel_id
      GROUP BY region
      ORDER BY submitted DESC, total DESC
    `;
    const enriched = rows.map((r) => {
      const submitted = Number(r.submitted || 0);
      const mandFail = Number(r.mandatory_failures || 0);
      return {
        ...r,
        total: Number(r.total || 0),
        submitted,
        avg_score: Number(r.avg_score || 0),
        eligible: Number(r.eligible || 0),
        mandatory_failures: mandFail,
        pass_rate: submitted ? Math.round((submitted - mandFail) / submitted * 100) : 0,
      };
    });
    return json({ ok: true, type: "regional", regions: enriched });
  }

  async function distribution(sql) {
    const rows = await sql`
      SELECT
        COUNT(*) FILTER (WHERE recommended_star = 2) AS two_star,
        COUNT(*) FILTER (WHERE recommended_star = 1) AS one_star,
        COUNT(*) FILTER (WHERE mandatory_passed = false) AS rejected_mandatory,
        COUNT(*) FILTER (WHERE mandatory_passed = true AND weighted_score < 60) AS rejected_score,
        COUNT(*) FILTER (WHERE mandatory_passed = true AND weighted_score >= 60 AND weighted_score < 75 AND recommended_star IS NULL) AS pending
      FROM inspections
      WHERE status <> 'draft'
    `;
    const r = rows[0] || {};
    return json({
      ok: true,
      type: "distribution",
      counts: {
        "2-star": Number(r.two_star || 0),
        "1-star": Number(r.one_star || 0),
        "Rejected (mandatory)": Number(r.rejected_mandatory || 0),
        "Rejected (score)": Number(r.rejected_score || 0),
        "Pending (60–75%)": Number(r.pending || 0),
      },
    });
  }

  async function mandatoryFails(sql) {
    const rows = await sql`
      SELECT s.code AS section_code,
             c.text_en,
             COUNT(*) AS failure_count,
             STRING_AGG(DISTINCT h.name, '; ') AS hotels
      FROM inspection_items ii
      JOIN criteria c ON c.id = ii.criterion_id
      JOIN sections s ON s.id = c.section_id
      JOIN inspections i ON i.id = ii.inspection_id
      JOIN hotels h ON h.id = i.hotel_id
      WHERE c.mandatory = true AND ii.result = 'no'
      GROUP BY s.code, c.text_en
      ORDER BY failure_count DESC
      LIMIT 50
    `;
    return json({
      ok: true,
      type: "mandatory",
      failures: rows.map((r) => ({
        section: r.section_code,
        criterion: r.text_en,
        failure_count: Number(r.failure_count || 0),
        hotels: r.hotels || "",
      })),
    });
  }

  async function sectionPerf(sql) {
    const rows = await sql`
      SELECT s.code AS section_code,
             s.name_en,
             COUNT(*) FILTER (WHERE ii.result = 'yes') AS yes_count,
             COUNT(*) FILTER (WHERE ii.result = 'no') AS no_count,
             COUNT(*) FILTER (WHERE ii.result = 'na') AS na_count
      FROM inspection_items ii
      JOIN criteria c ON c.id = ii.criterion_id
      JOIN sections s ON s.id = c.section_id
      GROUP BY s.code, s.name_en
      ORDER BY s.code
    `;
    const enriched = rows.map((r) => {
      const yes = Number(r.yes_count || 0);
      const no = Number(r.no_count || 0);
      const denom = yes + no;
      return {
        section: r.section_code,
        name: r.name_en,
        yes,
        no,
        na: Number(r.na_count || 0),
        pass_rate: denom ? Math.round((yes / denom) * 100) : 0,
      };
    });
    enriched.sort((a, b) => a.pass_rate - b.pass_rate);
    return json({ ok: true, type: "section", sections: enriched });
  }

  async function reinspection(sql) {
    const rows = await sql`
      SELECT h.name AS hotel_name,
             h.region,
             h.license_no,
             i.inspection_date,
             i.weighted_score,
             i.mandatory_passed,
             EXTRACT(EPOCH FROM (now() - i.inspection_date)) / 86400 AS days_since
      FROM inspections i
      JOIN hotels h ON h.id = i.hotel_id
      WHERE i.status <> 'draft'
        AND (i.mandatory_passed = false OR i.weighted_score < 60)
      ORDER BY i.inspection_date ASC
    `;
    return json({
      ok: true,
      type: "reinspection",
      hotels: rows.map((r) => ({
        hotel: r.hotel_name,
        region: r.region,
        license: r.license_no,
        last_inspection: r.inspection_date,
        days_since: r.days_since != null ? Math.round(Number(r.days_since)) : null,
        score: Number(r.weighted_score || 0),
        reason: r.mandatory_passed === false ? "Mandatory gate failed" : "Score below 60%",
      })),
    });
  }

  async function inspector(sql) {
    const rows = await sql`
      SELECT u.full_name AS inspector,
             u.region,
             COUNT(*) AS total,
             COUNT(*) FILTER (WHERE i.status <> 'draft') AS submitted,
             COUNT(*) FILTER (WHERE i.status = 'draft') AS drafts,
             ROUND(AVG(i.weighted_score) FILTER (WHERE i.status <> 'draft'), 2) AS avg_score,
             COUNT(*) FILTER (WHERE i.recommended_star IS NOT NULL) AS eligible
      FROM users u
      LEFT JOIN inspections i ON i.inspector_id = u.id
      GROUP BY u.id, u.full_name, u.region
      HAVING COUNT(*) > 0
      ORDER BY submitted DESC
    `;
    return json({
      ok: true,
      type: "inspector",
      inspectors: rows.map((r) => ({
        inspector: r.inspector,
        region: r.region,
        total: Number(r.total || 0),
        submitted: Number(r.submitted || 0),
        drafts: Number(r.drafts || 0),
        avg_score: Number(r.avg_score || 0),
        eligible: Number(r.eligible || 0),
      })),
    });
  }

  function reportList() {
    return json({
      ok: true,
      type: "list",
      reports: [
        { id: "portfolio",    title: "Executive Summary",           for: "Monthly briefing" },
        { id: "regional",     title: "Regional Compliance",         for: "Inspector allocation" },
        { id: "distribution", title: "Star Distribution",           for: "Ministry annual report" },
        { id: "mandatory",    title: "Mandatory Failure Analysis",  for: "Training program design" },
        { id: "section",      title: "Section Performance",         for: "Sector policy" },
        { id: "reinspection", title: "Re-inspection Tracker",       for: "Inspector scheduling" },
        { id: "inspector",    title: "Inspector Productivity",      for: "Performance review" },
      ],
    });
  }
});
