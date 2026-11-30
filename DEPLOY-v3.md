# Fix the deployment: the live site is serving the OLD app

## What is wrong (verified today)

Your live site **https://hotelinspection.vercel.app** is serving the
**legacy v2.0 app** — the old criteria engine with 187 questions and **no
ESA value buttons at all**. Evidence:

| Check | Live site | v3 repo (this repo) |
|---|---|---|
| Homepage HTML | byte-identical to `addefakam/hotelinspection-` (old repo) | — |
| `/esa-data.js` | **404** (file does not exist there) | 200, dataset `ES 3808-1:2014/3f5908738d44` |
| `/api/health` | 503 | JSON `ok` |
| UI strings | "Criteria set v2.0 · 187 criteria" | "ES 3808-1:2014 … Forms 0–12" |

The v3 code (value buttons on every group, corrected 20/16/12/10/8/0
rubric, content-signed cache invalidation) lives in
**github.com/addefakam/hotelinspection** — but the Vercel project is
still connected to **github.com/addefakam/hotelinspection-** (note the
trailing hyphen), the old v2 repo. Pushing to the right repo changed
nothing because Vercel never redeploys from it.

So "only question one has buttons" was never a code bug — you were
looking at the old deployment that has no buttons anywhere; the v2 form
it does show renders one dropdown-style control for the first criterion
only.

## Fix it (5 minutes, no terminal needed)

1. Open **vercel.com/dashboard** → the `hotelinspection` project →
   **Settings → Git**.
2. **Disconnect** the current Git repository (`addefakam/hotelinspection-`).
3. **Connect** the correct one: **`addefakam/hotelinspection`**
   (no trailing hyphen), branch `main`.
4. **Deployments → … (top-right menu) → Redeploy** (or just make any
   empty commit and push: `git commit --allow-empty -m "redeploy" && git push`).
5. Wait for the build to go green.

## Post-deploy checklist — verify you are on v3

1. Top bar shows the **dataset badge**: `ES 3808-1:2014/3f5908738d44`.
   (No badge = still the old v2 deploy.)
2. `https://<your-url>/esa-data.js` returns **200** with
   `"dataset_version": "ES 3808-1:2014/3f5908738d44"`.
3. Start an assessment → Form 1 shows **four** groups, each with a row of
   value buttons:
   - Building Exterior: **20 16 12 10 8 0**
   - Grounds and Gardens: **15 12 9 7 6 0**
   - Parking/Access/Signage: **20 16 12 10 8 0**
   - Safety and Security: **12 10 8 6 5 0**
   Clicking any value selects exactly that value for its group.
4. `/api/health` returns `{"ok": true, ...}` (needs `DATABASE_URL` set in
   Vercel → Settings → Environment Variables; if you only use the static
   questionnaire flow, the app works without it, but reports/inspections
   APIs will 503 like they do today).
5. If your Neon DB was seeded before v3.2, re-run the seed so the DB bank
   matches (the front-end self-heals from `esa-data.js` regardless):
   `psql "$DATABASE_URL" -f db/seed.esa.sql`

## Why it self-heals once redeployed

The bank version is content-signed (`ES 3808-1:2014/<hash>`). Any browser
holding a pre-fix bank in localStorage fails the version check on next
load and the corrected bank replaces it automatically — no cache clearing,
no user action. The topbar badge makes the active dataset version visible
at all times so a stale deploy is instantly recognizable.
