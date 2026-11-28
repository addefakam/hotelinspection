#!/usr/bin/env python3
"""Load inspection_app.html in a real headless Chromium and capture EVERY
console message and network request/response, so we can identify the true
source of:
  1. 'Permissions policy violation: unload is not allowed in this document.'
  2. 'Failed to load resource: 404'

Run with: python3 scripts/diagnose_console.py
"""
import asyncio
import json
from pathlib import Path
from playwright.async_api import async_playwright

APP = Path("/home/z/my-project/download/inspection_app.html").resolve()
REPORT = Path("/home/z/my-project/scripts/_diag_report.json")

async def main():
    console_msgs = []
    pageerrors = []
    requests = []
    responses = []
    failed = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        page = await context.new_page()

        def on_console(msg):
            console_msgs.append({
                "type": msg.type,
                "text": msg.text,
                "url": msg.location.get("url") if msg.location else None,
                "line": msg.location.get("lineNumber") if msg.location else None,
                "col": msg.location.get("columnNumber") if msg.location else None,
            })
        page.on("console", on_console)

        def on_pageerror(err):
            pageerrors.append({
                "name": err.name,
                "message": err.message,
                "stack": (err.stack or "")[:800],
            })
        page.on("pageerror", on_pageerror)

        def on_request(req):
            requests.append({
                "url": req.url,
                "method": req.method,
                "resource_type": req.resource_type,
                "headers": dict(req.headers),
            })
        page.on("request", on_request)

        def on_response(resp):
            responses.append({
                "url": resp.url,
                "status": resp.status,
                "status_text": resp.status_text,
                "resource_type": resp.request.resource_type,
            })
        page.on("response", on_response)

        def on_requestfailed(req):
            failed.append({
                "url": req.url,
                "failure": req.failure,
                "resource_type": req.resource_type,
            })
        page.on("requestfailed", on_requestfailed)

        # Navigate to the local file
        await page.goto(f"file://{APP}", wait_until="networkidle", timeout=20000)
        # Give late events a moment
        await page.wait_for_timeout(1500)

        await browser.close()

    # ---- Print human-readable report ----
    print("=" * 70)
    print("CONSOLE MESSAGES ({})".format(len(console_msgs)))
    print("=" * 70)
    for m in console_msgs:
        loc = ""
        if m["url"]:
            loc = f"  [from {m['url']}:{m['line']}:{m['col']}]"
        print(f"  [{m['type'].upper():9}] {m['text']}{loc}")

    print("\n" + "=" * 70)
    print("PAGE ERRORS / EXCEPTIONS ({})".format(len(pageerrors)))
    print("=" * 70)
    for e in pageerrors:
        print(f"  {e['name']}: {e['message']}")
        if e["stack"]:
            print("    stack:", e["stack"].replace("\n", "\n    ")[:400])

    print("\n" + "=" * 70)
    print("ALL NETWORK REQUESTS ({})".format(len(requests)))
    print("=" * 70)
    for r in requests:
        print(f"  {r['method']:5} [{r['resource_type']:10}] {r['url']}")

    print("\n" + "=" * 70)
    print("ALL RESPONSES ({})".format(len(responses)))
    print("=" * 70)
    for r in responses:
        flag = " <-- 404" if r["status"] == 404 else ""
        print(f"  {r['status']:3} {r['status_text']:20} [{r['resource_type']:10}] {r['url']}{flag}")

    print("\n" + "=" * 70)
    print("FAILED REQUESTS ({})".format(len(failed)))
    print("=" * 70)
    for f in failed:
        print(f"  {f['url']}  ::  {f['failure']}")

    # ---- Save JSON ----
    REPORT.write_text(json.dumps({
        "console": console_msgs,
        "pageerrors": pageerrors,
        "requests": requests,
        "responses": responses,
        "failed": failed,
    }, indent=2))
    print(f"\nFull report saved to {REPORT}")

asyncio.run(main())
