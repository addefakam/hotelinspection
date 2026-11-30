#!/usr/bin/env python3
"""Re-diagnose with the REAL storage key (ethiostar_inspections_v2):
plant a draft inspection whose snapshot has the OLD structure (level rows
only in Form 1; Forms 2+ are plain rows) — exactly what a user with a
pre-v3.1.5 draft sees: value buttons on the FIRST question only."""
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

        planted = await page.evaluate("""() => {
            const i = inspections.find(x => x.id === currentId);
            const snap = i.questionnaireSnapshot;
            snap.questions = snap.questions.filter(q => {
                if (q.kind === 'entry') return true;
                if (q.formNo === 1) return true;         // Form 1 keeps its level rows
                if (q.kind === 'level') return false;    // old bank: no level rows beyond Form 1
                return true;
            });
            snap.version = 'ES 3808-1:2014';               // old unsigned version
            persist();                                      // real key ethiostar_inspections_v2
            return { rows: snap.questions.length,
                     levels: snap.questions.filter(q=>q.kind==='level').length };
        }""")
        print("planted (REAL key):", planted)

        await page.reload()
        await page.wait_for_timeout(800)
        await page.evaluate("() => show('inspections') || true")
        await page.evaluate("""() => {
            // open the planted draft directly
            const i = inspections.find(x => (x.questionnaireSnapshot||{}).version === 'ES 3808-1:2014');
            openInspection(i.id);
        }""")
        await page.wait_for_timeout(600)

        ui = await page.evaluate("""() => {
            const groups = {};
            document.querySelectorAll('.crit-row[data-esagroup]').forEach(row => {
                const g = row.dataset.esagroup;
                groups[g] = (groups[g] || 0) + [...row.querySelectorAll('button.valbtn')].length;
            });
            return {
                version: (inspections.find(x=>x.id===currentId).questionnaireSnapshot||{}).version,
                rows: inspections.find(x=>x.id===currentId).questionnaireSnapshot.questions.length,
                paletteGroups: Object.keys(groups),
                f1Buttons: groups['f1|Building Exterior'] || 0,
                f2Plus: Object.keys(groups).filter(k => !k.startsWith('f1|')).length
            };
        }""")
        print("snapshot version:", ui["version"], "| rows:", ui["rows"])
        print("groups with palettes:", ui["paletteGroups"][:6], "...")
        print("f1|Building Exterior buttons:", ui["f1Buttons"])
        print("Form 2+ groups with palettes:", ui["f2Plus"])
        if ui["f2Plus"] == 0 and ui["f1Buttons"] >= 4:
            print("\\n>>> SYMPTOM REPRODUCED: only the first question (group) has value buttons <<<")
        await browser.close()
        print("errors:", errs[:2] or "none")

asyncio.run(main())
