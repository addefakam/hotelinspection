# V3 — Configurable Survey Management, Bulk Import & Assessment Approval

This release upgrades the Hotel Inspection module into a fully configurable
survey system. **Nothing about scoring, classification, or questionnaires is
hardcoded** — every rule is data the System Admin can change without touching
code. Completed assessments freeze their own questionnaire snapshot, so
historical results never change when standards are updated.

## What was added

### 1. Bulk questionnaire import (System Admin)
- **Template download** — `System Console → Import & Questionnaires → Download CSV template`.
  Columns: `Question Text, Description, Category, Star Classification, Answer Type, Maximum Score, Weight, Mandatory, Requirements`.
- **One file, many stars** — rows for 1★–5★ questionnaires can be mixed in a single upload.
- **Validation before import** — per-row errors for missing fields, invalid values
  (answer type not `yes_no|text|number`, max score/weight ≤ 0), star outside 1–5,
  invalid mandatory flag, and **duplicate questions** (same text + same star).
  Errors are listed row-by-row; the import button stays disabled until the file is fixed and re-uploaded.
- **Preview** — a summary (valid/error counts, stars in file, question table) is shown before anything is saved.
- **Transactional save** — finalizing writes the whole batch at once (API: one Neon transaction).

### 2. Dynamic survey generation
- When an inspector starts an assessment, the system reads the hotel's **declared star
  classification** and loads exactly that star's questionnaire — grouped into its inspection categories.
- A star badge + snapshot version is shown on the form; an inspector cannot accidentally
  assess with another star's questionnaire.
- Every assessment **snapshots the questionnaire + thresholds** at start time
  (`questionnaireSnapshot`), so later updates never affect past assessments.

### 3. Configurable weighting & scoring
- Per question: `maxScore` (points) and `weight` (importance multiplier), plus answer type.
- Compliance % = Σ(yes → maxScore × weight) / Σ(answered, non-NA → maxScore × weight) × 100.
- Achieved points, possible points, and overall compliance are all computed live.

### 4. Configurable classification thresholds
- Per star: **minimum compliance %**, **per-category minimum scores** ("Safety" ≥ 90%…),
  and a **mandatory-requirements rule** (mandatory questions must pass regardless of score).
- Threshold evaluation returns a point-by-point verdict: overall %, each category minimum,
  mandatory gate — with human-readable failure reasons.
- Editable at any time (`System Console → Classification Thresholds`); the engine reads the values.

### 5. System Admin verification & approval
- Submitted assessments land in **Submitted for Review** → **Pending Approval**.
- The review modal shows: every answer with its earned points, weighted scores,
  threshold evaluation, failed criteria, findings/evidence, and the calculated classification.
- **Approve** (comment optional) or **Reject** (**reason required**) — rejected assessments
  return to the inspector for correction via **Reopen**.
- Only **Approved** results become official records (delete-protected). Admin, date,
  comment, and full decision history are stored per assessment (`approvalHistory` / API `assessment_decisions`).

### 6. Assessment statuses (9)
`draft · submitted_for_review · pending_approval · approved · rejected · under_warning ·
corrective_action_required · reassessment_required · compliant`
- Unresolved failed criteria stay visible; warnings are not lifted until corrective
  actions are verified and approved (existing hotel warning workflow, now fed by the v3 engine).

### 7. System Administration dashboard
`System Console` (admin-only nav) with tabs:
Import & Questionnaires · Weights & Scoring · Classification Thresholds ·
Mandatory Requirements · Approvals (with pending badge) · Compliance & Warnings · Audit & History.

### 8. Governance
- **RBAC** — admin-only nav + function-level guards on import, weights, thresholds, decisions.
- **Audit trail** — every import, threshold change, weight edit, approval and rejection is logged
  (front-end system log + hotel audit history; server-side `audit_log` / `assessment_decisions` for the API path).

## Files

| File | Role |
| --- | --- |
| `public/index.html` | Front-end: v3 survey engine + System Console (all logic data-driven) |
| `db/schema.v3_survey.sql` | Additive migration: questionnaires, categories, questions, thresholds, decisions, 9-status enum, snapshot column |
| `api/questionnaires.js` | GET bank / star questionnaire; POST validate (preview), import (transactional), thresholds; GET CSV template |
| `api/inspections.js` | v3 submissions with snapshot + weighted scoring; `?status=` filter; PATCH `:id/decision` approve/reject (reason required) |
| `scripts/test_v3_survey.py` | End-to-end Playwright suite covering the full workflow |

## Deploying the DB side

```bash
psql "$DATABASE_URL" -f db/schema.neon.sql       # base schema (existing)
psql "$DATABASE_URL" -f db/schema.v3_survey.sql  # v3 additive migration (safe to re-run)
```

The front-end is self-contained (localStorage-first, same as before); the API layer mirrors
it for multi-inspector deployments on Vercel + Neon.

## Test

```bash
python3 scripts/test_v3_survey.py   # full workflow: import → weights → thresholds → survey → submit → approve/reject → audit
```

---

# V3.1 — ESA ES 3808-1:2014 Questionnaire Replacement

The previous assessment questions (v2-derived starter bank) are **replaced** by the
official Ethiopian Standards Agency standard **ES 3808-1:2014 "Hotels — Rating
Requirements and Classification"**, implemented strictly per the document.

## What the standard says (and how it is implemented)

- **One shared bank for all stars** — quality is captured by which *level* (1–6)
  applies per criterion, not by different question sets per star.
  Level labels: 1 Outstanding · 2 Excellent · 3 Very good · 4 Good ·
  5 Satisfactory · 6 Fail.
- **13 sections** — Form 0 (the ten clause-4.1.1 entry requirements, a
  mandatory gate) + Forms 1–12 (Exterior, Bedrooms, Bathroom, Public Areas,
  Bar & Dining, General Services, Housekeeping, Additional Facilities,
  Sustainability, Kitchen, Safety & Security, Staff Facilities).
- **Level groups** — most criteria are 6-row groups (level 1 → indicative score,
  … level 6 → 0). The inspector picks exactly one level; its printed indicative
  score is earned. *Additional items* (e.g. "Telephone (5 pts)") are yes/no rows.
- **Two-section rule** — "Percentage must be scored in both Sections":
  Section 1 = Forms 1–3, Section 2 = Forms 4–12. Each is scored as a percentage
  and the grade minimum must be met in BOTH sections.
- **Grading thresholds** — 5★ ≥ 80% · 4★ ≥ 70% · 3★ ≥ 60% · 2★ ≥ 50% ·
  1★ ≥ 30% · below 30% = Basic. **Above 90% (in all measures) = 5 Star Deluxe.**
- **Entry gate** — every clause-4.1.1 entry requirement must be met for the
  hotel to be eligible for grading at all.
- **3-month remediation rule** — failed criteria get three months to remedy
  with grading suspended; failure to comply → application rejected. The rule is
  surfaced in the review modal verdicts.

## Bank contents (transcribed from the standard)

- **487 records** — every row printed in the standard: 55 numbered level groups
  (each record 1..6 with its full criterion text), 138 additional-point rows,
  the Kitchen form's numbered design rows and every facility/organization record,
  + 10 entry requirements (clause 4.1.1).
- **Full criterion texts, never shortened** — each record renders as its own
  row with its N.o / level number, the complete criterion wording from the
  document, and the exact printed indicative score.
- Every printed indicative score is transcribed exactly. Where the standard's
  printed subtotals do not match the sum of its own rows (5 forms), the
  discrepancy is recorded in `esa.computed` / `scoring.notes` and the computed
  row sums are used as denominators.
- Kitchen form: the three printed design blocks sum to 100 / 70 / 39, so the
  form is one level group with those block totals; every facility row is kept
  as a display record with its exact printed score.

## Files

| File | Role |
| --- | --- |
| `public/esa-data.js` | The full ES 3808-1:2014 dataset (`window.ESA_DATA`), auto-generated |
| `db/seed.esa.sql` | Server-side seed replacing prior bank content (idempotent) |
| `download/esa_questionnaire_import.csv` | The ESA bank in the bulk-import CSV format |
| `scripts/esa/esa_dataset.json` | Single source of truth for the generators |
| `scripts/test_esa_survey.py` | Playwright suite: bank install, level UI, two-section scoring, grade verdicts, entry gate, review modal |

## Regenerate the bank after editing the dataset

```bash
python3 scripts/build_esa_dataset.py    # esa_text.txt → esa_dataset.json
python3 scripts/build_esa_assets.py     # → esa-data.js + CSV + seed.sql
```

## Schema changes

- `questionnaires.star_level` / `questionnaire_questions.star_level` now accept **0**
  (the shared ESA bank for all stars) alongside 1–5.
- `questionnaire_questions.max_score` accepts **0** (ESA level-6 "Fail" rows score
  zero points by the standard's own design).
- The import validator (front-end and API) accepts star 0 and zero scores with the
  same rules; everything else (duplicate detection, per-row errors) unchanged.

## Test

```bash
python3 scripts/test_esa_survey.py    # ESA flow: install → levels → grading → entry gate → review
python3 scripts/test_v3_survey.py     # full v3 workflow regression (import → … → audit) on the ESA engine
```
