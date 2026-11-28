#!/usr/bin/env node
// scripts/seed-neon.mjs
//
// Idempotent Neon seeder. Run from your laptop (NOT on Vercel) after you
// create your Neon project and set DATABASE_URL locally:
//
//   export DATABASE_URL="postgresql://user:pwd@ep-xxx.aws.neon.tech/db?sslmode=require"
//   npm install
//   node scripts/seed-neon.mjs
//
// What it does:
//   1. Reads db/schema.neon.sql and runs it (creates tables, enums, function).
//   2. Reads scripts/criteria_corrected.json and inserts:
//        - criteria_sets v2.0
//        - 24 sections
//        - 187 criteria (with mandatory + weight)
//        - star_thresholds (1★: 60, 2★: 75)
//        - 1 demo inspector user + 1 demo hotel  (so the app has data to show)
//   3. Prints a summary + health-check counts.
//
// Safe to re-run: every insert uses ON CONFLICT DO NOTHING / DO UPDATE.

import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { dirname, join } from "node:path";
import { neon } from "@neondatabase/serverless";

const __dirname = dirname(fileURLToPath(import.meta.url));
const ROOT = join(__dirname, "..");

const DATABASE_URL = process.env.DATABASE_URL;
if (!DATABASE_URL) {
  console.error("\n  ✗ DATABASE_URL is not set.");
  console.error("    Get it from your Neon dashboard → Connection Details → Connection string.");
  console.error("    Example: postgresql://user:pwd@ep-xxx.aws.neon.tech/dbname?sslmode=require\n");
  process.exit(1);
}

const sql = neon(DATABASE_URL);

async function runSchema() {
  console.log("→ 1/4  Installing schema (db/schema.neon.sql)...");
  const schemaSql = await readFile(join(ROOT, "db/schema.neon.sql"), "utf8");
  // neon() executes one statement per call; split on semicolons but respect
  // $$ ... $$ blocks. Simple robust splitter:
  const statements = splitSqlStatements(schemaSql);
  let n = 0;
  for (const stmt of statements) {
    const trimmed = stmt.trim();
    if (!trimmed || trimmed.startsWith("--")) continue;
    try {
      await sql.query(trimmed);
      n++;
    } catch (err) {
      // Tolerate "already exists" errors from DO $$ ... EXCEPTION blocks.
      if (/already exists|duplicate_object/i.test(err.message)) continue;
      console.error(`  schema statement failed: ${err.message.split("\n")[0]}`);
      console.error(`  statement: ${trimmed.slice(0, 120)}...`);
      throw err;
    }
  }
  console.log(`  ✓ ${n} schema statements executed.`);
}

/** Split SQL into statements, respecting $$ ... $$ dollar-quoted strings. */
function splitSqlStatements(src) {
  const out = [];
  let buf = "";
  let i = 0;
  while (i < src.length) {
    // dollar-quote boundary
    if (src[i] === "$" && src[i + 1] === "$") {
      const end = src.indexOf("$$", i + 2);
      if (end === -1) { buf += src.slice(i); break; }
      buf += src.slice(i, end + 2);
      i = end + 2;
      continue;
    }
    // line comment
    if (src[i] === "-" && src[i + 1] === "-") {
      const eol = src.indexOf("\n", i);
      if (eol === -1) { buf += src.slice(i); break; }
      buf += src.slice(i, eol);
      i = eol;
      continue;
    }
    if (src[i] === ";") {
      out.push(buf);
      buf = "";
      i++;
      continue;
    }
    buf += src[i++];
  }
  if (buf.trim()) out.push(buf);
  return out;
}

async function seedCriteria() {
  console.log("→ 2/4  Seeding criteria set v2.0...");
  const raw = JSON.parse(await readFile(join(ROOT, "scripts/criteria_corrected.json"), "utf8"));
  const version = raw.version || "2.0";
  const sections = raw.sections || [];
  const criteria = raw.criteria || [];

  // criteria_set
  await sql`
    INSERT INTO criteria_sets (version, effective_date, status, notes)
    VALUES (${version}, '2025-01-01', 'active',
      ${raw.source || 'Corrected dataset: deduped items, closed section-14 gap, bilingual OR/EN, weights added.'})
    ON CONFLICT (version) DO UPDATE SET status='active', notes=EXCLUDED.notes
    RETURNING id
  `;
  const [setIdRow] = await sql`SELECT id FROM criteria_sets WHERE version=${version}`;
  const setId = setIdRow.id;
  console.log(`  ✓ criteria_set ${version} → ${setId}`);

  // star thresholds
  await sql`DELETE FROM star_thresholds WHERE criteria_set_id=${setId}`;
  await sql`
    INSERT INTO star_thresholds (criteria_set_id, star_level, min_score, requires_all_mandatory)
    VALUES
      (${setId}, 1, 60.00, true),
      (${setId}, 2, 75.00, true)
    ON CONFLICT (criteria_set_id, star_level) DO UPDATE
      SET min_score=EXCLUDED.min_score, requires_all_mandatory=EXCLUDED.requires_all_mandatory
  `;
  console.log(`  ✓ star_thresholds (1★:60, 2★:75)`);

  // sections — clear then insert (keeps display_order stable)
  await sql`DELETE FROM sections WHERE criteria_set_id=${setId}`;
  let sectionOrder = 0;
  for (const s of sections) {
    sectionOrder++;
    await sql`
      INSERT INTO sections (criteria_set_id, code, name_or, name_am, name_en, display_order)
      VALUES (${setId}, ${s.code}, ${s.name_or}, ${s.name_am || s.name_or}, ${s.name_en || null}, ${sectionOrder})
    `;
  }
  const [secCount] = await sql`SELECT COUNT(*)::int AS n FROM sections WHERE criteria_set_id=${setId}`;
  console.log(`  ✓ ${secCount.n} sections inserted`);

  // criteria
  await sql`DELETE FROM criteria WHERE criteria_set_id=${setId}`;
  for (const c of criteria) {
    const [sec] = await sql`SELECT id FROM sections WHERE criteria_set_id=${setId} AND code=${c.section_code}`;
    if (!sec) {
      console.warn(`  ! section ${c.section_code} not found for criterion #${c.global_no}, skipping`);
      continue;
    }
    await sql`
      INSERT INTO criteria
        (criteria_set_id, section_id, global_no, item_no_in_section,
         text_or, text_am, text_en, mandatory, weight, kind)
      VALUES
        (${setId}, ${sec.id}, ${c.global_no}, ${c.item_no_in_section},
         ${c.text_or}, ${c.text_am || null}, ${c.text_en || null},
         ${c.mandatory}, ${c.weight}, 'yes_no')
    `;
  }
  const [cCount] = await sql`SELECT COUNT(*)::int AS n FROM criteria WHERE criteria_set_id=${setId}`;
  const [mCount] = await sql`SELECT COUNT(*)::int AS n FROM criteria WHERE criteria_set_id=${setId} AND mandatory=true`;
  console.log(`  ✓ ${cCount.n} criteria inserted (${mCount.n} mandatory)`);
}

async function seedDemoData() {
  console.log("→ 3/4  Seeding demo inspector + hotel (idempotent)...");
  // demo inspector
  await sql`
    INSERT INTO users (email, full_name, role, region, is_active)
    VALUES ('inspector.demo@ethiostar.gov.et', 'Demo Inspector', 'inspector', 'Addis Ababa', true)
    ON CONFLICT (email) DO UPDATE SET full_name=EXCLUDED.full_name
    RETURNING id
  `;
  const [u] = await sql`SELECT id FROM users WHERE email='inspector.demo@ethiostar.gov.et'`;

  // demo hotel
  await sql`
    INSERT INTO hotels (name, owner_name, star_applied, license_no, city, region, status)
    VALUES ('Demo Aurora Hotel', 'Demo Owner PLC', 2, 'ETH-DEMO-0001', 'Addis Ababa', 'Addis Ababa', 'active')
    ON CONFLICT (license_no) DO UPDATE SET name=EXCLUDED.name
  `;
  const [h] = await sql`SELECT id FROM hotels WHERE license_no='ETH-DEMO-0001'`;
  console.log(`  ✓ inspector ${u.id}`);
  console.log(`  ✓ hotel    ${h.id}`);
}

async function verify() {
  console.log("→ 4/4  Verifying...");
  const [c] = await sql`
    SELECT
      (SELECT COUNT(*) FROM criteria_sets)            AS cs,
      (SELECT COUNT(*) FROM sections)                 AS s,
      (SELECT COUNT(*) FROM criteria)                 AS c,
      (SELECT COUNT(*) FROM criteria WHERE mandatory) AS m,
      (SELECT COUNT(*) FROM star_thresholds)          AS t,
      (SELECT COUNT(*) FROM hotels)                   AS h,
      (SELECT COUNT(*) FROM users)                    AS u
  `;
  console.log("\n  ─── Neon database ready ───");
  console.log(`  criteria_sets : ${c.cs}`);
  console.log(`  sections      : ${c.s}`);
  console.log(`  criteria      : ${c.c}  (mandatory: ${c.m})`);
  console.log(`  thresholds    : ${c.t}`);
  console.log(`  hotels        : ${c.h}`);
  console.log(`  users         : ${c.u}`);
  console.log("\n✓ Seed complete. Your Vercel deployment will now pass /api/health.\n");
}

try {
  await runSchema();
  await seedCriteria();
  await seedDemoData();
  await verify();
} catch (err) {
  console.error("\n  ✗ Seed failed:", err.message);
  if (err.stack) console.error(err.stack.split("\n").slice(0, 5).join("\n"));
  process.exit(1);
}
