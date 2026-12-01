// api/data.js — generic key-value store for cross-device data sync.
//
//   GET    /api/data           → { ok: true, data: { key1: value1, ... } }
//   GET    /api/data?key=hotels → { ok: true, value: [...] | null }
//   POST   /api/data { key, value } → { ok: true, key }
//   DELETE /api/data?key=hotels → { ok: true }
//
// The front-end uses localStorage as a fast per-device cache and this
// endpoint as the shared source of truth. On page load it pulls from
// the API; on every save it pushes (debounced) to the API.
import { getSql, json, withErrors } from "./_db.js";

export const GET = withErrors(async (req) => {
  const sql = getSql();
  const url = new URL(req.url);
  const key = url.searchParams.get("key");

  if (key) {
    const rows = await sql`SELECT value FROM app_kv WHERE key = ${key}`;
    if (rows.length === 0) return json({ ok: true, value: null });
    return json({ ok: true, value: rows[0].value });
  }

  // No key → return all key-value pairs (used for initial bulk sync)
  const rows = await sql`SELECT key, value FROM app_kv ORDER BY key`;
  const data = {};
  for (const r of rows) data[r.key] = r.value;
  return json({ ok: true, data });
});

export const POST = withErrors(async (req) => {
  const sql = getSql();
  const body = await req.json();
  if (!body.key || body.value === undefined) {
    return json({ ok: false, error: "key and value required" }, 400);
  }
  // Neon's tagged-template parameterises values; for jsonb we pass the
  // JS object directly and cast to jsonb so PostgreSQL accepts it.
  const valueJson = JSON.stringify(body.value);
  await sql`
    INSERT INTO app_kv (key, value, updated_at)
    VALUES (${body.key}, ${valueJson}::jsonb, now())
    ON CONFLICT (key) DO UPDATE
    SET value = ${valueJson}::jsonb, updated_at = now()
  `;
  return json({ ok: true, key: body.key });
});

export const DELETE = withErrors(async (req) => {
  const sql = getSql();
  const url = new URL(req.url);
  const key = url.searchParams.get("key");
  if (!key) return json({ ok: false, error: "key required" }, 400);
  await sql`DELETE FROM app_kv WHERE key = ${key}`;
  return json({ ok: true });
});
