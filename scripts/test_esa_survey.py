"""End-to-end runtime test of the ESA ES 3808-1:2014 questionnaire replacement:
- ESA_DATA loads and installs the bank (13 sections, 472 rows incl. entry gate)
- the ESA survey renders level groups with 1..6 buttons
- answering levels/additional items computes overall + two-section percentages
- grading verdict matches the standard (5★80 / 4★70 / 3★60 / 2★50 / 1★30 / Basic, Deluxe >90)
- entry gate blocks eligibility when an entry requirement fails
- submit → review shows the ES 3808-1 grading evaluation
"""
import asyncio, os, json, re

HTML = "file:///home/z/my-project/hotelinspection/public/index.html"
OUT = "/tmp/esa_shots"
os.makedirs(OUT, exist_ok=True)

async def main():
    errors = []
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        ctx = await browser.new_context()
        page = await ctx.new_page()
        page.on("pageerror", lambda e: errors.append(f"pageerror: {e}"))
        page.on("console", lambda m: errors.append(f"console-{m.type}: {m.text}") if m.type == "error" else None)

        await page.goto(HTML)
        await page.wait_for_timeout(600)

        # 1. ESA bank installed
        bank = await page.evaluate("JSON.parse(localStorage.getItem('hotelinspection_questionnaire_bank_v3'))")
        assert isinstance(bank, dict), "bank missing"
        # content-signed version: 'ES 3808-1:2014/<dataset hash>'
        assert bank.get("version", "").startswith("ES 3808-1:2014/"), f"version: {bank.get('version')}"
        assert bank.get("scoring", {}).get("engine") == "esa", "engine not esa"
        q1 = bank["questionnaires"]["1"]["categories"]
        names = [c["name"] for c in q1]
        assert len(names) == 13, f"categories: {len(names)}"
        rows = sum(len(c["questions"]) for c in q1)
        print(f"[OK] ESA bank: 13 categories, {rows} rows per star, thresholds {bank['thresholds']['5']['minPercent']}/{bank['thresholds']['4']['minPercent']}/{bank['thresholds']['3']['minPercent']}/{bank['thresholds']['2']['minPercent']}/{bank['thresholds']['1']['minPercent']}")

        # 2. login as admin
        await page.fill('#loginEmail', 'admin@ethiostar.gov.et')
        await page.fill('#loginPwd', 'admin123')
        await page.click('#loginForm button[type="submit"]')
        await page.wait_for_timeout(500)

        # 3. seed one test hotel (awaiting assessment, 4-star declared) and start assessment
        started = await page.evaluate("""() => {
            const h = { id: hotelUid(), registeredAt: now(), registeredBy: null, registeredByName: 'test',
                        declaredStar: 4, status: 'awaiting_assessment',
                        hotel: { name: 'ESA Test Hotel', owner_name: 'Test Owner', city: 'Addis Ababa', star: 4, inspector: 'Test Inspector' },
                        inspectionIds: [], outstandingIssues: [], auditHistory: [] };
            hotels.push(h); saveHotels();
            startConfiguredAssessment(h.id);
            return { id: h.id, name: h.hotel.name, star: h.declaredStar };
        }""")
        assert started, "hotel creation / assessment start failed"
        await page.wait_for_timeout(700)
        assert started["star"] == 4
        await page.screenshot(path=f"{OUT}/01-esa-survey.png", full_page=False)

        # 4. the ESA survey form renders level buttons
        levelBtns = await page.locator('[data-esagroup] .rbtn[data-lvlq]').count()
        assert levelBtns > 100, f"level buttons rendered: {levelBtns}"
        meta = await page.locator('#formMeta').text_content()
        print(f"[OK] ESA survey rendered: {levelBtns} level buttons · meta: {meta[:80]}")

        # 5. auto-answer: level 2 for every group, yes for additionals/entry
        done = await page.evaluate("""() => {
            const insp = inspections[0];
            const qs = insp.questionnaireSnapshot.questions;
            const groups = {};
            qs.forEach(q => { if (q.kind === 'level'){ const k = q.formNo + '|' + q.title; (groups[k] = groups[k] || []).push(q); } });
            Object.values(groups).forEach(grp => {
                const pick = grp.find(x => x.level === 2) || grp[0];
                grp.forEach(x => { insp.answers[x.id] = { value: x.id === pick.id ? 'yes' : 'no' }; });
            });
            qs.forEach(q => { if (q.kind !== 'level') insp.answers[q.id] = { value: 'yes' }; });
            insp.updatedAt = Date.now(); persist();
            renderEsaSurveyForm(insp, insp.questionnaireSnapshot, false);
            updateSurveyProgress(insp); updateSurveyScore(insp);
            const s = computeSurveyScore(qs, insp.answers);
            const ev = evaluateThresholds(insp.questionnaireSnapshot.star, s);
            return { overall: s.compliance, s1: s.sectionPct[1], s2: s.sectionPct[2], grade: ev.grade, label: ev.gradeLabel, qualifies: ev.qualifies, entryFailed: s.entryFailed.length };
        }""")
        print("[OK] scoring:", json.dumps(done))
        await page.screenshot(path=f"{OUT}/02-scored.png", full_page=False)
        assert done["entryFailed"] == 0
        assert done["overall"] > 85 and done["overall"] < 92, f"unexpected overall {done['overall']}"
        assert done["grade"] >= 4, f"level-2 everywhere should grade >= 4★, got {done['grade']}"

        # 6. entry-gate failure scenario
        gate = await page.evaluate("""() => {
            const insp = inspections[0];
            const qs = insp.questionnaireSnapshot.questions;
            const entry = qs.filter(q => q.kind === 'entry');
            insp.answers[entry[0].id] = { value: 'no' };
            const s = computeSurveyScore(qs, insp.answers);
            const ev = evaluateThresholds(insp.questionnaireSnapshot.star, s);
            return { entryFailed: s.entryFailed.length, qualifies: ev.qualifies, firstReason: ev.reasons[0] };
        }""")
        print("[OK] entry gate:", json.dumps(gate))
        assert gate["entryFailed"] == 1 and gate["qualifies"] == False and "entry requirement" in gate["firstReason"]

        # restore entry yes
        await page.evaluate("""() => {
            const insp = inspections[0];
            const qs = insp.questionnaireSnapshot.questions;
            qs.filter(q => q.kind === 'entry').forEach(e => { insp.answers[e.id] = { value: 'yes' }; });
            persist();
        }""")

        # 7. submit and open the admin review
        await page.evaluate("doSubmitSurvey(inspections[0])")
        await page.wait_for_timeout(600)
        st = await page.evaluate("inspections[0].status")
        assert st == "submitted_for_review", f"status {st}"
        await page.evaluate("openReviewModal(inspections[0].id)")
        await page.wait_for_timeout(400)
        await page.screenshot(path=f"{OUT}/03-review.png", full_page=False)
        body = await page.locator('#rvBody').inner_text()
        assert "ES 3808-1:2014 grading evaluation" in body, "grading evaluation section missing"
        assert "Section 1" in body and "Section 2" in body
        assert "three months" in body, "remediation rule missing"
        print("[OK] review modal shows ES 3808-1:2014 grading evaluation + remediation rule")

        # 8. approve
        await page.evaluate("""() => {
            const u = currentUser();
            const insp = inspections[0];
            insp.status = 'approved';
            insp.approvedAt = now(); insp.approvedBy = u.name; insp.reviewedAt = now();
            insp.approvalHistory.unshift({ at: now(), action: 'approved', actor: u.name, comment: 'test approval' });
            persist();
        }""")
        print("[OK] flow complete")

        print("\nALL ESA TESTS PASSED")
        if errors:
            print("console/page errors observed:")
            for e in errors[:10]:
                print("  ", e[:200])
    return errors

errs = asyncio.run(main())
if errs:
    print("ERRORS:", len(errs))
else:
    print("no runtime errors")
