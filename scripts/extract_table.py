#!/usr/bin/env python3
"""Extract the inspection table cleanly via python-docx, output JSON for curation."""
import json
from docx import Document

doc = Document("/home/z/my-project/upload/Tài liệu-0.docx")
tbl = doc.tables[0]

rows = []
for r in tbl.rows:
    cells = [c.text.strip() for c in r.cells]
    rows.append(cells)

# Print all rows so we can curate
for i, r in enumerate(rows):
    num = r[0].replace("\n", " ").strip()
    desc = r[1].replace("\n", " ").strip()
    yes = r[2].strip() if len(r) > 2 else ""
    no = r[3].strip() if len(r) > 3 else ""
    # Mark section-header rows (empty desc)
    tag = "HEADER" if not desc else "ITEM"
    print(f"[{i:3d}] {tag:6s} | num={num!r:20s} | desc={desc[:90]!r}")

# Save raw for reference
with open("/home/z/my-project/scripts/_raw_table.json", "w") as f:
    json.dump(rows, f, ensure_ascii=False, indent=2)
print(f"\nTotal rows: {len(rows)}")
