#!/usr/bin/env python3
"""Regression tests for v3.2.5:
1. NO row anywhere shows 'mandatory mandatory' (double badge).
2. Porterage level-4 row label reads 'of max 15 pts' (the GROUP's documented
   max), not the row's own 7 — the user's quoted example.
3. Every palette value on every group ≤ that group's documented max.
4. HARD CAP: clicking a value above the documented max is refused;
   computeSurveyScore clamps a forged/legacy answer to the group max.
5. Score chip shows '7 / 15 pts' on the Porterage level-4 row."""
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

        # register + start a 4-star assessment (Form 6 = General Services)
        await page.evaluate("""() => {
            const h = { id: hotelUid(), registeredAt: now(), declaredStar: 4, status: 'awaiting_assessment',
                        hotel: { name: 'Max Cap Hotel', owner_name: 'O', city: 'AA', star: 4, inspector: 'I' },
                        inspectionIds: [], outstandingIssues: [], auditHistory: [] };
            hotels.push(h); saveHotels(); startConfiguredAssessment(h.id);
        }""")
        await page.wait_for_timeout(800)

        # 1. no row has TWO badge elements (the user-visible "mandatory mandatory")
        dbl = await page.evaluate("""() => {
            const rows = [...document.querySelectorAll('.crit-row')];
            const bad = rows.filter(r => [...r.querySelectorAll('.badge-mand')].length > 1);
            return { rows: rows.length,
                     badges: document.querySelectorAll('.badge-mand').length,
                     bad: bad.length,
                     adjacent: document.getElementById('criteriaForm').innerHTML.includes('mandatory</span> <span class=\\"badge badge-mand\\">mandatory') };
        }""")
        print("[1] double-badge check:", dbl)
        assert dbl["bad"] == 0 and not dbl["adjacent"], "double 'mandatory' badge still present"

        # 2. Porterage level-4 label: '7 of max 15 pts'
        label = await page.evaluate("""() => {
            const rows = [...document.querySelectorAll('.crit-row[data-esagroup="f6|Porterage"]')];
            const r4 = rows.find(r => r.querySelector('.crit-num') && r.querySelector('.crit-num').textContent.trim() === '4');
            return { sub: r4 ? r4.querySelector('.crit-text .en:last-of-type')?.textContent : null,
                     chip: r4 ? r4.querySelector('.pill')?.textContent : null,
                     buttons: r4 ? [...r4.querySelectorAll('button.valbtn')].map(b => b.dataset.val) : null };
        }""")
        print("[2] Porterage lvl4:", label)
        assert label["sub"] and "7 of max 15 pts" in label["sub"], f"label wrong: {label['sub']}"
        assert label["chip"].strip() == "7 / 15 pts", f"chip wrong: {label['chip']}"
        assert label["buttons"] == ["15", "12", "9", "7", "6", "0"], f"palette: {label['buttons']}"

        # 3. every palette value ≤ its group's documented max
        caps = await page.evaluate("""() => {
            const out = [];
            document.querySelectorAll('.crit-row[data-esagroup]').forEach(row => {
                const g = row.dataset.esagroup;
                if (out.find(o => o.g === g)) return;
                const vals = [...row.querySelectorAll('button.valbtn')].map(b => Number(b.dataset.val));
                const snap = inspections.find(x => x.id === currentId).questionnaireSnapshot;
                const grpQs = snap.questions.filter(q => q.kind === 'level' && esaGroupKey(q) === g);
                const docMax = Math.max(...grpQs.map(q => q.max_points ?? q.points ?? 0));
                out.push({ g, max: Math.max(...vals), docMax });
            });
            return out;
        }""")
        viol = [c for c in caps if c["max"] > c["docMax"]]
        print(f"[3] palette ≤ documented max: {len(caps)} groups, violations: {len(viol)}")
        assert not viol, f"values above documented max: {viol[:3]}"

        # 4a. click cap: a forged button with value > max is refused
        forged = await page.evaluate("""() => {
            const row = document.querySelector('.crit-row[data-esagroup="f6|Porterage"]');
            const btn = [...row.querySelectorAll('button.valbtn')][0];   // the 15 button
            btn.dataset.val = '99'; btn.dataset.lvlq = btn.dataset.lvlq; // forge label only
            const qid = btn.dataset.lvlq;
            // simulate a crafted answer directly (legacy/forged path)
            const i = inspections.find(x => x.id === currentId);
            i.answers[qid] = { value: 'yes', points: 99 };
            const r = computeSurveyScore(i.questionnaireSnapshot.questions, i.answers);
            return { achieved: r.achieved, qid };
        }""")
        print("[4a] forged 99-pt answer on 15-max group → achieved:", forged["achieved"])
        assert forged["achieved"] == 15, f"cap not enforced in scoring: {forged['achieved']}"

        # 4b. click cap: the real click path refuses values above the group max
        clicked = await page.evaluate("""() => {
            const i = inspections.find(x => x.id === currentId);
            i.answers = {};   // reset
            const row = document.querySelector('.crit-row[data-esagroup="f6|Porterage"]');
            const btn = [...row.querySelectorAll('button.valbtn')][0];
            btn.dataset.val = '99';
            // the button's data-lvlq points at the level-1 row (15 pts) — click it:
            btn.click();
            return Object.keys(i.answers).length;
        }""")
        await page.wait_for_timeout(200)
        state = await page.evaluate("""() => {
            const i = inspections.find(x => x.id === currentId);
            return { picked: Object.keys(i.answers).length };
        }""")
        print("[4b] after click of forged '99' value → answers:", state)
        # the click selects level 1 at its true rubric value 15 (button label is cosmetic),
        # then scoring awards 15, never 99
        sc = await page.evaluate("""() => {
            const i = inspections.find(x => x.id === currentId);
            return computeSurveyScore(i.questionnaireSnapshot.questions, i.answers).achieved;
        }""")
        assert sc == 15, f"click-path score {sc}, want 15"
        print("[4b] click-path score after forged value:", sc, "(capped to 15)")

        print("\nMAX-CAP + SINGLE-BADGE TEST PASSED")
        print("errors:", errs[:2] or "none")
        await browser.close()

asyncio.run(main())
