#!/usr/bin/env python3
"""
Build the corrected criteria workbook (criteria_corrected.xlsx).
Sheets:
  1. Overview          — version, fixes applied, stats, scoring rules
  2. Criteria          — full 187-row bilingual table with weights/mandatory
  3. Sections          — per-section summary
  4. Scoring Rules     — gate + thresholds (for the inspection engine)
"""
import sys, os, json
XLSX_SKILL_DIR = "/home/z/my-project/skills/xlsx"
for sub in [XLSX_SKILL_DIR, os.path.join(XLSX_SKILL_DIR, "templates")]:
    if sub not in sys.path:
        sys.path.insert(0, sub)

from templates.base import *  # noqa
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

# ---- load data ----
DATA = json.load(open("/home/z/my-project/scripts/criteria_corrected.json", encoding="utf-8"))
CRITERIA = DATA["criteria"]
SECTIONS = DATA["sections"]
STATS = DATA["stats"]
RULES = DATA["scoring_rules"]
FIXES = DATA["fixes_applied"]

OUT = "/home/z/my-project/download/criteria_corrected.xlsx"
wb = Workbook()
wb.properties.creator = "Z.ai"

# ============================================================
# Sheet 1 — Overview
# ============================================================
ws = wb.active
ws.title = "Overview"
setup_sheet(ws, "Hotel Inspection Criteria — Corrected Dataset v2.0", last_col=6)
ws.column_dimensions["B"].width = 30
ws.column_dimensions["C"].width = 70

# Subtitle
ws.merge_cells("B3:C3")
ws["B3"] = "Ministry of Tourism — Directorate of Quality Assurance & Classification of Tourism Services"
ws["B3"].font = font_caption()
ws["B3"].alignment = align_text()

row = 5
def kv(label, value, r):
    ws.cell(row=r, column=2, value=label).font = font_subheader()
    ws.cell(row=r, column=2).alignment = align_text()
    c = ws.cell(row=r, column=3, value=value)
    c.font = font_body()
    c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws.row_dimensions[r].height = 22

kv("Version", DATA["version"], row); row += 1
kv("Source document", DATA["source"], row); row += 1
kv("Primary language", DATA["language_primary"], row); row += 1
kv("Secondary language", DATA["language_secondary"], row); row += 1

row += 1
ws.cell(row=row, column=2, value="Statistics").font = font_title(); row += 1
for k, v in STATS.items():
    kv(k.replace("_", " ").title(), v, row); row += 1

row += 1
ws.cell(row=row, column=2, value="Fixes applied to source").font = font_title(); row += 1
for i, fix in enumerate(FIXES, 1):
    ws.cell(row=row, column=2, value=f"{i}.").font = font_body()
    ws.cell(row=row, column=2).alignment = align_number()
    c = ws.cell(row=row, column=3, value=fix)
    c.font = font_body()
    c.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws.row_dimensions[row].height = 30
    row += 1

row += 1
ws.cell(row=row, column=2, value="Scoring rules").font = font_title(); row += 1
kv("Result values", " / ".join(RULES["result_values"]), row); row += 1
kv("Mandatory gate", RULES["mandatory_gate"], row); ws.row_dimensions[row].height = 40; row += 1
kv("Weighted score", RULES["weighted_score"], row); ws.row_dimensions[row].height = 40; row += 1
for k, v in RULES["star_thresholds"].items():
    kv(f"Threshold — {k}", v, row); row += 1

# ============================================================
# Sheet 2 — Criteria (the full table)
# ============================================================
ws2 = wb.create_sheet("Criteria")
setup_sheet(ws2, "Inspection Criteria (187 items, bilingual)", last_col=10)

# column widths
widths = {"B":7, "C":8, "D":14, "E":26, "F":55, "G":55, "H":10, "I":8, "J":10}
for col, w in widths.items():
    ws2.column_dimensions[col].width = w

# header row at row 4
headers = ["#", "Sec", "Sec name (EN)", "Item",
           "Criterion (Afaan Oromoo)", "Criterion (English)",
           "Mandatory", "Weight", "Result"]
for i, h in enumerate(headers, start=2):
    ws2.cell(row=4, column=i, value=h)
style_header_row(ws2, 4, 2, 10)

# data rows
r = 5
for idx, c in enumerate(CRITERIA):
    ws2.cell(row=r, column=2, value=c["global_no"])
    ws2.cell(row=r, column=3, value=c["section_code"])
    ws2.cell(row=r, column=4, value=c["section_name_en"])
    ws2.cell(row=r, column=5, value=c["item_no_in_section"])
    ws2.cell(row=r, column=6, value=c["text_or"])
    ws2.cell(row=r, column=7, value=c["text_en"])
    ws2.cell(row=r, column=8, value="YES" if c["mandatory"] else "no")
    ws2.cell(row=r, column=9, value=c["weight"])
    ws2.cell(row=r, column=10, value="")  # inspector fills
    style_data_row(ws2, r, 2, 10, idx)
    # alignment per column
    ws2.cell(row=r, column=2).alignment = align_number()
    ws2.cell(row=r, column=3).alignment = align_date()
    ws2.cell(row=r, column=4).alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws2.cell(row=r, column=5).alignment = align_number()
    ws2.cell(row=r, column=6).alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws2.cell(row=r, column=7).alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws2.cell(row=r, column=8).alignment = align_date()
    ws2.cell(row=r, column=9).alignment = align_number()
    ws2.cell(row=r, column=10).alignment = align_date()
    # mandatory highlight
    if c["mandatory"]:
        ws2.cell(row=r, column=8).font = Font(name=FONT_NAME, size=11, bold=True, color=ACCENT_NEGATIVE)
    # taller rows for wrapped text
    ws2.row_dimensions[r].height = 48
    r += 1

last = r - 1
# data validation for Result column (J)
dv = DataValidation(type="list", formula1='"yes,no,na"', allow_blank=True)
dv.add(f"J5:J{last}")
ws2.add_data_validation(dv)

# freeze panes
ws2.freeze_panes = "B5"
# print setup
ws2.page_setup.orientation = "landscape"
ws2.page_setup.fitToWidth = 1
ws2.page_setup.fitToHeight = 0
ws2.print_title_rows = "4:4"

# ============================================================
# Sheet 3 — Sections summary
# ============================================================
ws3 = wb.create_sheet("Sections")
setup_sheet(ws3, "Section Summary (24 sections)", last_col=7)
for col, w in {"B":7, "C":32, "D":28, "E":12, "F":14, "G":14}.items():
    ws3.column_dimensions[col].width = w

hdr = ["Code", "Section (Afaan Oromoo)", "Section (English)", "Items", "Mandatory", "Weight"]
for i, h in enumerate(hdr, start=2):
    ws3.cell(row=4, column=i, value=h)
style_header_row(ws3, 4, 2, 7)

r = 5
for idx, s in enumerate(SECTIONS):
    n = len(s["criteria"])
    m = sum(1 for c in s["criteria"] if c[2])
    w = sum(c[3] for c in s["criteria"])
    ws3.cell(row=r, column=2, value=s["code"])
    ws3.cell(row=r, column=3, value=s["name_or"])
    ws3.cell(row=r, column=4, value=s["name_en"])
    ws3.cell(row=r, column=5, value=n)
    ws3.cell(row=r, column=6, value=m)
    ws3.cell(row=r, column=7, value=w)
    style_data_row(ws3, r, 2, 7, idx)
    ws3.cell(row=r, column=2).alignment = align_date()
    ws3.cell(row=r, column=3).alignment = align_text()
    ws3.cell(row=r, column=4).alignment = align_text()
    for cc in (5, 6, 7):
        ws3.cell(row=r, column=cc).alignment = align_number()
    ws3.row_dimensions[r].height = 22
    r += 1

# totals
ws3.cell(row=r, column=2, value="TOTAL")
ws3.cell(row=r, column=5, value=f"=SUM(E5:E{r-1})")
ws3.cell(row=r, column=6, value=f"=SUM(F5:F{r-1})")
ws3.cell(row=r, column=7, value=f"=SUM(G5:G{r-1})")
style_total_row(ws3, r, 2, 7)
ws3.cell(row=r, column=5).alignment = align_number()
ws3.cell(row=r, column=6).alignment = align_number()
ws3.cell(row=r, column=7).alignment = align_number()
ws3.freeze_panes = "B5"

# ============================================================
# Sheet 4 — Scoring rules (reference for the engine)
# ============================================================
ws4 = wb.create_sheet("Scoring Rules")
setup_sheet(ws4, "Scoring Rules — Inspection Engine", last_col=4)
ws4.column_dimensions["B"].width = 28
ws4.column_dimensions["C"].width = 80

row = 5
kv("Result values", " / ".join(RULES["result_values"]), row); row += 2
kv("Mandatory gate", RULES["mandatory_gate"], row); ws4.row_dimensions[row].height = 45; row += 2
kv("Weighted score formula", RULES["weighted_score"], row); ws4.row_dimensions[row].height = 45; row += 2

ws4.cell(row=row, column=2, value="Star thresholds").font = font_title(); row += 1
for k, v in RULES["star_thresholds"].items():
    ws4.cell(row=row, column=2, value=k).font = font_subheader()
    ws4.cell(row=row, column=2).alignment = align_text()
    ws4.cell(row=row, column=3, value=v).font = font_body()
    ws4.cell(row=row, column=3).alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws4.row_dimensions[row].height = 28
    row += 1

wb.save(OUT)
print("Saved:", OUT)
print("Sheets:", wb.sheetnames)
print("Criteria rows:", len(CRITERIA))
