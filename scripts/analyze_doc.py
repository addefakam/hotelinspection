#!/usr/bin/env python3
"""Analyze the uploaded docx file: structure, styles, tables, images, properties."""
from docx import Document
from docx.shared import Pt
import os, json

SRC = "/home/z/my-project/upload/Tài liệu-0.docx"
doc = Document(SRC)

print("=" * 70)
print("DOCUMENT ANALYSIS —", os.path.basename(SRC))
print("=" * 70)

# --- Core properties ---
cp = doc.core_properties
print("\n--- CORE PROPERTIES ---")
for attr in ["title", "author", "subject", "keywords", "comments",
             "category", "created", "modified", "last_modified_by",
             "revision", "version"]:
    val = getattr(cp, attr, None)
    if val:
        print(f"  {attr}: {val}")

# --- Sections ---
print(f"\n--- SECTIONS ({len(doc.sections)}) ---")
for i, sec in enumerate(doc.sections):
    print(f"  Section {i+1}:")
    print(f"    page: {sec.page_width} x {sec.page_height} (EMU)")
    print(f"    margins L/R/T/B: {sec.left_margin}/{sec.right_margin}/{sec.top_margin}/{sec.bottom_margin}")
    print(f"    orientation: {sec.orientation}")

# --- Paragraph styles / headings ---
print(f"\n--- PARAGRAPHS ({len(doc.paragraphs)}) ---")
style_counts = {}
heading_list = []
for p in doc.paragraphs:
    s = p.style.name if p.style else "None"
    style_counts[s] = style_counts.get(s, 0) + 1
    if s.lower().startswith("heading") or s.lower().startswith("title"):
        heading_list.append((s, p.text.strip()))
print("  Style counts:")
for s, c in sorted(style_counts.items(), key=lambda x: -x[1]):
    print(f"    {s}: {c}")

print(f"\n  Headings/Titles found ({len(heading_list)}):")
for s, t in heading_list:
    print(f"    [{s}] {t[:100]}")

# --- Tables ---
print(f"\n--- TABLES ({len(doc.tables)}) ---")
for i, tbl in enumerate(doc.tables):
    rows = len(tbl.rows)
    cols = len(tbl.columns) if tbl.rows else 0
    print(f"  Table {i+1}: {rows} rows x {cols} cols")
    # show first row (header)
    if tbl.rows:
        hdr = [c.text.strip()[:30] for c in tbl.rows[0].cells]
        print(f"    header: {hdr}")
        if rows > 1:
            r1 = [c.text.strip()[:30] for c in tbl.rows[1].cells]
            print(f"    row 2 : {r1}")

# --- Images / media inside zip ---
print("\n--- EMBEDDED MEDIA ---")
import zipfile
with zipfile.ZipFile(SRC) as z:
    media = [n for n in z.namelist() if n.startswith("word/media/")]
    if media:
        for m in media:
            info = z.getinfo(m)
            print(f"  {m}  ({info.file_size} bytes)")
    else:
        print("  (no embedded media)")

# --- Word / char counts ---
all_text = "\n".join(p.text for p in doc.paragraphs)
words = len(all_text.split())
chars = len(all_text)
print(f"\n--- COUNTS ---")
print(f"  words (paragraph text only): {words}")
print(f"  characters: {chars}")
