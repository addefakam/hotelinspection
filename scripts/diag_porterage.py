#!/usr/bin/env python3
"""Diagnose: (1) double 'mandatory' badge, (2) value > documented max selectable.
Extract ESA_BANK, examine the Porterage group per star and how the renderer
derives max pts vs palette values."""
import json, re

src = open('public/esa-data.js', encoding='utf-8').read()
m = re.search(r'window\.ESA_BANK\s*=\s*(\{.*\})\s*;?\s*$', src, re.S)
data = json.loads(m.group(1))
print("top keys:", list(data.keys()))

qs = data.get("questions") or data.get("rows") or []
print("question count:", len(qs))
sample = qs[0] if qs else {}
print("row keys:", sorted(sample.keys()))

# Porterage level rows
port = [q for q in qs if q.get("title") == "Porterage" and q.get("kind") == "level"]
print("\nPorterage level rows:", len(port))
by_star = {}
for q in port:
    by_star.setdefault(q.get("star", "?"), []).append((q["level"], q["points"], q.get("max_points")))
for star in sorted(by_star, key=str):
    print(f"  star {star}: levels(points/max) = {by_star[star]}")
