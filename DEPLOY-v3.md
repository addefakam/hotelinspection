# Fix the deployment: the live site is serving the OLD app

## v3.2.5 — single 'mandatory' badge + documented-maximum cap

Every row shows at most ONE 'mandatory' badge (no more 'mandatory
mandatory'), level rows state the GROUP's documented maximum ('7 of
max 15 pts' · chip '7 / 15 pts'), and no value can ever be selected,
rendered, or scored above the group's documented maximum — a forged or
legacy answer is clamped to the max at scoring time.

## v3.2.4 — full palette on EVERY question row

Every level row of a group now renders the group's FULL value palette
(e.g. 20/16/12/10/8/0) — previously only the first row of a group had
the buttons and other rows a single button. Clicking a value on ANY
row selects that level for the whole group.

## v3.2.3 — stale drafts auto-upgrade ("only the first question has buttons")

If the site shows the right commit but an old assessment still renders
buttons on only the first question: that assessment was **started under
the old bank**. Its questionnaire was frozen into the inspection record
at start, and drafts never refreshed — even after the bank itself
self-healed (v3.2.1).

v3.2.3 fixes this: on every load, any **draft** whose snapshot version
differs from the current dataset is automatically re-frozen from the
current bank, and recorded answers carry over by question id.
Submitted/approved assessments are never altered (audit integrity).

So after redeploying v3.2.3, simply open the old draft — it will show
value buttons on **every** group.

## What is wrong with the deployment (verified)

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
4. **Deployments → … (top-right menu) → Redeploy** (or push an empty
   commit: `git commit --allow-empty -m "redeploy" && git push`).
5. If the build fails, open its **Build Logs** — the most likely error
   is `@neondatabase/serverless` failing to install; if so, delete
   `package-lock.json` from the repo, commit, and redeploy again.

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
4. Open an **old draft** assessment → it now shows buttons on every group
   too (v3.2.3 auto-upgrades stale drafts; answers preserved).
5. `/api/health` returns `{"ok": true, ...}` (needs `DATABASE_URL` set in
   Vercel → Settings → Environment Variables; the static questionnaire
   flow works without it, but reports/inspections APIs will 503).
6. If your Neon DB was seeded before v3.2, re-run the seed so the DB bank
   matches (the front-end self-heals from `esa-data.js` regardless):
   `psql "$DATABASE_URL" -f db/seed.esa.sql`

## Why it self-heals once redeployed

The bank version is content-signed (`ES 3808-1:2014/<hash>`). Any browser
holding a pre-fix bank in localStorage fails the version check on next
load and the corrected bank replaces it automatically. Stale DRAFT
assessments are re-frozen from the current bank on load with answers
preserved. The topbar badge makes the active dataset version visible at
all times so a stale deploy is instantly recognizable.
