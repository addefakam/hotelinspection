#!/usr/bin/env python3
"""Exhaustive scan for the two real console errors.

Error 1: 'Permissions policy violation: unload is not allowed in this document.'
Error 2: 'Failed to load resource: the server responded with a status of 404 ()'

The previous scan used \\bunload\\b which MISSES onunload / onbeforeunload.
This script does a literal substring search for 'unload' anywhere, plus
every known cause of phantom 404s in a self-contained HTML file.
"""
import re
from pathlib import Path

html = Path("/home/z/my-project/download/inspection_app.html").read_text(encoding="utf-8")
lines = html.splitlines()

def show(label, hits, ctx=True):
    print(f"\n=== {label} ===")
    if not hits:
        print("  (none)")
        return
    for n, l in hits:
        s = l.strip()
        # show a window around the match for context
        if ctx and len(s) > 140:
            idx = s.lower().find(label.split()[0].lower().rstrip(':'))
            idx = max(0, idx - 40)
            s = "..." + s[idx:idx+140] + "..."
        print(f"  L{n}: {s}")

# ---------- ERROR 1: unload (literal substring, case-insensitive) ----------
print("############ ERROR 1: unload / beforeunload ############")
unload_hits = [(i+1, l) for i, l in enumerate(lines) if "unload" in l.lower()]
show("'unload' substring (any form)", unload_hits)

# Also check window.onunload-style assignments and addEventListener
pat_unload = re.compile(r'(onunload|onbeforeunload|addEventListener\s*\(\s*["\']?(before)?unload)', re.I)
hits2 = [(i+1, l) for i, l in enumerate(lines) if pat_unload.search(l)]
show("onunload / addEventListener(unload)", hits2)

# Check for window.onpageshow with persisted (a known unload-alternative some libs use)
hits3 = [(i+1, l) for i, l in enumerate(lines) if re.search(r'pageshow|pagehide|onpagehide', l, re.I)]
show("pageshow/pagehide", hits3)

# ---------- ERROR 2: phantom 404 causes ----------
print("\n\n############ ERROR 2: potential 404 sources ############")

# (a) Any attribute that points somewhere, that is NOT # / data: / http(s)
print("\n=== (a) all src=/href=/action=/poster=/data=/formaction= values ===")
attr_pat = re.compile(r'(?:src|href|action|poster|data|formaction|srcset|longdesc)\s*=\s*["\']([^"\']+)["\']', re.I)
refs = sorted(set(m.group(1) for m in attr_pat.finditer(html)))
phantom = [r for r in refs if not r.startswith(("#", "data:", "http", "mailto:", "tel:", "javascript:"))]
print("  non-local refs:", phantom if phantom else "(none)")

# (b) empty src="" or href="" (classic phantom 404 — requests the PAGE itself)
empty = re.findall(r'(?:src|href|action)\s*=\s*["\']["\']', html)
print(f"\n=== (b) empty src/href (resolves to page URL = phantom 404) ===  count={len(empty)}")
if empty:
    for n, l in enumerate(lines, 1):
        if re.search(r'(?:src|href|action)\s*=\s*["\']["\']', l):
            print(f"  L{n}: {l.strip()[:120]}")

# (c) img without src, or with missing src
print("\n=== (c) <img> tags and their src ===")
for i, l in enumerate(lines, 1):
    if re.search(r'<img\b', l, re.I):
        m = re.search(r'src\s*=\s*["\']?([^"\'>\s]*)', l)
        src = m.group(1) if m else "(NO src attr)"
        print(f"  L{i}: src='{src}'  ::  {l.strip()[:110]}")

# (d) CSS url(...) refs
print("\n=== (d) CSS url(...) ===")
urls_css = sorted(set(re.findall(r'url\(\s*["\']?([^"\')]+)["\']?\s*\)', html)))
print("  ", urls_css if urls_css else "(none)")

# (e) <link rel> anything that would trigger a fetch: manifest, preload, prefetch, stylesheet, icon variants
print("\n=== (e) <link rel=...> tags (manifest/preload/prefetch/stylesheet/icon all fetch) ===")
for i, l in enumerate(lines, 1):
    if re.search(r'<link\b', l, re.I):
        print(f"  L{i}: {l.strip()[:140]}")

# (f) service worker / navigator.serviceWorker
print("\n=== (f) service worker registration ===")
sw = [(i+1, l) for i, l in enumerate(lines) if re.search(r'serviceWorker|navigator\.serviceWorker', l, re.I)]
show("serviceWorker", sw)

# (g) fetch / XHR / import() / importScripts
print("\n=== (g) fetch/XHR/import ===")
for i, l in enumerate(lines, 1):
    if re.search(r'\bfetch\s*\(|XMLHttpRequest|import\s*\(|importScripts|new Worker', l):
        print(f"  L{i}: {l.strip()[:120]}")

# (h) dynamically created elements with src in JS (e.g., new Image().src = ...)
print("\n=== (h) JS strings that look like paths/files being assigned ===")
for i, l in enumerate(lines, 1):
    if re.search(r'\.(src|href)\s*=\s*["\']', l):
        print(f"  L{i}: {l.strip()[:120]}")

# (i) Apple-touch-icon / mask-icon (Safari-specific but Edge may request)
print("\n=== (i) apple-touch-icon / mask-icon / fluid-icon ===")
for i, l in enumerate(lines, 1):
    if re.search(r'apple-touch-icon|mask-icon|fluid-icon|apple-mobile-web-app', l, re.I):
        print(f"  L{i}: {l.strip()[:120]}")

# (j) the full <head> block, for manual review
print("\n=== (j) full <head> block (first 30 lines) ===")
head_start = html.find("<head>")
head_end = html.find("</head>")
head = html[head_start:head_end]
for i, l in enumerate(head.splitlines()[:35], 1):
    print(f"  H{i}: {l[:130]}")

print("\n\n############ SCAN COMPLETE ############")
