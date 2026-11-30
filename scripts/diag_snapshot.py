#!/usr/bin/env python3
"""Diagnose the frozen-snapshot hypothesis: plant an inspection whose
questionnaireSnapshot was created by an OLD bank — the kind a user still
holding a pre-v3.1.5 draft sees. Question structure from that era:
levels exist ONLY in Form 1; Forms 2+ are plain yes/no rows (no value
buttons anywhere except the first group). This is exactly 'only the
first question has four buttons'... actually SIX buttons; the user's
'four' may count the visible ones."""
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
        await page.evaluate("""() => {
            const h = { id: hotelUid(), registeredAt: now(), declaredStar: 4, status: 'awaiting_assessment',
                        hotel: { name: 'Old Snapshot Hotel', owner_name: 'O', city: 'AA', star: 4, inspector: 'I' },
                        inspectionIds: [], outstandingIssues: [], auditHistory: [] };
            hotels.push(h); saveHotels(); startConfiguredAssessment(h.id);
        }""")
        await page.wait_for_timeout(600)

        # build the OLD-structure snapshot: keep entry rows; keep Form 1 level
        # rows; strip level rows from Forms 2+ (that's what pre-v3.1.5 banks
        # looked like — only Form 1 had level groups).
        planted = await page.evaluate("""() => {
            const i = inspections.find(x => x.id === currentId);
            const snap = i.questionnaireSnapshot;
            const bank = getQuestionnaireBank();
            snap.questions = snap.questions.filter(q => {
                if (q.kind === 'entry') return true;
                if (q.formNo === 1) return true;           // Form 1 keeps levels
                if (q.kind === 'level') return false;      // other forms: no level rows
                return true;                                // yes/no additional rows kept
            });
            snap.version = 'ES 3808-1:2014';
            localStorage.setItem('hotelinspection_v3_inspections', JSON.stringify(inspections));
            return { rows: snap.questions.length,
                     levelsTotal: snap.questions.filter(q => q.kind === 'level').length,
                     f1Levels: snap.questions.filter(q => q.kind === 'level' && q.formNo === 1).length };
        }""")
        print("planted old snapshot:", planted)

        await page.reload()
        await page.wait_for_timeout(700)
        await page.evaluate("() => openInspection(currentId || inspections[0].id)")
        await page.wait_for_timeout(500)

        ui = await page.evaluate("""() => {
            const groups = {};
            document.querySelectorAll('.crit-row[data-esagroup]').forEach(row => {
                const g = row.dataset.esagroup;
                groups[g] = (groups[g] || 0) + [...row.querySelectorAll('button.valbtn')].length;
            });
            return {
                meta: document.getElementById('formMeta').textContent,
                paletteGroups: Object.keys(groups),
                f1Buttons: groups['f1|Building Exterior'] || 0,
                f2Buttons: Object.keys(groups).filter(k => k.startsWith('f2|')).length
            };
        }""")
        print("UI meta:", ui["meta"])
        print("groups with palettes:", ui["paletteGroups"])
        print("Form 1 Building Exterior buttons:", ui["f1Buttons"],
              "| Form 2 groups with palettes:", ui["f2Buttons"])
        await browser.close()
        print("errors:", errs[:2] or "none")

asyncio.run(main())
