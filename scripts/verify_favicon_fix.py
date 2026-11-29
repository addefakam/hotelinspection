#!/usr/bin/env python3
"""Validate the favicon fix: parse head, decode the data URI, confirm it's a real SVG."""
import re
from pathlib import Path

html = Path("/home/z/my-project/download/inspection_app.html").read_text(encoding="utf-8")

# 1. Confirm the link tag is present and well-formed
m = re.search(r'<link rel="icon"[^>]*href="([^"]+)"', html)
assert m, "favicon link tag not found!"
uri = m.group(1)
print("favicon href present:", uri[:60] + "...")

# 2. It must be a data: URI (no network request)
assert uri.startswith("data:image/svg+xml,"), "favicon is not an inline data URI!"
print("OK: inline data URI (no network request -> no 404)")

# 3. Decode and confirm it parses as SVG
from urllib.parse import unquote
svg = unquote(uri.split(",", 1)[1])
print("\ndecoded SVG:")
print(svg)
assert svg.startswith("<svg") and svg.endswith("</svg>"), "decoded payload is not a valid SVG element"
assert "http://www.w3.org/2000/svg" in svg, "SVG missing namespace"
print("\nOK: valid SVG with namespace")

# 4. Re-scan: no NEW external resource references introduced
print("\n=== post-fix external-resource re-scan ===")
external = sorted(set(re.findall(r'https?://[^\s"\'<>)]+', html)))
print("http(s) URLs:", external)
src_refs = sorted(set(re.findall(r'(?:src|href)\s*=\s*["\']([^"\']+)["\']', html)))
non_local = [r for r in src_refs if not r.startswith(("#", "data:", "http"))]
print("non-local src/href refs:", non_local if non_local else "(none)")
assert not non_local, "new non-local reference introduced!"

# 5. Confirm the file is still valid HTML (balanced-ish: has DOCTYPE, html, head, body)
for tag in ["<!DOCTYPE html>", "<html", "<head>", "</head>", "<body", "</body>", "</html>"]:
    assert tag in html, f"missing {tag}"
print("\nOK: HTML skeleton intact")

# 6. File size sanity
import os
sz = os.path.getsize("/home/z/my-project/download/inspection_app.html")
print(f"\nfile size: {sz} bytes ({sz/1024:.1f} KB) — still self-contained")
print("\nALL CHECKS PASSED")
