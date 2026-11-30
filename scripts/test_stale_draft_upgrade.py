#!/usr/bin/env python3
"""Regression test for the stale-draft-snapshot upgrade:
1. Plant a DRAFT inspection whose snapshot has the OLD structure (level rows
   only in Form 1, old unsigned version) + one recorded answer.
2. Reload. The draft must be re-frozen to the current dataset: all groups
   get value palettes, the answer survives, scoring works.
3. A SUBMITTED inspection's snapshot must stay frozen (audit integrity)."""
import asyncio
from playwright.async_api import async_playwright

APP = "file:///home/z/my-project/hotelinspection/public/index.html"

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await (await browser.new_context()).new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        await page.goto(APP)
        await page.wait_for_timeout(700)
        await page.fill("#loginEmail", "admin@ethiostar.gov.et")
        await page.fill("#loginPwd", "admin123")
        await page.click("#loginForm button[type='submit']")
        await page.wait_for_timeout(400)

        # two hotels → one DRAFT (old snapshot), one SUBMITTED (old snapshot)
        ids = await page.evaluate("""() => {
            const out = [];
            function mk(name, status){
                const h = { id: hotelUid(), registeredAt: now(), declaredStar: 4, status: 'awaiting_assessment',
                            hotel: { name, owner_name: 'O', city: 'AA', star: 4, inspector: 'I' },
                            inspectionIds: [], outstandingIssues: [], auditHistory: [] };
                hotels.push(h); saveHotels(); startConfiguredAssessment(h.id);
                const i = inspections[0];
                if (status !== 'draft'){ i.status = status; }
                out.push(i.id);
            }
            mk('Old Draft Hotel', 'draft');
            mk('Old Submitted Hotel', 'submitted');
            const refIds = out.slice();
            // age BOTH snapshots to the old structure (levels only in Form 1)
            inspections.forEach(i => {
                if (!refIds.includes(i.id) || !i.questionnaireSnapshot) return;
                const snap = i.questionnaireSnapshot;
                snap.questions = snap.questions.filter(q => {
                    if (q.kind === 'entry') return true;
                    if (q.formNo === 1) return true;
                    if (q.kind === 'level') return false;
                    return true;
                });
                snap.version = 'ES 3808-1:2014';
            });
            // record an answer on the draft (Form 1 level 1: Building Exterior)
            const d = inspections.find(x => x.id === refIds[0] && x.status === 'draft') || inspections.find(x => x.id === refIds[0]);
            const q = d.questionnaireSnapshot.questions.find(x => x.formNo === 1 && x.kind === 'level' && x.level === 1);
            d.answers[q.id] = { value: 'yes' };
            persist();
            return refIds;
        }""")
        await page.wait_for_timeout(300)
        draft_id, submitted_id = ids
        print("planted ids:", ids)

        # reload → upgrade must fire
        await page.reload()
        await page.wait_for_timeout(900)

        state = await page.evaluate("""(ids) => {
            const d = inspections.find(x => x.id === ids[0]);
            const s = inspections.find(x => x.id === ids[1]);
            return {
                draftVer: d.questionnaireSnapshot.version,
                draftRows: d.questionnaireSnapshot.questions.length,
                draftLevelsF2: d.questionnaireSnapshot.questions.filter(q => q.kind === 'level' && q.formNo === 2).length,
                draftAnswers: Object.keys(d.answers).length,
                submVer: s.questionnaireSnapshot.version,
                submRows: s.questionnaireSnapshot.questions.length,
                submLevelsF2: s.questionnaireSnapshot.questions.filter(q => q.kind === 'level' && q.formNo === 2).length
            };
        }""", ids)
        print("after reload:", state)
        assert state["draftVer"].startswith("ES 3808-1:2014/"), "draft not upgraded to signed version"
        assert state["draftLevelsF2"] > 0, "draft still missing Form 2 level groups"
        assert state["draftAnswers"] == 1, f"draft answers lost: {state['draftAnswers']}"
        assert state["submVer"] == "ES 3808-1:2014", "submitted snapshot was touched!"
        assert state["submLevelsF2"] == 0, "submitted snapshot changed structure!"

        # UI check: open the draft — every Form 1 group AND Form 2 groups must
        # now render palettes; the preserved answer must show as selected.
        await page.evaluate("(id) => openInspection(id)", draft_id)
        await page.wait_for_timeout(500)
        ui = await page.evaluate("""() => {
            const rows = {};
            document.querySelectorAll('.crit-row[data-esagroup]').forEach(row => {
                const g = row.dataset.esagroup;
                (rows[g] = rows[g] || []).push([...row.querySelectorAll('button.valbtn')].map(b => b.dataset.val).length);
            });
            const sel = [...document.querySelectorAll('button.valbtn.sel')].map(b => b.dataset.val);
            return { groups: Object.keys(rows).length,
                     f1: rows['f1|Building Exterior'] || [],
                     f2: rows['f2|Decoration'] || [],
                     selected: sel };
        }""")
        print("UI:", ui)
        assert ui["groups"] > 40, f"not all groups render palettes: {ui['groups']}"
        # every row of a group carries the full 6-button palette
        assert ui["f1"] == [6] * 6, f"f1 per-row palette: {ui['f1']}"
        assert ui["f2"] == [6] * 6, f"f2 per-row palette: {ui['f2']}"
        assert ui["selected"] == ["20"] * 6, f"preserved answer not selected on every row: {ui['selected']}"

        # scoring with the preserved answer
        sc = await page.evaluate("""(id) => {
            const i = inspections.find(x => x.id === id);
            return computeSurveyScore(i.questionnaireSnapshot.questions, i.answers).achieved;
        }""", draft_id)
        print("score with preserved answer:", sc)
        assert sc == 20, f"scoring wrong after upgrade: {sc}"

        print("\nSTALE DRAFT-SNAPSHOT UPGRADE TEST PASSED")
        print("errors:", errs[:2] or "none")
        await browser.close()

asyncio.run(main())
