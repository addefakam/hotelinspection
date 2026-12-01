# Vercel Deployment Guide

This guide takes you from a fresh clone to a live deployment on Vercel with a
Neon Postgres database. **Estimated time: 10 minutes.**

---

## Why Vercel failed before

Your previous deployment error happened because the repository contained only
static files (`download/inspection_app.html`, SQL scripts) and **no
`package.json`**. Vercel's auto-detection looks for `package.json`,
`next.config.js`, etc. — finding none, it had nothing to build and errored.

This is now fixed. The repo root now contains:

```
package.json          ← Vercel detects this → "Other" framework, no build
vercel.json           ← static + /api serverless functions config
public/index.html     ← the inspection app (served as static content)
api/                  ← serverless functions: health, criteria, inspections
db/schema.neon.sql    ← Neon-compatible schema (PostGIS optional, no forced RLS)
scripts/seed-neon.mjs ← one-command seeder
.env.example          ← documents required env vars
```

---

## Step 1 — Create a Neon database (you said this is done ✅)

In your Neon dashboard you should have:
- A project (e.g. `hotel-inspection`)
- A database (e.g. `hotel`)
- A **connection string** that looks like:
  ```
  postgresql://<user>:<password>@ep-<id>.<region>.aws.neon.tech/<dbname>?sslmode=require
  ```
- Use the **pooled** connection string (host ends in `-pooler`) for the app.

---

## Step 2 — Add `DATABASE_URL` to Vercel (you said this is done ✅)

In Vercel → your project → **Settings → Environment Variables**, confirm there
is a variable named exactly:

```
DATABASE_URL = postgresql://...?sslmode=require
```

Apply it to **Production**, **Preview**, and **Development**.

---

## Step 3 — Seed the Neon database (run once, from your laptop)

This populates the schema + 24 sections, 187 criteria, star thresholds, and a
demo inspector + hotel. Run from the repo root:

```bash
# 1. clone fresh (or pull the latest main)
git clone https://github.com/addefakam/hotelinspection-.git
cd hotelinspection-
git pull origin main

# 2. install deps
npm install

# 3. set DATABASE_URL locally (use the SAME value as on Vercel)
export DATABASE_URL="postgresql://<user>:<password>@ep-<id>.<region>.aws.neon.tech/<dbname>?sslmode=require"

# 4. seed
npm run seed
```

Expected output:

```
→ 1/4  Installing schema (db/schema.neon.sql)...
  ✓ 30+ schema statements executed.
→ 2/4  Seeding criteria set v2.0...
  ✓ criteria_set 2.0 → <uuid>
  ✓ star_thresholds (1★:60, 2★:75)
  ✓ 24 sections inserted
  ✓ 187 criteria inserted (54 mandatory)
→ 3/4  Seeding demo inspector + hotel (idempotent)...
→ 4/4  Verifying...
  ─── Neon database ready ───
  criteria_sets : 1
  sections      : 24
  criteria      : 187  (mandatory: 54)
  thresholds    : 2
  hotels        : 1
  users         : 1
✓ Seed complete.
```

If you see `✗ DATABASE_URL is not set`, the env var isn't exported in your
current shell — re-export it and retry.

### Step 3b — Install the cross-device sync table (required for multi-device data sharing)

After seeding the criteria, install the `app_kv` key-value store that the
front-end uses to sync hotels, inspections, and users across devices:

```bash
psql "$DATABASE_URL" -f db/schema.app_kv.sql
```

Expected output:

```
CREATE TABLE
CREATE INDEX
CREATE VIEW
```

This creates a single `app_kv(key text PK, value jsonb, updated_at timestamptz)`
table. The front-end stores each localStorage collection (hotels, inspections,
users, criteria override) as a JSON blob in this table. When any device opens
the deployed URL, it pulls the latest data from this table and pushes its own
changes back — so every device sees the same data.

**Without this step**, the app will still work but each device will show its
own local data (the sync badge in the sidebar will show "Local" instead of
"Synced").

---

## Step 4 — Deploy on Vercel

**Option A — Connect the GitHub repo (recommended, auto-redeploys on push):**

1. Vercel dashboard → **Add New → Project**.
2. Import `addefakam/hotelinspection-`.
3. Vercel auto-detects the framework from `package.json` as **"Other"** —
   that's correct. **Leave Build Command empty** (or it defaults to
   `npm run build`, which just syntax-checks the API files and prints OK).
4. **Output Directory**: leave blank (Vercel serves `public/` automatically
   per `vercel.json`).
5. Confirm `DATABASE_URL` is present under Environment Variables (Step 2).
6. Click **Deploy**.

**Option B — Vercel CLI:**

```bash
npm i -g vercel
vercel link          # link to your project (or create one)
vercel --prod
```

---

## Step 5 — Verify the deployment

Open your Vercel URL (e.g. `https://hotelinspection-xxx.vercel.app`).

1. **The app loads** with the dashboard, criteria browser, and inspection form.
2. **The top-right "DB…" badge turns green** and reads **"DB live"** with a
   tooltip like `Neon connected · 187 criteria · 0 inspections`.
   - If it shows **"No DB"** (amber) → `DATABASE_URL` isn't set on Vercel.
   - If it shows **"DB empty"** (amber) → you skipped Step 3 (seed).
   - If it shows **"offline"** (grey) → the `/api` functions didn't deploy;
     confirm `api/*.js` are in the repo and redeploy.
3. **Hit the health endpoint directly**: visit
   `https://<your-url>/api/health` — you should get JSON:
   ```json
   { "ok": true, "status": "ready", "counts": { "criteria": 187, ... } }
   ```
4. **Fetch the criteria**: visit `https://<your-url>/api/criteria?version=2.0`
   — returns the full criteria set from Neon.

---

## Architecture

```
┌─────────────────────────┐         ┌──────────────────────────┐
│  Browser                │         │  Vercel                  │
│  public/index.html      │ ──HTTP─▶│  /api/health.js          │
│  (static, embedded      │         │  /api/criteria.js        │
│   criteria + scoring)   │         │  /api/inspections.js     │
│                         │         │   │                      │
│  DB badge polls         │         │   ▼ @neondatabase/       │
│   /api/health           │         │     serverless (HTTP)    │
└─────────────────────────┘         └─────────┬────────────────┘
                                              │ HTTPS + sslmode=require
                                              ▼
                                    ┌──────────────────────────┐
                                    │  Neon Postgres           │
                                    │  schema.neon.sql         │
                                    │  + seed (187 criteria)   │
                                    └──────────────────────────┘
```

- **Static front-end** (`public/`): the full inspection app with the criteria
  embedded, so it works even if the database is unreachable. Inspections are
  saved to `localStorage` as a fallback.
- **Serverless API** (`api/`): bridges to Neon. The front-end's DB badge uses
  `/api/health` to show live status. `/api/inspections` (POST) persists a
  completed inspection to Neon and recomputes the score via the SQL function
  `compute_inspection_score()`.
- **Neon**: stores the versioned criteria, inspections, approvals, and
  certificates. The connection uses the HTTP fetch transport, so no
  connection pooling issues in serverless.

---

## What was changed for Neon compatibility

The original `download/schema.sql` was written for Supabase. Two constructs
break on a plain Neon project, so `db/schema.neon.sql` adjusts them:

1. **PostGIS made optional.** The original used `geography(Point,4326)` columns
   that require `CREATE EXTENSION postgis`. Neon supports PostGIS but it must
   be enabled per-project. The Neon schema detects whether PostGIS is available
   and otherwise falls back to plain `geo_lat`/`geo_lng` double-precision
   columns — so it installs on any Neon project out of the box.
2. **Row-Level Security not force-enabled.** The original ran
   `ALTER TABLE ... FORCE ROW LEVEL SECURITY` with policies scoped to
   `inspector`/`director` Postgres roles. A serverless function connecting as
   the Neon project owner matches no policy → silently gets zero rows. The
   Neon schema leaves RLS off; authorization is enforced in the API layer
   (extend `api/_db.js` to add auth as needed).

The scoring function `compute_inspection_score()` is identical.

---

## Troubleshooting

| Symptom | Cause | Fix |
|--------|-------|-----|
| Build fails with "no framework detected" | Old repo state | Pull latest `main`; `package.json` now exists |
| DB badge shows "No DB" (amber) | `DATABASE_URL` missing on Vercel | Settings → Environment Variables → add it → redeploy |
| DB badge shows "DB empty" (amber) | Schema not seeded | Run `npm run seed` locally with `DATABASE_URL` set |
| `/api/health` returns 503 config_error | Same as "No DB" | Same fix |
| `/api/health` returns 500 | Schema mismatch / DB unreachable | Check Neon dashboard; confirm `?sslmode=require` in URL |
| Deploy succeeds but badge stays "offline" | `/api` folder not in repo | `git pull` and redeploy; confirm `api/` dir is committed |
| `npm run seed` errors on `gen_random_uuid` | `pgcrypto` extension missing | Neon has it by default; if custom role lacks permission, run `CREATE EXTENSION pgcrypto;` as owner |

---

## Useful commands

```bash
npm run build     # syntax-check API files (what Vercel runs)
npm run seed      # seed Neon (run once, locally)
npm run dev       # local dev server via `vercel dev` (needs Vercel CLI)
npm run lint      # syntax-check API files
```

---

## Security note

- `DATABASE_URL` is in `.gitignore` (via `.env`) and never committed.
- The Neon connection string you shared earlier is in your Vercel env vars,
  not in the repo.
- The API currently has **no authentication** — `/api/inspections` accepts
  any POST. Before going to production, add auth in `api/_db.js` (e.g.
  Vercel's Edge auth, Clerk, or a simple bearer-token check). The schema
  has a `users` table and `user_role` enum ready for this.
