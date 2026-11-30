#!/usr/bin/env python3
"""Regression: EVERY level group must render a value-palette and clicking a
value must select it. Covers all four Form-1 groups + a Form-2 group + the
additional-points rows, then verifies exact scoring. Also checks the topbar
dataset-version badge (missing on stale v2 deployments)."""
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

        # dataset badge present + content-signed
        badge = await page.evaluate(
            "() => (document.getElementById('esaBadge')||{}).textContent")
        assert badge.startswith("ES 3808-1:2014/"), f"badge: {badge!r}"
        print("[badge] dataset version:", badge)

        await page.fill("#loginEmail", "admin@ethiostar.gov.et")
        await page.fill("#loginPwd", "admin123")
        await page.click("#loginForm button[type='submit']")
        await page.wait_for_timeout(400)
        await page.evaluate("""() => {
            const h = { id: hotelUid(), registeredAt: now(), declaredStar: 4, status: 'awaiting_assessment',
                        hotel: { name: 'All Groups Hotel', owner_name: 'O', city: 'AA', star: 4, inspector: 'I' },
                        inspectionIds: [], outstandingIssues: [], auditHistory: [] };
            hotels.push(h); saveHotels(); startConfiguredAssessment(h.id);
        }""")
        await page.wait_for_timeout(700)

        picks = [
            ("f1|Building Exterior",                    20),
            ("f1|Grounds and Gardens",                   15),
            ("f1|Parking/Access/Signage/Points of Entry", 20),
            ("f1|Safety and Security",                  12),
            ("f2|Decoration",                           20),
            ("f2|Furniture",                            25),
        ]
        for group, want in picks:
            pal = await page.evaluate("""(g) => {
                const row = document.querySelector('.crit-row[data-esagroup="' + g + '"]');
                if (!row) return null;
                return [...row.querySelectorAll('button.valbtn')].map(b => b.dataset.val);
            }""", group)
            assert pal, f"no palette rendered for {group}"
            clicked = await page.evaluate("""([g, want]) => {
                const row = document.querySelector('.crit-row[data-esagroup="' + g + '"]');
                const btn = [...row.querySelectorAll('button.valbtn')].find(b => b.dataset.val === String(want));
                btn.click(); return true;
            }""", [group, want])
            await page.wait_for_timeout(150)
            sel = await page.evaluate("""(g) => {
                const rows = [...document.querySelectorAll('.crit-row[data-esagroup="' + g + '"]')];
                return rows.flatMap(r => [...r.querySelectorAll('button.sel')].map(b => b.dataset.val));
            }""", group)
            assert sel == [str(want)], f"{group}: selected {sel}, want [{want}]"
            print(f"[group] {group:<44} palette={len(pal)} picked={sel[0]}")

        # additional-points rows: Form 1 surveillance (+5) and Form 2 (+5 items)
        adds = await page.evaluate("""() => {
            const i = inspections.find(x => x.id === currentId);
            const rows = i.questionnaireSnapshot.questions.filter(q => q.kind === 'additional' && q.formNo === 1);
            rows.forEach(q => document.querySelector('.crit-row[data-qid="' + q.id + '"] button[data-r="yes"]').click());
            return rows.map(q => q.points);
        }""")
        await page.wait_for_timeout(200)
        print("[additional] Form 1 extras clicked:", adds)

        s = await page.evaluate("""() => {
            const i = inspections.find(x => x.id === currentId);
            const r = computeSurveyScore(i.questionnaireSnapshot.questions, i.answers);
            return r;
        }""")
        achieved = s["achieved"]
        expected = 20+15+20+12 + 20+25 + 5   # 4 F1 groups + 2 F2 groups + F1 additional
        print("[score] achieved:", achieved, "| expected:", expected)
        assert achieved == expected, f"scoring not exact: {achieved}"
        print("ALL GROUPS SELECTABLE — TEST PASSED")
        print("errors:", errs[:2] or "none")
        await browser.close()

asyncio.run(main())
