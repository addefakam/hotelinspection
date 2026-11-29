#!/usr/bin/env python3
"""Comprehensive headless test of auth + admin + criteria + inspection flow."""
import http.server, socketserver, threading, asyncio, json
from pathlib import Path
from playwright.async_api import async_playwright

src = Path('public/index.html').read_text(encoding='utf-8')
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ('/', '/index.html'):
            self.send_response(200); self.send_header('Content-Type','text/html'); self.end_headers(); self.wfile.write(src.encode())
        else:
            self.send_response(404); self.end_headers()
    def log_message(self,*a): pass

srv = socketserver.TCPServer(('127.0.0.1', 8742), H)
srv.socket.setsockopt(__import__('socket').SOL_SOCKET, __import__('socket').SO_REUSEADDR, 1)
threading.Thread(target=srv.serve_forever, daemon=True).start()

async def run():
    async with async_playwright() as p:
        b = await p.chromium.launch(headless=True)
        pg = await b.new_page(viewport={'width':1440,'height':900})
        errs=[]; console=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: console.append((m.type, m.text)) if m.type in ('error','warning') else None)
        results = {}
        await pg.goto('http://127.0.0.1:8742/', wait_until='networkidle', timeout=15000)
        await pg.wait_for_timeout(600)
        # 1. Auth screen visible on first load
        results['auth_visible'] = await pg.evaluate('!document.getElementById("authScreen").classList.contains("hidden")')
        # 2. Login as default admin
        await pg.fill('#loginEmail', 'admin@ethiostar.gov.et')
        await pg.fill('#loginPwd', 'admin123')
        await pg.click('#loginForm button[type=submit]')
        await pg.wait_for_timeout(800)
        results['app_shell_after_login'] = await pg.evaluate('!document.getElementById("appShell").classList.contains("hidden")')
        results['admin_nav_visible'] = await pg.evaluate('document.getElementById("navAdminUsers").style.display !== "none"')
        results['sidebar_user'] = await pg.evaluate('document.getElementById("userName").textContent')
        results['sidebar_role'] = await pg.evaluate('document.getElementById("userRole").textContent')
        # 3. Go to admin overview
        await pg.click('button[data-nav="admin-overview"]')
        await pg.wait_for_timeout(400)
        results['admin_stats_count'] = await pg.evaluate('document.querySelectorAll("#adminStats .card").length')
        results['admin_user_count_stat'] = await pg.evaluate('document.querySelector("#adminStats .card .stat-num").textContent')
        # 4. Go to users management
        await pg.click('button[data-nav="admin-users"]')
        await pg.wait_for_timeout(400)
        results['users_table_rows'] = await pg.evaluate('document.querySelectorAll("#usersTableBody tr").length')
        # 5. Add a new inspector user via modal
        await pg.click('#admin-users .section-head .btn-primary')
        await pg.wait_for_timeout(300)
        await pg.fill('#umName', 'Test Inspector')
        await pg.fill('#umEmail', 'inspector@test.com')
        await pg.fill('#umPhone', '+251911000000')
        await pg.fill('#umTitle', 'Senior Inspector')
        await pg.fill('#umPwd', 'test1234')
        await pg.click('#userModal .btn-primary')
        await pg.wait_for_timeout(500)
        results['users_after_add'] = await pg.evaluate('document.querySelectorAll("#usersTableBody tr").length')
        # 6. Go to criteria editor
        await pg.click('button[data-nav="admin-criteria"]')
        await pg.wait_for_timeout(500)
        results['editor_sections'] = await pg.evaluate('document.querySelectorAll(".editor-section").length')
        # 7. Expand first section, edit a criterion weight
        await pg.evaluate('document.querySelector(".editor-section .editor-section-h").click()')
        await pg.wait_for_timeout(300)
        results['section_expanded'] = await pg.evaluate('document.querySelector(".editor-section").classList.contains("open")')
        # edit first weight input to 5
        weight_inputs = await pg.query_selector_all('.editor-section.open .num-input')
        if weight_inputs:
            await weight_inputs[0].fill('5')
        await pg.wait_for_timeout(200)
        # 8. Save criteria edits
        await pg.click('#admin-criteria .editor-toolbar .btn-primary')
        await pg.wait_for_timeout(500)
        results['toast_text'] = await pg.evaluate('document.getElementById("toast").textContent')
        # verify override persisted
        results['override_saved'] = await pg.evaluate('localStorage.getItem("ethiostar_criteria_override") !== null')
        # 9. Go to criteria browse - should reflect edited version
        await pg.click('button[data-nav="criteria"]')
        await pg.wait_for_timeout(400)
        results['criteria_sub'] = await pg.evaluate('document.getElementById("critSub").textContent')
        # 10. Start a new inspection - scoring should still work
        await pg.click('button[data-nav="dashboard"]')
        await pg.wait_for_timeout(300)
        await pg.click('#dashboard .card .btn-primary')
        await pg.wait_for_timeout(600)
        results['form_visible'] = await pg.evaluate('document.getElementById("form").classList.contains("active")')
        results['crit_rows'] = await pg.evaluate('document.querySelectorAll(".crit-row").length')
        # answer first criterion yes
        await pg.evaluate('document.querySelector(".crit-row .rbtn[data-r=yes]").click()')
        await pg.wait_for_timeout(400)
        results['answered'] = await pg.evaluate('document.getElementById("pAns").textContent')
        results['score_after_1_yes'] = await pg.evaluate('document.getElementById("scoreVal").textContent')
        # 11. Logout
        await pg.evaluate('document.querySelector(".user-chip .btn-ghost").click()')
        await pg.wait_for_timeout(500)
        results['auth_visible_after_logout'] = await pg.evaluate('!document.getElementById("authScreen").classList.contains("hidden")')
        # 12. Register a new inspector
        await pg.click('button.auth-tab[data-tab=register]')
        await pg.wait_for_timeout(200)
        await pg.fill('#regName', 'New User')
        await pg.fill('#regEmail', 'new@test.com')
        await pg.fill('#regPhone', '+251922000000')
        await pg.select_option('#regRegion', 'Oromia')
        await pg.fill('#regTitle', 'Inspector')
        await pg.fill('#regPwd', 'new1234')
        await pg.fill('#regPwd2', 'new1234')
        await pg.click('#registerForm button[type=submit]')
        await pg.wait_for_timeout(700)
        results['app_after_register'] = await pg.evaluate('!document.getElementById("appShell").classList.contains("hidden")')
        results['new_user_no_admin_nav'] = await pg.evaluate('document.getElementById("navAdminUsers").style.display === "none"')
        results['new_user_name'] = await pg.evaluate('document.getElementById("userName").textContent')
        # 13. New user tries to access admin view (should be blocked)
        await pg.evaluate('show("admin-users")')
        await pg.wait_for_timeout(400)
        results['inspector_blocked_from_admin'] = await pg.evaluate('document.getElementById("dashboard").classList.contains("active")')
        await b.close()
        return errs, console, results

errs, console, results = asyncio.run(run())
srv.shutdown()
print('=== HEADLESS TEST RESULTS ===')
print('  pageerrors:', len(errs))
for e in errs[:5]: print('    ', e[:200])
print('  console errors/warnings:', len(console))
for t,m in console[:8]: print(f'    [{t}] {m[:120]}')
print()
print('=== FLOW CHECKS ===')
checks = [
  ('auth screen on first load', results['auth_visible']),
  ('login as admin works', results['app_shell_after_login']),
  ('admin nav items visible to admin', results['admin_nav_visible']),
  ('sidebar shows user name', results['sidebar_user'] == 'System Administrator'),
  ('sidebar shows admin role', 'admin' in results['sidebar_role']),
  ('admin overview stats render', results['admin_stats_count'] == 3),
  ('admin sees 1 seeded user', results['admin_user_count_stat'] == '1'),
  ('users table renders', results['users_table_rows'] >= 1),
  ('add user works', results['users_after_add'] == 2),
  ('criteria editor renders 24 sections', results['editor_sections'] == 24),
  ('section expands on click', results['section_expanded']),
  ('criteria save toast shows', 'saved' in results['toast_text'].lower()),
  ('override persisted to localStorage', results['override_saved']),
  ('criteria browse shows edited version', 'edited' in results['criteria_sub']),
  ('inspection form opens', results['form_visible']),
  ('form has 187 criterion rows', results['crit_rows'] == 187),
  ('answering updates count', results['answered'] == '1'),
  ('score computes (100%)', results['score_after_1_yes'] == '100'),
  ('logout returns to auth', results['auth_visible_after_logout']),
  ('register new inspector works', results['app_after_register']),
  ('inspector has NO admin nav', results['new_user_no_admin_nav']),
  ('inspector name in sidebar', results['new_user_name'] == 'New User'),
  ('inspector blocked from admin view', results['inspector_blocked_from_admin']),
]
passed = sum(1 for _,ok in checks if ok)
for name, ok in checks:
    print(f'  [{"✓" if ok else "✗"}] {name}')
print()
print(f'  RESULT: {passed}/{len(checks)} checks passed')
print('  ERRORS:', 'NONE' if not errs and not console else f'{len(errs)} errors, {len(console)} console')
