# Deployment Guide — Ethio Star Hotel Inspection System

A practical, step-by-step guide to wiring the prototype HTML app to a real
**PostgreSQL + Vercel** backend. The deliverables in this folder are structured
so that the database schema, the criteria data, and the front-end are each
independent layers you can stand up separately.

---

## What's in this folder

| File | Purpose |
|------|---------|
| `inspection_app.html` | **Working prototype** — the full inspection UI, self-contained (open in any browser). Uses `localStorage` to simulate the DB. All 187 corrected criteria are embedded. |
| `criteria_corrected.xlsx` | The corrected criteria dataset as a reviewable spreadsheet (4 sheets: Overview, Criteria, Sections, Scoring Rules). |
| `schema.sql` | Raw PostgreSQL DDL — tables, enums, indexes, triggers, RLS, and the `compute_inspection_score()` function. Run with `psql`. |
| `seed_v2.sql` | Seed data — criteria set v2.0 (24 sections, 187 criteria), star thresholds, demo users + hotel. Idempotent. |
| `schema.prisma` | Prisma schema mirroring `schema.sql` — for the Next.js ORM layer. |

---

## Architecture (target state on Vercel)

```
┌──────────────────────────────────────────────────────────────┐
│  Browser (inspector's laptop / phone)                        │
│   • Next.js app (React + Tailwind + shadcn/ui)               │
│   • Offline-first: SQLite cache, delta-sync on reconnect     │
└──────────────────────────────────────────────────────────────┘
                          │  HTTPS
                          ▼
┌──────────────────────────────────────────────────────────────┐
│  Vercel                                                      │
│   • Next.js API routes (Edge / Node)                         │
│   • Prisma Client (connection pooler)                        │
│   • Auth: NextAuth / Keycloak (RBAC + MFA for director)      │
│   • PDF generation: headless Chromium / ReportLab            │
└──────────────────────────────────────────────────────────────┘
                          │  pooled connection (pgBouncer)
                          ▼
┌──────────────────────────────────────────────────────────────┐
│  Vercel Postgres (Neon) — PostgreSQL 15                      │
│   • schema.sql tables + RLS policies                         │
│   • criteria_sets / criteria (versioned rules)               │
│   • inspections / inspection_items (append-only after submit)│
│   • compute_inspection_score() SQL function                  │
└──────────────────────────────────────────────────────────────┘
```

---

## Phase 1 — Database (30 minutes)

### 1.1 Provision Vercel Postgres

1. In the Vercel dashboard → **Storage** → **Create Database** → **Postgres (Neon)**.
2. Pick the region closest to your users (for Ethiopia, `sin1` Singapore or
   `fra1` Frankfurt are the nearest available; for in-country hosting see
   §5 "Data sovereignty" below).
3. Once created, Vercel auto-injects these env vars into every project:
   - `POSTGRES_URL` — pooled connection (use this in the app at runtime)
   - `POSTGRES_URL_NON_POOLING` — direct connection (use for migrations)
   - `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_HOST`, etc.

### 1.2 Apply the schema

From your local machine (with the Vercel CLI linked to the project):

```bash
# pull the connection string (direct, non-pooled for DDL)
vercel env pull .env.local

# apply schema
psql "$POSTGRES_URL_NON_POOLING" -f schema.sql

# load the criteria seed (187 items, 24 sections, thresholds, demo data)
psql "$POSTGRES_URL_NON_POOLING" -f seed_v2.sql
```

The final `SELECT` in `seed_v2.sql` should print:

```
   t        |   n
------------+-----
 criteria_sets |   1
 sections      |  24
 criteria      | 187
 star_thresholds | 2
```

### 1.3 Verify the scoring function

```sql
-- create a throwaway inspection and check the engine
SELECT compute_inspection_score(
  (SELECT id FROM inspections LIMIT 1)
);
-- returns: (mandatory_passed, weighted_score, recommended_star)
```

---

## Phase 2 — Next.js + Prisma layer

### 2.1 Scaffold

```bash
npx create-next-app@latest ethio-star --typescript --tailwind --app
cd ethio-star
npm i prisma @prisma/client @auth/prisma-adapter
npm i -D @types/node
npx prisma init
```

### 2.2 Drop in the schema

Copy `schema.prisma` from this folder to `prisma/schema.prisma`. Then:

```bash
# set the env vars Vercel gave you (in .env or via vercel env)
echo 'DATABASE_URL="postgresql://...pooled..."' >> .env
echo 'DIRECT_URL="postgresql://...non-pooled..."' >> .env

npx prisma migrate dev --name init
npx prisma db seed   # optional — reuse the SQL seed via prisma's seed hook
npx prisma generate
npx prisma studio    # browse the data at localhost:5555
```

> **Note:** Prisma migrate and the raw `schema.sql` are two ways to create the
> same schema. Use **one**. If you already ran `schema.sql` by hand (Phase 1),
> run `npx prisma db pull` to introspect it and generate the client from the
> live DB instead of re-migrating.

### 2.3 A minimal API route

`app/api/inspections/route.ts`:

```ts
import { NextRequest, NextResponse } from 'next/server';
import { prisma } from '@/lib/prisma';
import { getServerSession } from 'next-auth';

export async function POST(req: NextRequest) {
  const session = await getServerSession();
  if (!session) return NextResponse.json({ error: 'unauthorized' }, { status: 401 });

  const body = await req.json();
  const insp = await prisma.inspection.create({
    data: {
      hotelId: body.hotelId,
      inspectorId: session.user.id,
      criteriaSetId: body.criteriaSetId,
      inspectionDate: new Date(body.date),
      status: 'draft',
    },
  });
  return NextResponse.json(insp, { status: 201 });
}
```

The scoring is done in SQL (`compute_inspection_score`) so the API stays thin —
on submit, call the function and persist the result:

```ts
await prisma.$queryRaw`SELECT * FROM compute_inspection_score(${inspId})`;
```

---

## Phase 3 — Migrate the prototype UI to Next.js

The HTML prototype (`inspection_app.html`) is the **complete interaction
specification**. To port it to Next.js + React:

1. **Keep the data shape identical** — `criteria_corrected.json` (in
   `scripts/`) is the canonical source. In production, fetch it from
   `/api/criteria?version=2.0` which reads from the `criteria` table.
2. **Replace the `localStorage` calls** with `fetch('/api/inspections/:id')`
   and `PUT`/`PATCH` for autosave. The autosave debouncer in the prototype
   (every input → `persist()`) maps 1:1 to a debounced API call.
3. **Port the scoring** — the JS `computeScore()` in the prototype mirrors the
   SQL `compute_inspection_score()` exactly. Show the live client-side score
   for instant feedback, then confirm with the server-side SQL result on submit.
4. **Split components** — `Dashboard`, `InspectionList`, `InspectionForm`,
   `CriteriaBrowse`, `ScorePanel`, `CriterionRow`. The HTML/CSS in the
   prototype is already component-shaped; lift each block into a `.tsx`.
5. **Auth** — wrap `InspectionForm` in a server-component check that
   `session.user.role` is `inspector` or above; gate the Submit button by
   `status === 'draft'`.

---

## Phase 4 — Deploy to Vercel

```bash
vercel link
vercel --prod
```

Vercel auto-detects Next.js. Make sure these env vars are set in the project
settings (Production + Preview + Development):

| Var | Value |
|-----|-------|
| `DATABASE_URL` | the pooled `POSTGRES_URL` |
| `DIRECT_URL` | the non-pooled `POSTGRES_URL_NON_POOLING` |
| `NEXTAUTH_SECRET` | `openssl rand -base64 32` |
| `NEXTAUTH_URL` | `https://your-app.vercel.app` |

The first deploy runs `prisma generate` automatically (add a
`postinstall` script: `"postinstall": "prisma generate"`).

---

## Phase 5 — Production hardening (before going live)

| Concern | Action |
|---------|--------|
| **Data sovereignty** | Government inspection data should not leave the country. If Vercel's regions don't include an in-country endpoint, self-host on an Ethio Telecom / local cloud VM with Docker Compose (Postgres + the Next.js app + Keycloak). The same `schema.sql` and `schema.prisma` apply unchanged. |
| **Backups** | Daily `pg_dump` + WAL archiving to a second region; quarterly restore drill. |
| **Auth** | Replace the demo bcrypt hashes in `seed_v2.sql` before launch. Use Keycloak for the director role with MFA enforced. |
| **RLS** | The `inspections` policies in `schema.sql` are sketched; flesh out per-role policies for `hotels`, `inspection_items`, `certificates` before enabling `FORCE ROW LEVEL SECURITY` in production. |
| **Audit** | Every state change should write to `audit_log`. Wrap API routes in a middleware that does this. |
| **Offline** | The prototype is online-only. For field use, add a service worker + IndexedDB cache and a sync queue; the data model already supports delta-sync (UUIDs + append-only items). |
| **PDF** | Generate the official bilingual certificate from a `Certificate` row using ReportLab or `@react-pdf/renderer`, so the digital record and the printable certificate never diverge. |
| **Rate limits** | Vercel's edge limits apply; for the write-heavy autosave endpoint, debounce client-side (the prototype already does) and consider upserting rather than patching. |

---

## Quick start (try the prototype now, no setup)

```bash
# just open it
open download/inspection_app.html        # macOS
xdg-open download/inspection_app.html    # Linux
start download/inspection_app.html       # Windows
```

The prototype runs entirely in the browser — create an inspection, answer
criteria, watch the live score and star recommendation update, and submit. All
state is in `localStorage`, so refreshing keeps your work. To reset, clear
site data for the file URL.

---

## File-level cheat sheet

| You want to... | Use |
|----------------|-----|
| Review the corrected criteria | `criteria_corrected.xlsx` |
| Stand up the database | `schema.sql` then `seed_v2.sql` |
| Build the ORM layer | `schema.prisma` + `prisma migrate` |
| See the app in action | `inspection_app.html` (open in browser) |
| Re-generate any of these | scripts under `/home/z/my-project/scripts/` |
