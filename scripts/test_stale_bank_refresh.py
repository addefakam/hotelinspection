#!/usr/bin/env python3
"""Regression test: a browser holding a STALE questionnaire bank in
localStorage (built from the pre-retranscription dataset — wrong
25/20/15/10/5/0 Form-1 rubric, old unsiged version 'ES 3808-1:2014') must
have it replaced automatically by the corrected, content-signed bank on the
next page load. This reproduces exactly what a real user's browser still
showing 'not fixed' was holding."""
import asyncio
from playwright.async_api import async_playwright

APP = "file:///home/z/my-project/hotelinspection/public/index.html"
BANK_KEY = "hotelinspection_questionnaire_bank_v3"

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        ctx = await browser.new_context()
        page = await ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))

        # 1. First load: capture the CURRENT (correct) bank so we can clone
        #    its shape, then corrupt it to mimic a pre-fix browser.
        await page.goto(APP)
        await page.wait_for_timeout(800)
        good = await page.evaluate("() => JSON.parse(localStorage.getItem('" + BANK_KEY + "'))")
        assert good and good["scoring"]["engine"] == "esa", "current bank not ESA engine"
        print("[1] current bank version:", good["version"])

        # 2. Corrupt the cached bank the way a pre-fix browser's looks:
        #    old unsiged version + invented Form-1 rubric values.
        stale = good
        # revert version to the pre-fix static string
        stale["version"] = "ES 3808-1:2014"
        # find Form-1 Building Exterior level questions and reset to the
        # invented 25/20/15/10/5/0 rubric
        fixed = 0
        wrong_vals = [25, 20, 15, 10, 5, 0]
        for st, qn in stale["questionnaires"].items():
            for cat in qn["categories"]:
                if cat["name"] != "Form 1: Building Exterior":
                    continue
                for q in cat["questions"]:
                    if q["kind"] == "level" and q["title"] == "Building Exterior":
                        q["maxScore"] = wrong_vals[q["level"] - 1]
                        q["points"] = wrong_vals[q["level"] - 1]
                        fixed += 1
        print("[2] planted stale bank: version reverted +",
              fixed, "Building Exterior rows reset to 25/20/15/10/5/0")
        await page.evaluate("b => localStorage.setItem('" + BANK_KEY + "', JSON.stringify(b))", stale)

        # 3. Reload: the app must detect the version mismatch and rebuild.
        await page.goto(APP)
        await page.wait_for_timeout(900)
        after = await page.evaluate("() => JSON.parse(localStorage.getItem('" + BANK_KEY + "'))")
        print("[3] bank version after reload:", after["version"])
        vals = []
        for st, qn in after["questionnaires"].items():
            for cat in qn["categories"]:
                if cat["name"] != "Form 1: Building Exterior":
                    continue
                for q in cat["questions"]:
                    if q["kind"] == "level" and q["title"] == "Building Exterior":
                        vals.append((q["level"], q["maxScore"]))
            break  # star 1 only
        vals.sort()
        print("[3] Building Exterior palette after reload:", [v for _, v in vals])
        assert after["version"] != "ES 3808-1:2014", "stale version survived — cache not invalidated!"
        assert [v for _, v in vals] == [20, 16, 12, 10, 8, 0], f"rubric not corrected: {vals}"

        # 4. Also verify the running app renders the corrected palette.
        #    Login and open an assessment.
        await page.fill("#loginEmail", "admin@ethiostar.gov.et")
        await page.fill("#loginPwd", "admin123")
        await page.click("#loginForm button[type='submit']")
        await page.wait_for_timeout(400)
        await page.evaluate("""() => {
            const h = { id: hotelUid(), registeredAt: now(), declaredStar: 4, status: 'awaiting_assessment',
                        hotel: { name: 'Stale Cache Hotel', owner_name: 'O', city: 'AA', star: 4, inspector: 'I' },
                        inspectionIds: [], outstandingIssues: [], auditHistory: [] };
            hotels.push(h); saveHotels(); startConfiguredAssessment(h.id);
        }""")
        await page.wait_for_timeout(800)
        ui = await page.evaluate("""() => {
            const rows = [...document.querySelectorAll('.crit-row[data-esagroup="f1|Building Exterior"]')];
            const perRow = rows.map(r => [...r.querySelectorAll('.rbtn.valbtn')].map(b => b.textContent.trim()));
            return { perRow, groups: document.querySelectorAll('.crit-row[data-esagroup]').length };
        }""")
        print("[4] UI palette per row (stale browser after reload):", ui["perRow"])
        want = ["20", "16", "12", "10", "8", "0"]
        assert ui["perRow"] == [want] * 6, f"UI not corrected: {ui['perRow']}"

        # 5. Scoring exactness: pick level 1 => 20 points.
        await page.evaluate("""() => {
            const b = [...document.querySelectorAll('.crit-row[data-esagroup="f1|Building Exterior"] .rbtn.valbtn')][0];
            b.click();
        }""")
        await page.wait_for_timeout(300)
        s = await page.evaluate("""() => {
            const i = inspections.find(x => x.id === currentId);
            const r = computeSurveyScore(i.questionnaireSnapshot.questions, i.answers);
            return r.achieved;
        }""")
        print("[5] achieved after picking level 1:", s)
        assert s == 20, f"scoring not exact: {s}"

        await browser.close()
        print("\nSTALE-BANK REFRESH TEST PASSED — old browsers self-heal")
        print("page errors:", errs[:3] or "none")

asyncio.run(main())
