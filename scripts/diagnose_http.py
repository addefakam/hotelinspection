#!/usr/bin/env python3
"""Serve inspection_app.html over real HTTP (localhost) and load it in
headless Chromium, to replicate the user's 'server responded with 404'
scenario. file:// doesn't trigger favicon.ico requests the same way HTTP does.

Also: paranoid scan for DYNAMIC unload registration that a literal substring
search could miss (e.g. addEventListener(varName,...) where varName='unload',
or window['on'+x] tricks).
"""
import asyncio
import http.server
import socketserver
import threading
import re
import json
from pathlib import Path
from playwright.async_api import async_playwright

APP = Path("/home/z/my-project/download/inspection_app.html").resolve()
PORT = 8731

# ---- 1. Paranoid dynamic-registration scan ----
print("=" * 70)
print("PARANOID DYNAMIC-REGISTRATION SCAN")
print("=" * 70)
src = APP.read_text(encoding="utf-8")
lines = src.splitlines()

# any addEventListener where the event is a variable/expression (not a literal)
print("\n-- addEventListener calls --")
for i, l in enumerate(lines, 1):
    if "addEventListener" in l:
        print(f"  L{i}: {l.strip()[:140]}")

# any window.on... or .on... =  assignments
print("\n-- .on<event> = assignments (could be window.onunload etc via var) --")
for i, l in enumerate(lines, 1):
    if re.search(r'\.on\w+\s*=', l):
        print(f"  L{i}: {l.strip()[:140]}")

# any string building that could produce 'unload' (e.g. 'un'+'load', 'un'+'load')
print("\n-- string concatenation near 'un'/'load' (heuristic) --")
for i, l in enumerate(lines, 1):
    if re.search(r"['\"]un['\"]\s*\+|['\"]load['\"]\s*\+", l):
        print(f"  L{i}: {l.strip()[:140]}")

# any window['on' + ...] or obj['on' + ...]
print("\n-- bracket access building 'on...' --")
for i, l in enumerate(lines, 1):
    if re.search(r"\[\s*['\"]on['\"]\s*\+", l):
        print(f"  L{i}: {l.strip()[:140]}")

print("\n(if nothing above, there is no dynamic unload registration)")

# ---- 2. Serve over HTTP and load in browser ----
print("\n" + "=" * 70)
print(f"SERVING OVER HTTP ON PORT {PORT} AND LOADING IN CHROMIUM")
print("=" * 70)

class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/" or self.path == "/inspection_app.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(src.encode("utf-8"))
        elif self.path == "/favicon.ico":
            # Emulate a typical server: 404 for favicon.ico
            self.send_response(404)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"Not Found")
        else:
            self.send_response(404)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"Not Found")
    def log_message(self, *a):  # silence
        pass

server = socketserver.TCPServer(("127.0.0.1", PORT), Handler)
t = threading.Thread(target=server.serve_forever, daemon=True)
t.start()
print(f"  server running at http://127.0.0.1:{PORT}/")

async def run():
    console_msgs = []
    requests = []
    responses = []
    failed = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        # Use a realistic Edge-like user agent
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0"
        )
        page = await context.new_page()

        page.on("console", lambda m: console_msgs.append({
            "type": m.type, "text": m.text,
            "url": (m.location or {}).get("url"),
            "line": (m.location or {}).get("lineNumber"),
        }))
        page.on("request", lambda r: requests.append({
            "url": r.url, "method": r.method, "rt": r.resource_type
        }))
        page.on("response", lambda r: responses.append({
            "url": r.url, "status": r.status, "st": r.status_text, "rt": r.request.resource_type
        }))
        page.on("requestfailed", lambda r: failed.append({
            "url": r.url, "failure": r.failure
        }))

        await page.goto(f"http://127.0.0.1:{PORT}/inspection_app.html",
                        wait_until="networkidle", timeout=20000)
        await page.wait_for_timeout(2000)
        await browser.close()
    return console_msgs, requests, responses, failed

console_msgs, requests, responses, failed = asyncio.run(run())
server.shutdown()

print("\n-- CONSOLE MESSAGES ({}) --".format(len(console_msgs)))
for m in console_msgs:
    loc = f"  [from {m['url']}:{m['line']}]" if m.get("url") else ""
    print(f"  [{m['type'].upper():9}] {m['text']}{loc}")

print("\n-- NETWORK REQUESTS ({}) --".format(len(requests)))
for r in requests:
    print(f"  {r['method']:5} [{r['rt']:10}] {r['url']}")

print("\n-- RESPONSES ({}) --".format(len(responses)))
for r in responses:
    flag = " <-- 404!" if r["status"] == 404 else ""
    print(f"  {r['status']:3} {r['st']:18} [{r['rt']:10}] {r['url']}{flag}")

print("\n-- FAILED REQUESTS ({}) --".format(len(failed)))
for f in failed:
    print(f"  {f['url']}  ::  {f['failure']}")

print("\n" + "=" * 70)
print("CONCLUSION")
print("=" * 70)
favicon_reqs = [r for r in requests if "favicon" in r["url"]]
print(f"  favicon requests: {len(favicon_reqs)}")
print(f"  404 responses: {sum(1 for r in responses if r['status']==404)}")
print(f"  unload console msgs: {sum(1 for m in console_msgs if 'unload' in m['text'].lower())}")
