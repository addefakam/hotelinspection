#!/usr/bin/env python3
"""Diagnose: click a value button in EVERY Form-1 group and see whether the
selection actually lands (answer recorded + UI shows selected)."""
import asyncio
from playwright.async_api import async_playwright

APP = "file:///home/z/my-project/hotelinspection/public/index.html"

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        ctx = await browser.new_context()
        page = await ctx.new_page()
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
                        hotel: { name: 'Click Hotel', owner_name: 'O', city: 'AA', star: 4, inspector: 'I' },
                        inspectionIds: [], outstandingIssues: [], auditHistory: [] };
            hotels.push(h); saveHotels(); startConfiguredAssessment(h.id);
        }""")
        await page.wait_for_timeout(700)

        for group, want in [
            ("f1|Building Exterior", 20), ("f1|Grounds and Gardens", 15),
            ("f1|Parking/Access/Signage/Points of Entry", 20),
            ("f1|Safety and Security", 12),
        ]:
            sel = await page.evaluate("""([g, want]) => {
                const row = document.querySelector('.crit-row[data-esagroup="' + g + '"]');
                const btn = [...row.querySelectorAll('button.valbtn')].find(b => b.dataset.val === String(want));
                if (!btn) return { error: 'button ' + want + ' not found',
                                   have: [...row.querySelectorAll('button.valbtn')].map(b=>b.dataset.val) };
                btn.click();
                return { clicked: btn.dataset.lvlq };
            }""", [group, want])
            await page.wait_for_timeout(250)
            got = await page.evaluate("""(g) => {
                const rows = [...document.querySelectorAll('.crit-row[data-esagroup="' + g + '"]')];
                const selBtn = rows.flatMap(r => [...r.querySelectorAll('button.sel')]).map(b => b.dataset.val || b.textContent.trim());
                const rowSel = rows.map(r => r.className);
                return { selBtn, rowSel };
            }""", group)
            print(f"{group:<45} click={sel.get('clicked') or sel} -> selBtn={got['selBtn']}")

        # answers in state
        ans = await page.evaluate("""() => {
            const i = inspections.find(x => x.id === currentId);
            return Object.entries(i.answers).filter(([k,v]) => v.value === 'yes').map(([k,v]) => k);
        }""")
        print("recorded yes-answers:", ans)
        await browser.close()
        print("errors:", errs[:3] or "none")

asyncio.run(main())
