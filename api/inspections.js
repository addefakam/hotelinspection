// POST /api/inspections  — submit a completed inspection (atomic transaction).
// GET  /api/inspections  — list inspections (latest first, optional ?hotel_id=).
// GET  /api/inspections/:id — full inspection with items + findings.
//
// The front-end currently stores inspections in localStorage; this endpoint is
// the server-side persistence layer so multiple inspectors can share data.
import { getSql, json, withErrors } from "./_db.js";

export const GET = withErrors(async (req) => {
  const sql = getSql();
  const url = new URL(req.url);
  const id = url.pathname.split("/").pop();

  // GET /api/inspections/:id
  if (id && id !== "inspections") {
    const [insp] = await sql`
      SELECT i.*, h.name AS hotel_name, u.full_name AS inspector_name
      FROM inspections i
      JOIN hotels h ON h.id = i.hotel_id
      JOIN users  u ON u.id = i.inspector_id
      WHERE i.id = ${id}
    `;
    if (!insp) return json({ ok: false, error: "not found" }, 404);

    const items = await sql`
      SELECT ii.*, c.global_no, c.text_en
      FROM inspection_items ii
      JOIN criteria c ON c.id = ii.criterion_id
      WHERE ii.inspection_id = ${id}
      ORDER BY c.global_no
    `;
    const findings = await sql`
      SELECT * FROM findings WHERE inspection_id = ${id} ORDER BY created_at
    `;
    return json({ ok: true, inspection: insp, items, findings });
  }

  // GET /api/inspections?hotel_id=...
  const hotelId = url.searchParams.get("hotel_id");
  const rows = hotelId
    ? await sql`
        SELECT i.id, i.status, i.inspection_date, i.weighted_score,
               i.recommended_star, i.final_star, i.mandatory_passed,
               h.name AS hotel_name, u.full_name AS inspector_name
        FROM inspections i
        JOIN hotels h ON h.id = i.hotel_id
        JOIN users  u ON u.id = i.inspector_id
        WHERE i.hotel_id = ${hotelId}
        ORDER BY i.inspection_date DESC, i.created_at DESC
        LIMIT 200`
    : await sql`
        SELECT i.id, i.status, i.inspection_date, i.weighted_score,
               i.recommended_star, i.final_star, i.mandatory_passed,
               h.name AS hotel_name, u.full_name AS inspector_name
        FROM inspections i
        JOIN hotels h ON h.id = i.hotel_id
        JOIN users  u ON u.id = i.inspector_id
        ORDER BY i.inspection_date DESC, i.created_at DESC
        LIMIT 200`;
  return json({ ok: true, inspections: rows });
});

export const POST = withErrors(async (req) => {
  const sql = getSql();
  const body = await req.json();

  // Minimal required fields
  const need = ["hotel_id", "inspector_id", "criteria_set_id", "inspection_date", "answers"];
  for (const k of need) {
    if (body[k] === undefined) return json({ ok: false, error: `missing field: ${k}` }, 400);
  }
  const answers = Array.isArray(body.answers) ? body.answers : [];

  // Use neon's transaction helper for atomicity.
  const result = await sql.transaction(async (tx) => {
    const [insp] = await tx`
      INSERT INTO inspections
        (hotel_id, inspector_id, criteria_set_id, inspection_date,
         inspection_time, geo_lat, geo_lng, device_id, status)
      VALUES
        (${body.hotel_id}, ${body.inspector_id}, ${body.criteria_set_id},
         ${body.inspection_date}, ${body.inspection_time || null},
         ${body.geo_lat ?? null}, ${body.geo_lng ?? null},
         ${body.device_id || null}, 'submitted')
      RETURNING id
    `;

    // Insert answers in bulk.
    if (answers.length) {
      const rows = answers.map((a) => ({
        inspection_id: insp.id,
        criterion_id: a.criterion_id,
        result: a.result,             // 'yes' | 'no' | 'na'
        note: a.note || null,
        photo_urls: a.photo_urls || [],
        geo_lat: a.geo_lat ?? null,
        geo_lng: a.geo_lng ?? null,
        device_id: a.device_id || null,
      }));
      await tx`INSERT INTO inspection_items ${
        tx(rows)
      }`;
    }

    // Optional free-text findings.
    if (Array.isArray(body.findings)) {
      for (const f of body.findings) {
        await tx`
          INSERT INTO findings (inspection_id, type, text_or, text_am, text_en)
          VALUES (${insp.id}, ${f.type}, ${f.text_or || null}, ${f.text_am || null}, ${f.text_en || null})
        `;
      }
    }

    // Recompute score via the SQL function.
    const [score] = await tx`
      SELECT * FROM compute_inspection_score(${insp.id})
    `;
    await tx`
      UPDATE inspections
      SET mandatory_passed = ${score.mandatory_passed},
          weighted_score   = ${score.weighted_score},
          recommended_star = ${score.recommended_star},
          submitted_at     = now()
      WHERE id = ${insp.id}
    `;

    return { id: insp.id, ...score };
  });

  return json({ ok: true, inspection: result }, 201);
});
