"""Runtime-test the HTML inspection app with Playwright: load it, capture
console errors, exercise new-inspection → answer criteria → submit, and
screenshot at desktop + mobile widths."""
import asyncio, os
from playwright.async_api import async_playwright

HTML = "file:///home/z/my-project/download/inspection_app.html"
OUT = "/tmp/appshots"
os.makedirs(OUT, exist_ok=True)

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        errors = []
        ctx = await browser.new_context()
        page = await ctx.new_page()
        page.on("console", lambda m: errors.append(f"{m.type}: {m.text}") if m.type in ("error","warning") else None)
        page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))

        await page.goto(HTML)
        await page.wait_for_load_state("networkidle")
        await page.wait_for_timeout(500)

        # 1. Dashboard screenshot (desktop)
        await page.set_viewport_size({"width":1280,"height":900})
        await page.screenshot(path=f"{OUT}/01-dashboard.png", full_page=True)
        print("Dashboard stats:", await page.locator('#hStatCrit').text_content(), "/",
              await page.locator('#hStatSec').text_content(), "/",
              await page.locator('#hStatMand').text_content())

        # 2. New inspection
        await page.click('text=+ New Inspection')
        await page.wait_for_timeout(400)
        await page.screenshot(path=f"{OUT}/02-new-inspection.png", full_page=True)
        # fill hotel fields
        await page.fill('[data-h="name"]', 'Lake View Hotel')
        await page.fill('[data-h="city"]', 'Hawassa')
        await page.fill('[data-h="owner"]', 'Demo Owner PLC')
        await page.fill('[data-h="inspector"]', 'A. Inspector')
        crit_count = await page.locator('.crit-row').count()
        print(f"Criterion rows rendered: {crit_count} (expect 187)")

        # 3. Answer first 5 criteria as YES (form re-renders each click, so re-query)
        async def click_result(row_idx, result):
            row = page.locator('.crit-row').nth(row_idx)
            await row.locator(f'.rbtn[data-r="{result}"]').click()

        for i in range(5):
            await click_result(i, "yes")
            await page.wait_for_timeout(80)
        await page.wait_for_timeout(300)
        await page.screenshot(path=f"{OUT}/03-answered-5.png", full_page=True)
        prog = await page.locator('#pPct').text_content()
        print("Progress after 5 yes:", prog)

        # 4. Mark a mandatory as NO -> should fail gate
        mand_row_idx = None
        rows = page.locator('.crit-row')
        cnt = await rows.count()
        for i in range(cnt):
            is_mand = await rows.nth(i).get_attribute('data-mand')
            if is_mand == '1':
                mand_row_idx = i
                break
        if mand_row_idx is not None:
            await click_result(mand_row_idx, "no")
            await page.wait_for_timeout(300)
        await page.screenshot(path=f"{OUT}/04-mandatory-fail.png", full_page=True)
        verdict = await page.locator('#scoreVerdict').text_content()
        print("Verdict after mandatory NO:", verdict)

        # 5. Undo the no, answer more yes to get a passing score
        if mand_row_idx is not None:
            await click_result(mand_row_idx, "yes")
        # answer first 120 as yes
        for i in range(120):
            row = page.locator('.crit-row').nth(i)
            btn = row.locator('.rbtn[data-r="yes"]')
            cls = await btn.get_attribute('class')
            if cls and 'sel' not in cls:
                await btn.click()
                await page.wait_for_timeout(20)
        await page.wait_for_timeout(400)
        await page.screenshot(path=f"{OUT}/05-high-score.png", full_page=True)
        score = await page.locator('#scoreVal').text_content()
        stars = await page.locator('#scoreStars').text_content()
        print("Score:", score, "Stars:", stars)

        # 6. Mobile viewport check
        await page.set_viewport_size({"width":375,"height":750})
        await page.wait_for_timeout(300)
        await page.screenshot(path=f"{OUT}/06-mobile.png", full_page=True)

        # 7. Criteria browse view
        await page.set_viewport_size({"width":1280,"height":900})
        await page.click('button:has-text("Criteria")')
        await page.wait_for_timeout(300)
        await page.screenshot(path=f"{OUT}/07-criteria-browse.png", full_page=True)
        sec_count = await page.locator('.sec-card').count()
        print("Section cards rendered:", sec_count)

        await browser.close()
        print("\nConsole errors/warnings:")
        for e in errors[:20]:
            print("  ", e)
        print(f"\nTotal console issues: {len(errors)}")
        print(f"Screenshots in {OUT}/")

asyncio.run(main())
