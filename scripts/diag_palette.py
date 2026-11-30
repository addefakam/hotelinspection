#!/usr/bin/env python3
"""Diagnose: which Form-1 groups render a selectable value palette, and
what does each level row actually render? User reports only 'question one'
(Building Exterior) has selectable value buttons."""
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
                        hotel: { name: 'Diag Hotel', owner_name: 'O', city: 'AA', star: 4, inspector: 'I' },
                        inspectionIds: [], outstandingIssues: [], auditHistory: [] };
            hotels.push(h); saveHotels(); startConfiguredAssessment(h.id);
        }""")
        await page.wait_for_timeout(700)

        diag = await page.evaluate("""() => {
            const out = {};
            document.querySelectorAll('.crit-row[data-esagroup]').forEach(row => {
                const g = row.dataset.esagroup;
                const btns = [...row.querySelectorAll('button.rbtn')].map(b => ({
                    val: b.dataset.val || null, lvlq: b.dataset.lvlq || null, cls: b.className
                }));
                (out[g] = out[g] || []).push({ row: row.dataset.qid, btns });
            });
            return out;
        }""")
        import json
        print(json.dumps(diag.get("f1|Building Exterior", [])[:2], indent=1)[:800])
        print("---- other Form 1 groups ----")
        for g, rows in diag.items():
            if g.startswith("f1|") and g != "f1|Building Exterior":
                nbtn = [len(r["btns"]) for r in rows]
                print(f"{g:<48} rows={len(rows)} buttons per row: {nbtn}")
        await browser.close()
        print("errors:", errs[:2] or "none")

asyncio.run(main())
