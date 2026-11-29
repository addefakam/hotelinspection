#!/usr/bin/env python3
"""Scan inspection_app.html for resource references that could cause 404s."""
import re
from pathlib import Path

html = Path("/home/z/my-project/download/inspection_app.html").read_text(encoding="utf-8")
lines = html.splitlines()

print(f"Total lines: {len(lines)}\n")

# 1. unload / beforeunload listeners
print("=== unload / beforeunload references ===")
hits = [(i+1, l) for i, l in enumerate(lines) if re.search(r"\bunload\b|\bbeforeunload\b", l, re.I)]
if hits:
    for n, l in hits:
        print(f"  {n}: {l.strip()[:120]}")
else:
    print("  (none) — the unload violation is NOT from our code")

# 2. All http(s) URLs referenced anywhere
print("\n=== all http(s) URLs ===")
urls = sorted(set(re.findall(r'https?://[^\s"\'<>)]+', html)))
for u in urls:
    print(f"  {u}")

# 3. src= / href= attributes that are NOT anchors (#...) and NOT http(s)
print("\n=== non-http src=/href= references (potential 404 causes) ===")
pat = re.compile(r'(?:src|href)\s*=\s*["\']([^"\']+)["\']')
refs = sorted(set(m.group(1) for m in pat.finditer(html) if not m.group(1).startswith(("#", "http"))))
if refs:
    for r in refs:
        print(f"  {r}")
else:
    print("  (none)")

# 4. url(...) in CSS / style
print("\n=== url(...) references in CSS ===")
url_refs = sorted(set(re.findall(r'url\(\s*["\']?([^"\')]+)["\']?\s*\)', html)))
for r in url_refs:
    print(f"  {r}")

# 5. fetch( / XMLHttpRequest / import
print("\n=== fetch / XHR / dynamic import ===")
for i, l in enumerate(lines, 1):
    if re.search(r'\bfetch\s*\(|XMLHttpRequest|import\s*\(|importScripts', l):
        print(f"  {i}: {l.strip()[:120]}")

# 6. link/script tags
print("\n=== <link> and <script src> tags ===")
for i, l in enumerate(lines, 1):
    if re.search(r'<link\b|<script\b[^>]*src=', l, re.I):
        print(f"  {i}: {l.strip()[:140]}")

# 7. manifest / favicon
print("\n=== manifest / icon / favicon ===")
for i, l in enumerate(lines, 1):
    if re.search(r'rel\s*=\s*["\']?(manifest|icon|shortcut|apple-touch)', l, re.I):
        print(f"  {i}: {l.strip()[:140]}")
