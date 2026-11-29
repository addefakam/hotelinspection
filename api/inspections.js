// POST /api/inspections  — submit a completed inspection (atomic transaction).
// GET  /api/inspections  — list inspections (latest first, optional ?hotel_id=).
// GET  /api/inspections/:id — full inspection with items + findings.
//
// The front-end currently stores inspections in localStorage; this endpoint is
// the server-side persistence layer so multiple inspectors can share data.
import { getSql, json, withErrors } from "./_db.js";

// GET /api/inspections?status=submitted_for_review — filter by the 9 statuses
// PATCH /api/inspections/:id/decision — System Admin approve / reject
//   body: { action: 'approve'|'reject', actor: 'name', comment: 'reason (required for reject)' }
export const PATCH = withErrors(async (req) => {
  const sql = getSql();
  const url = new URL(req.url);
  const parts = url.pathname.split("/").filter(Boolean);
  const id = parts[parts.length - 2] === "inspections" ? parts[parts.length - 1] : null;
  if (!id || !url.pathname.includes("decision"))
    return json({ ok: false, error: "use /api/inspections/:id/decision" }, 400);
  const body = await req.json().catch(() => ({}));
  if (!["approve", "reject"].includes(body.action))
    return json({ ok: false, error: "action must be 'approve' or 'reject'" }, 400);
  if (!body.actor) return json({ ok: false, error: "missing field: actor (admin name for audit)" }, 400);
  if (body.action === "reject" && !(body.comment || "").trim())
    return json({ ok: false, error: "a rejection reason (comment) is required" }, 400);

  const [insp] = await sql`SELECT id, status FROM inspections WHERE id = ${id}`;
  if (!insp) return json({ ok: false, error: "not found" }, 404);
  if (!["submitted", "submitted_for_review", "pending_approval"].includes(insp.status))
    return json({ ok: false, error: `assessment is '${insp.status}' — only submitted assessments can be decided` }, 409);

  const result = await sql.transaction(async (tx) => {
    if (body.action === "approve"){
      await tx`
        UPDATE inspections SET status = 'approved', reviewed_at = now(), certified_at = now(),
             approved_by_name = ${body.actor}, rejected_reason = NULL
        WHERE id = ${id}
      `;
    } else {
      await tx`
        UPDATE inspections SET status = 'rejected', reviewed_at = now(),
             rejected_by_name = ${body.actor}, rejected_reason = ${body.comment.trim()}
        WHERE id = ${id}
      `;
    }
    await tx`
      INSERT INTO assessment_decisions (inspection_id, action, actor_name, comment)
      VALUES (${id}, ${body.action === "approve" ? "approved" : "rejected"}, ${body.actor}, ${(body.comment || "").trim() || null})
    `;
    await tx`
      INSERT INTO audit_log (entity, entity_id, action, actor_id, diff)
      VALUES ('inspection', ${id}, ${body.action === "approve" ? "assessment_approved" : "assessment_rejected"}, NULL,
              ${JSON.stringify({ actor: body.actor, comment: body.comment || "" })}::jsonb)
    `;
    const [row] = await tx`SELECT id, status FROM inspections WHERE id = ${id}`;
    return row;
  });
  return json({ ok: true, inspection: result });
});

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

  // GET /api/inspections?hotel_id=...&status=...
  const hotelId = url.searchParams.get("hotel_id");
  const status = url.searchParams.get("status");
  const list = await sql`
    SELECT i.id, i.status, i.inspection_date, i.weighted_score,
           i.recommended_star, i.final_star, i.mandatory_passed,
           i.declared_star, i.compliance_percent, i.approved_by_name, i.rejected_by_name,
           h.name AS hotel_name, u.full_name AS inspector_name
    FROM inspections i
    JOIN hotels h ON h.id = i.hotel_id
    JOIN users  u ON u.id = i.inspector_id
    WHERE (${status}::text IS NULL OR i.status = ${status})
      AND (${hotelId}::uuid IS NULL OR i.hotel_id = ${hotelId})
    ORDER BY i.inspection_date DESC, i.created_at DESC
    LIMIT 200`;
  return json({ ok: true, inspections: list });
});

export const POST = withErrors(async (req) => {
  const sql = getSql();
  const body = await req.json();

  // Minimal required fields
  const need = ["hotel_id", "inspector_id", "inspection_date", "answers"];
  for (const k of need) {
    if (body[k] === undefined) return json({ ok: false, error: `missing field: ${k}` }, 400);
  }
  const answers = Array.isArray(body.answers) ? body.answers : [];
  const isV3 = !!body.questionnaire_snapshot; // configurable survey engine submission

  // Use neon's transaction helper for atomicity.
  const result = await sql.transaction(async (tx) => {
    // v3: snapshot the questionnaire + declared star onto the assessment so
    // later questionnaire/threshold changes never affect this record.
    const criteriaSetId = body.criteria_set_id || null;
    const [insp] = await tx`
      INSERT INTO inspections
        (hotel_id, inspector_id, criteria_set_id, inspection_date,
         inspection_time, geo_lat, geo_lng, device_id, status,
         declared_star, questionnaire_snapshot)
      VALUES
        (${body.hotel_id}, ${body.inspector_id}, ${criteriaSetId},
         ${body.inspection_date}, ${body.inspection_time || null},
         ${body.geo_lat ?? null}, ${body.geo_lng ?? null},
         ${body.device_id || null},
         ${isV3 ? "submitted_for_review" : "submitted"},
         ${body.declared_star ?? null},
         ${isV3 ? JSON.stringify(body.questionnaire_snapshot) : null}::jsonb)
      RETURNING id
    `;

    // Insert answers in bulk.
    if (answers.length) {
      const rows = answers.map((a) => ({
        inspection_id: insp.id,
        criterion_id: a.criterion_id,
        result: a.result,             // 'yes' | 'no' | 'na' | null (text answers)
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

    if (isV3) {
      // Weighted scoring from the snapshot — computed in JS so the same
      // engine drives both front-end and API. ESA mode (engine 'esa')
      // implements ES 3808-1:2014 exactly: one level per group, both-section
      // minimums, entry gate, grade verdict incl. 5 Star Deluxe.
      const qs = body.questionnaire_snapshot.questions || [];
      const esaEngine = body.questionnaire_snapshot.scoring && body.questionnaire_snapshot.scoring.engine === 'esa';
      let achieved = 0, possible = 0;
      const ansById = {};
      answers.forEach(a => { ansById[a.criterion_id] = a; });

      if (esaEngine){
        // level groups: one selected level counts its indicative score
        const groups = {};
        qs.forEach(q => {
          if (q.kind === 'level'){
            const key = 'f' + q.formNo + '|' + (q.title || '');
            const g = groups[key] = groups[key] || { max: 0, picked: null, questions: [], section: q.section };
            g.questions.push(q);
            g.max = Math.max(g.max, q.maxScore || 0);
          }
        });
        qs.forEach(q => {
          const a = ansById[q.id];
          if (q.kind === 'level'){
            const g = groups['f' + q.formNo + '|' + (q.title || '')];
            if (a && a.result === 'yes' && g.picked === null){
              g.picked = q;
              achieved += q.maxScore;
            }
          } else {
            possible += q.maxScore || 0;
            if (a && a.result === 'yes') achieved += q.maxScore || 0;
          }
        });
        Object.values(groups).forEach(g => { possible += g.max; });
        const compliance = possible > 0 ? Math.round(achieved / possible * 10000) / 100 : 0;
        // two-section evaluation
        const sec = { 1: { achieved: 0, possible: 0 }, 2: { achieved: 0, possible: 0 } };
        qs.forEach(q => {
          if (q.section !== 1 && q.section !== 2) return;
          if (q.kind !== 'level'){
            sec[q.section].possible += q.maxScore || 0;
            const a = ansById[q.id];
            if (a && a.result === 'yes') sec[q.section].achieved += q.maxScore || 0;
          }
        });
        Object.values(groups).forEach(g => {
          if (g.section === 1 || g.section === 2){
            sec[g.section].possible += g.max;
            if (g.picked) sec[g.section].achieved += g.picked.maxScore;
          }
        });
        const entryFailed = qs.filter(q => q.kind === 'entry' && (!ansById[q.id] || ansById[q.id].result !== 'yes'));
        await tx`
          UPDATE inspections
          SET weighted_score = ${compliance},
              mandatory_passed = ${entryFailed.length === 0},
              achieved_points = ${achieved},
              possible_points = ${possible},
              submitted_at = now()
          WHERE id = ${insp.id}
        `;
        await tx`
          INSERT INTO assessment_decisions (inspection_id, action, actor_name, comment)
          VALUES (${insp.id}, 'submitted', ${body.inspector_name || "inspector"},
                  ${`ES 3808-1:2014 evaluation — overall ${compliance}% · Section 1 ${sec[1].possible ? Math.round(sec[1].achieved/sec[1].possible*10000)/100 : 0}% · Section 2 ${sec[2].possible ? Math.round(sec[2].achieved/sec[2].possible*10000)/100 : 0}%${entryFailed.length ? ` · ${entryFailed.length} entry requirement(s) failed` : ''} — awaiting System Admin approval`})
        `;
        return { id: insp.id, compliance, status: "submitted_for_review",
                 sections: { 1: sec[1], 2: sec[2] }, entryFailed: entryFailed.length };
      }

      qs.forEach(q => {
        const a = ansById[q.id];
        if (a && a.result === "yes") { achieved += q.maxScore * q.weight; possible += q.maxScore * q.weight; }
        else if (a && a.result === "no") { possible += q.maxScore * q.weight; }
      });
      const compliance = possible > 0 ? Math.round(achieved / possible * 10000) / 100 : 0;
      await tx`
        UPDATE inspections
        SET weighted_score = ${compliance},
            mandatory_passed = NOT EXISTS (
              SELECT 1 FROM jsonb_array_elements(${JSON.stringify(qs)}::jsonb) q
              WHERE (q->>'mandatory')::boolean
                AND EXISTS (
                  SELECT 1 FROM inspection_items ii
                  WHERE ii.inspection_id = ${insp.id}
                    AND ii.criterion_id::text = q->>'id'
                    AND ii.result = 'no'
                )
            ),
            achieved_points = ${achieved},
            possible_points = ${possible},
            submitted_at = now()
        WHERE id = ${insp.id}
      `;
      await tx`
        INSERT INTO assessment_decisions (inspection_id, action, actor_name, comment)
        VALUES (${insp.id}, 'submitted', ${body.inspector_name || "inspector"},
                ${`Compliance ${compliance}% — awaiting System Admin approval`})
      `;
      return { id: insp.id, compliance, status: "submitted_for_review" };
    }

    // Legacy path: recompute score via the SQL function.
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
