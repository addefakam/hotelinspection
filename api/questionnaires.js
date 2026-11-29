// GET  /api/questionnaires                     — the whole bank (per-star) + thresholds
// GET  /api/questionnaires?star=3              — questionnaire for one star
// POST /api/questionnaires/import              — bulk import (validated, transactional)
// POST /api/questionnaires/import/validate     — validate only (preview), no writes
// POST /api/questionnaires/thresholds          — save classification thresholds
// GET  /api/questionnaires/template            — CSV import template
//
// Mirrors the front-end configurable survey engine: nothing is hardcoded —
// weights, max scores, answer types and thresholds all come from data.
import { getSql, json, withErrors } from "./_db.js";

const IMPORT_COLUMNS = [
  "Question Text", "Description", "Category", "Star Classification",
  "Answer Type", "Maximum Score", "Weight", "Mandatory", "Requirements"
];
const VALID_ANSWER_TYPES = ["yes_no", "text", "number"];
// ES 3808-1:2014: one shared bank for ALL stars (star = 0). Level-6 "Fail"
// rows carry 0 points by the standard's own design.
const VALID_STAR_LEVELS = s => s === 0 || (s >= 1 && s <= 5);

function parseCSV(text){
  const rows = [];
  let row = [], cell = "", inQ = false;
  for (let i = 0; i < text.length; i++){
    const ch = text[i];
    if (inQ){
      if (ch === '"'){
        if (text[i+1] === '"'){ cell += '"'; i++; }
        else inQ = false;
      } else cell += ch;
    } else {
      if (ch === '"') inQ = true;
      else if (ch === ","){ row.push(cell); cell = ""; }
      else if (ch === "\n"){ row.push(cell); rows.push(row); row = []; cell = ""; }
      else if (ch === "\r"){ /* skip */ }
      else cell += ch;
    }
  }
  if (cell !== "" || row.length){ row.push(cell); rows.push(row); }
  return rows.filter(r => r.some(c => c.trim() !== ""));
}

function validateRows(rows){
  // rows[0] = header; validate every data row and collect per-row errors.
  const errors = [];
  const valid = [];
  const seenTexts = {};
  const header = (rows[0] || []).map(h => (h || "").trim().toLowerCase());
  const idx = IMPORT_COLUMNS.map(c => header.indexOf(c.toLowerCase()));
  const missing = IMPORT_COLUMNS.filter((c, i) => idx[i] === -1 && ["Question Text","Category","Star Classification","Answer Type","Maximum Score","Weight"].includes(c));
  if (missing.length){
    return { fatal: `Missing required column(s): ${missing.join(", ")}. Expected: ${IMPORT_COLUMNS.join(", ")}`, errors: [], valid: [] };
  }
  rows.slice(1).forEach((r, ri) => {
    const rowNo = ri + 2;
    const get = (i) => (r[idx[i]] || "").trim();
    const obj = {};
    IMPORT_COLUMNS.forEach((c, i) => { obj[c] = get(i); });
    const rowErrs = [];
    if (!obj["Question Text"]) rowErrs.push("Question Text is missing");
    if (!obj["Category"]) rowErrs.push("Category is missing");
    const star = parseInt(obj["Star Classification"], 10);
    if (obj["Star Classification"] === "") rowErrs.push("Star Classification is missing");
    else if (!VALID_STAR_LEVELS(star)) rowErrs.push(`Star Classification "${obj["Star Classification"]}" invalid — must be 0 (shared ESA bank for all stars) or 1–5`);
    if (!obj["Answer Type"]) rowErrs.push("Answer Type is missing");
    else if (!VALID_ANSWER_TYPES.includes(obj["Answer Type"].toLowerCase()))
      rowErrs.push(`Answer Type "${obj["Answer Type"]}" invalid — must be yes_no | text | number`);
    const maxScore = parseFloat(obj["Maximum Score"]);
    if (obj["Maximum Score"] === "" || isNaN(maxScore) || maxScore < 0) rowErrs.push(`Maximum Score "${obj["Maximum Score"]}" invalid — must be zero or a positive number (ESA level-6 "Fail" rows score 0 by design)`);
    const weight = parseFloat(obj["Weight"]);
    if (obj["Weight"] === "" || isNaN(weight) || weight < 0) rowErrs.push(`Weight "${obj["Weight"]}" invalid — must be zero or a positive number`);
    const mand = (obj["Mandatory"] || "").toLowerCase();
    if (mand && !["yes","no","y","n","true","false"].includes(mand)) rowErrs.push(`Mandatory "${obj["Mandatory"]}" invalid — must be yes or no`);
    if (obj["Question Text"] && VALID_STAR_LEVELS(star)){
      const dupeKey = obj["Question Text"].toLowerCase() + "|" + star;
      if (seenTexts[dupeKey]) rowErrs.push(`Duplicate question — same text already on row ${seenTexts[dupeKey]} for this star classification`);
      else seenTexts[dupeKey] = rowNo;
    }
    if (rowErrs.length) errors.push({ row: rowNo, errors: rowErrs });
    else valid.push({
      text: obj["Question Text"],
      description: obj["Description"] || null,
      category: obj["Category"],
      star,
      answerType: obj["Answer Type"].toLowerCase(),
      maxScore, weight,
      mandatory: ["yes","y","true"].includes(mand),
      requirements: obj["Requirements"] || null
    });
  });
  return { errors, valid };
}

export const GET = withErrors(async (req) => {
  const sql = getSql();
  const url = new URL(req.url);
  const star = url.searchParams.get("star");

  if (url.pathname.endsWith("/template")){
    const header = IMPORT_COLUMNS.join(",");
    const examples = [
      "\"Modern buildings or good preservation of historical structures. High lighting and visible, indicative, clear and attractive signage directing guests around the entire property\",\"Building Exterior · Building Exterior — level 1 (Outstanding)\",\"Form 1: Building Exterior\",0,yes_no,20,1,no,\"Lighting, functional draining system, signing are mandatory for all stars\"",
      "\"Bedside table (per sleeping position) — bedside table or shelf provided > 350 x 350mm\",\"Bedrooms · Furniture — additional points\",\"Form 2: Bedrooms\",0,yes_no,4,1,no,"
    ].join("\n");
    return new Response(header + "\n" + examples + "\n", {
      headers: { "Content-Type": "text/csv; charset=utf-8", "Content-Disposition": 'attachment; filename="questionnaire-import-template.csv"' }
    });
  }

  const [questionnaires, categories, questions, thresholds] = await Promise.all([
    sql`SELECT * FROM questionnaires ORDER BY star_level`,
    sql`SELECT qc.*, q.star_level FROM questionnaire_categories qc
        JOIN questionnaires q ON q.id = qc.questionnaire_id ORDER BY q.star_level, qc.display_order, qc.name`,
    star
      ? sql`SELECT qq.*, qc.name AS category FROM questionnaire_questions qq
            JOIN questionnaire_categories qc ON qc.id = qq.category_id
            WHERE qq.star_level = ${parseInt(star, 10)} ORDER BY qc.name, qq.created_at`
      : sql`SELECT qq.*, qc.name AS category FROM questionnaire_questions qq
            JOIN questionnaire_categories qc ON qc.id = qq.category_id ORDER BY qq.star_level, qc.name, qq.created_at`,
    sql`SELECT * FROM classification_thresholds ORDER BY star_level`
  ]);

  const bank = { ok: true, questionnaires, categories, questions, thresholds };
  if (star){
    const qs = questions.map(q => ({
      id: q.id, text: q.text, description: q.description, category: q.category,
      star: q.star_level, answerType: q.answer_type, maxScore: Number(q.max_score),
      weight: Number(q.weight), mandatory: q.mandatory, requirements: q.requirements
    }));
    return json({ ok: true, star: parseInt(star, 10), questions: qs,
      threshold: thresholds.find(t => t.star_level === parseInt(star, 10)) || null });
  }
  return json(bank);
});

export const POST = withErrors(async (req) => {
  const sql = getSql();
  const url = new URL(req.url);
  const action = url.pathname.split("/").pop();
  const body = await req.json().catch(() => ({}));

  // ---- validate-only (preview) ----------------------------------------
  if (action === "validate"){
    if (!body.csv || typeof body.csv !== "string")
      return json({ ok: false, error: "missing field: csv (the raw CSV text)" }, 400);
    const rows = parseCSV(body.csv);
    if (rows.length < 2) return json({ ok: false, error: "file has no data rows" }, 400);
    const result = validateRows(rows);
    return json({ ok: !result.fatal && result.errors.length === 0, preview: result });
  }

  // ---- bulk import (transactional) -------------------------------------
  if (action === "import"){
    if (!body.csv || typeof body.csv !== "string")
      return json({ ok: false, error: "missing field: csv (the raw CSV text)" }, 400);
    if (!body.actor) return json({ ok: false, error: "missing field: actor (admin id/name for audit)" }, 400);
    const rows = parseCSV(body.csv);
    if (rows.length < 2) return json({ ok: false, error: "file has no data rows" }, 400);
    const { fatal, errors, valid } = validateRows(rows);
    if (fatal) return json({ ok: false, error: fatal }, 400);
    if (errors.length) return json({ ok: false, error: "validation failed — fix the listed rows and re-upload", errors }, 400);
    if (!valid.length) return json({ ok: false, error: "no valid rows to import" }, 400);

    const imported = await sql.transaction(async (tx) => {
      const byStar = {};
      valid.forEach(q => { (byStar[q.star] = byStar[q.star] || []).push(q); });
      const counts = {};
      for (const [starStr, qs] of Object.entries(byStar)){
        const star = parseInt(starStr, 10);
        // upsert the questionnaire for this star
        const [qn] = await tx`
          INSERT INTO questionnaires (star_level, version, updated_by)
          VALUES (${star}, ${body.version || "v3"}, ${body.actor})
          ON CONFLICT (star_level) DO UPDATE
            SET version = EXCLUDED.version, updated_by = EXCLUDED.updated_by, updated_at = now()
          RETURNING id
        `;
        const existing = await tx`
          SELECT text FROM questionnaire_questions WHERE star_level = ${star}
        `;
        const existingTexts = new Set(existing.map(e => e.text.trim().toLowerCase()));
        const catMap = {};
        for (const q of qs){
          if (existingTexts.has(q.text.trim().toLowerCase())) continue; // skip dupes vs bank
          let catId = catMap[q.category];
          if (!catId){
            const [cat] = await tx`
              INSERT INTO questionnaire_categories (questionnaire_id, name, display_order)
              VALUES (${qn.id}, ${q.category}, 0)
              ON CONFLICT (questionnaire_id, name) DO UPDATE SET name = EXCLUDED.name
              RETURNING id
            `;
            catId = cat.id; catMap[q.category] = catId;
          }
          await tx`
            INSERT INTO questionnaire_questions
              (category_id, star_level, text, description, answer_type, max_score, weight, mandatory, requirements)
            VALUES (${catId}, ${star}, ${q.text}, ${q.description}, ${q.answerType},
                    ${q.maxScore}, ${q.weight}, ${q.mandatory}, ${q.requirements})
          `;
          counts[star] = (counts[star] || 0) + 1;
        }
        await tx`
          UPDATE questionnaires SET max_points = (
            SELECT COALESCE(SUM(max_score * weight), 0) FROM questionnaire_questions WHERE star_level = ${star}
          ) WHERE star_level = ${star}
        `;
      }
      await tx`
        INSERT INTO audit_log (entity, entity_id, action, actor_id, diff)
        VALUES ('questionnaire_import', NULL, 'bulk_import',
                (SELECT id FROM users WHERE full_name = ${body.actor} OR email = ${body.actor} LIMIT 1),
                ${JSON.stringify({ rows: valid.length, by_star: counts, version: body.version || "v3" })}::jsonb)
      `;
      return { rows: valid.length, by_star: counts };
    });
    return json({ ok: true, imported }, 201);
  }

  // ---- thresholds -------------------------------------------------------
  if (action === "thresholds"){
    if (!body.thresholds || typeof body.thresholds !== "object")
      return json({ ok: false, error: "missing field: thresholds {star: {minPercent, categoryMinimums, mandatoryRulesEnabled}}" }, 400);
    if (!body.actor) return json({ ok: false, error: "missing field: actor" }, 400);
    const saved = await sql.transaction(async (tx) => {
      const out = {};
      for (const [star, cfg] of Object.entries(body.thresholds)){
        const min = Number(cfg.minPercent);
        if (isNaN(min) || min < 0 || min > 100)
          return { error: `invalid minPercent "${cfg.minPercent}" for ${star}-star` };
        const [row] = await tx`
          INSERT INTO classification_thresholds (star_level, min_percent, category_minimums, mandatory_rule, updated_by)
          VALUES (${parseInt(star,10)}, ${min}, ${JSON.stringify(cfg.categoryMinimums || {})}::jsonb, ${cfg.mandatoryRulesEnabled !== false}, ${body.actor})
          ON CONFLICT (star_level) DO UPDATE SET
            min_percent = EXCLUDED.min_percent,
            category_minimums = EXCLUDED.category_minimums,
            mandatory_rule = EXCLUDED.mandatory_rule,
            updated_by = EXCLUDED.updated_by, updated_at = now()
          RETURNING star_level, min_percent, category_minimums, mandatory_rule
        `;
        out[star] = row;
      }
      await tx`
        INSERT INTO audit_log (entity, action, actor_id, diff)
        VALUES ('classification_thresholds', 'thresholds_saved', NULL,
                (SELECT id FROM users WHERE full_name = ${body.actor} OR email = ${body.actor} LIMIT 1),
                ${JSON.stringify(body.thresholds)}::jsonb)
      `;
      return { thresholds: out };
    });
    if (saved.error) return json({ ok: false, error: saved.error }, 400);
    return json({ ok: true, ...saved });
  }

  return json({ ok: false, error: `unknown action '${action}'`, available: ["import", "validate", "thresholds"] }, 400);
});
