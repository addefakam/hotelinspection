#!/usr/bin/env python3
"""Generate a compact JS module embedding the corrected criteria for the HTML app."""
import json

DATA = json.load(open("/home/z/my-project/scripts/criteria_corrected.json", encoding="utf-8"))

# Compact representation: array of sections, each with criteria
sections_js = []
for s in DATA["sections"]:
    crits = []
    for (text_or, text_en, mandatory, weight) in s["criteria"]:
        crits.append({"o": text_or, "e": text_en, "m": mandatory, "w": weight})
    sections_js.append({
        "code": s["code"], "or": s["name_or"], "am": s["name_am"], "en": s["name_en"],
        "c": crits
    })

js = "// AUTO-GENERATED from criteria_corrected.json — do not edit by hand.\n"
js += "window.CRITERIA_DATA = " + json.dumps({
    "version": DATA["version"],
    "stats": DATA["stats"],
    "scoring_rules": DATA["scoring_rules"],
    "sections": sections_js,
}, ensure_ascii=False, separators=(",", ":")) + ";\n"

path = "/home/z/my-project/scripts/criteria_data.js"
with open(path, "w", encoding="utf-8") as f:
    f.write(js)
print("Saved:", path)
import os
print("Size:", os.path.getsize(path), "bytes")
