#!/usr/bin/env python3
"""Generate an analysis report (docx) for the uploaded hotel-inspection form."""
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUT = "/home/z/my-project/download/Tai_lieu-0_Analysis.docx"
doc = Document()

# --- base styles ---
normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(11)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
pf = normal.paragraph_format
pf.line_spacing = 1.3
pf.space_after = Pt(6)

def set_cell_border(cell, **kwargs):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = tcPr.find(qn("w:tcBorders"))
    if tcBorders is None:
        tcBorders = OxmlElement("w:tcBorders")
        tcPr.append(tcBorders)
    for edge in ("top", "left", "bottom", "right"):
        if edge in kwargs:
            tag = OxmlElement(f"w:{edge}")
            tag.set(qn("w:val"), "single")
            tag.set(qn("w:sz"), str(kwargs[edge]))
            tag.set(qn("w:color"), "999999")
            tcBorders.append(tag)

def add_heading(text, level=1):
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)
    return h

def add_body(text):
    p = doc.add_paragraph(text)
    p.paragraph_format.first_line_indent = Cm(0.74)
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    return p

def add_bullet(text, bold_lead=None):
    p = doc.add_paragraph(style="List Bullet")
    if bold_lead:
        r = p.add_run(bold_lead)
        r.bold = True
        p.add_run(text)
    else:
        p.add_run(text)
    return p

# ============================== TITLE BLOCK ==============================
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title.add_run("Document Analysis Report")
r.bold = True
r.font.size = Pt(20)
r.font.color.rgb = RGBColor(0x1F, 0x3A, 0x5F)

sub = doc.add_paragraph()
sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
rs = sub.add_run("Source file: Tài liệu-0.docx")
rs.italic = True
rs.font.size = Pt(10)
rs.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

doc.add_paragraph()  # spacer

# ============================== 1. OVERVIEW ==============================
add_heading("1. Overview", level=1)

add_body(
    "The file Tài liệu-0.docx is a bilingual government inspection form. Despite the Vietnamese "
    "file name, the body text is written in Afaan Oromoo (the Latin-script Oromo language) with "
    "Amharic (Ethiopic script) headings in the final three sections. It was produced by the "
    "Ethiopian Ministry of Tourism and is used to inspect and classify 1-star and 2-star hotels. "
    "The file is a fill-in checklist: an inspector visits a hotel, records the establishment's "
    "identification data, then walks through roughly 200 standardised quality criteria organised "
    "by functional area, marking each criterion as met (jira / yes) or not met (hin jiru / no), "
    "and finally records the strong points, the points needing correction, and a supervising "
    "expert's overall opinion before signing off."
)

# Property table
tbl = doc.add_table(rows=0, cols=2)
tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
tbl.style = "Light Grid Accent 1"
props = [
    ("File name", "Tài liệu-0.docx"),
    ("File size", "37,696 bytes (~37 KB)"),
    ("Author (metadata)", "user"),
    ("Last modified by", "HP"),
    ("Created", "2024-10-13"),
    ("Last modified", "2024-11-04"),
    ("Revision count", "23"),
    ("Page size", "US Letter (612 × 792 pt), portrait"),
    ("Rendered length", "13 pages"),
    ("Sections", "1 (single continuous section)"),
    ("Paragraphs", "91 (61 Normal + 30 List Paragraph)"),
    ("Tables", "1 large table of 202 rows × 4 columns"),
    ("Embedded media", "None (no images, logos or charts)"),
    ("Heading styles applied", "None (0 headings use Word heading styles)"),
    ("Primary language", "Afaan Oromoo (Latin script)"),
    ("Secondary language", "Amharic (Ethiopic script), sections 20–22 only"),
]
for k, v in props:
    row = tbl.add_row().cells
    row[0].text = k
    row[1].text = v
    for p in row[0].paragraphs:
        for rn in p.runs:
            rn.bold = True
    for c in row:
        for p in c.paragraphs:
            p.paragraph_format.space_after = Pt(2)

doc.add_paragraph()

# ============================== 2. PURPOSE ==============================
add_heading("2. Purpose and Issuing Authority", level=1)
add_body(
    "The header identifies the issuing body as Ministeera Tuurizimii (Ministry of Tourism) and "
    "the responsible unit as Daarektoreetii Mirkaneessa Qulqullinaa fi Ramaddii Tajaajila "
    "Tuurizimii (Directorate of Quality Assurance and Classification of Tourism Services). The "
    "document title, Hordoffii hoteelota urjii 1 fi 2, translates to 'Inspection / follow-up of "
    "1-star and 2-star hotels'. Its function is therefore regulatory: it is the official field "
    "instrument used to verify whether a hotel meets the minimum standards required to be "
    "classified as a 1-star or 2-star establishment, and the completed form becomes the evidence "
    "on which the star rating is granted, renewed or withdrawn."
)

# ============================== 3. STRUCTURE ==============================
add_heading("3. Document Structure", level=1)
add_body(
    "The form has three logical parts. Part A is a hotel-identification block of nine numbered "
    "fields filled in by hand. Part B is a short mandatory-documents checklist of seven items. "
    "Part C is the main inspection table, which carries the bulk of the document and is divided "
    "into roughly nineteen thematic sections. After the table come three free-text summary "
    "sections (20–22) and the sign-off block for the inspecting officers and the director."
)

add_heading("3.1 Part A — Hotel identification (items 1–9)", level=2)
add_body(
    "This block captures the establishment's identity: hotel name; star level being applied for; "
    "owner / manager name; year operations began; full address (city and woreda / district); "
    "telephone, fax and email; room inventory broken down by category (single, double, suite and "
    "presidential units); staffing levels (permanent, temporary, staff in key positions and "
    "support staff); ownership nationality (Ethiopian or foreign); international brand name if "
    "any; and the date and time of the inspection."
)

add_heading("3.2 Part B — Mandatory documents (7 items)", level=2)
add_body(
    "A separate checklist confirms that the hotel holds seven compulsory documents before the "
    "inspection proceeds: a fire-safety certificate, a hygiene / sanitation certificate, evidence "
    "of a reservation system, a renewed trade licence, a renewed financial-audit certificate for "
    "the previous year, a tax-payer ID and VAT certificate, and the articles of association / "
    "memorandum for a PLC. Each is marked as present or absent."
)

add_heading("3.3 Part C — Main inspection table (19 thematic sections)", level=2)
add_body(
    "The table is the core of the form. Its intended columns are the item number (Lakki), the "
    "criterion description, a 'Yes / jira' column and a 'No / hin jiru' column. The 200-odd rows "
    "are grouped into thematic sections that walk the inspector through every functional area of "
    "the hotel. The sections, in order, are summarised below."
)

segs = [
    ("1.1 Exterior (Ala hoteelichaa)", "Items 1–6", "Access, signage, grounds, separate guest/staff entrances, parking and 24-hour security."),
    ("1.2 Building form (Bifa gamoo)", "Items 7–8", "Structural compliance certificate and the design / architectural acceptability of the building."),
    ("1.3 Public & service areas", "Items 10–15", "Cleanliness and condition of fixtures, an elevator for buildings above G+3, soundproofing of corridors, and safety of staircases and approaches."),
    ("2. Lobby (Lobii)", "Items 16–20", "Modern layout, desk and TV, a lobby bar, internet/business centre, and lighting / ventilation of the lobby floor."),
    ("3. Office / reservation (Waajjira)", "Items 21–27", "Computerised reservation, reception and billing; guest-relation service; safe deposit; 24-hour front desk; staff competence; first-aid kit; reception cleanliness."),
    ("4.1 Guest rooms (siree)", "Items 28–53", "Bedding, daily sheet change, room numbering, door viewers, sockets, flooring, windows, information folders, multilingual service information, minibar, coffee station, do-not-disturb signs, in-room phone, 24-hour room service, flat-screen TV, sound insulation, Wi-Fi and overall room cleanliness."),
    ("4.2 Guest bathrooms (dhiqannaa)", "Items 54–69", "Daily cleaning, toiletries, en-suite facilities, hot/cold water, lockable doors, non-slip mats, ceramic tiling, privacy lock, towel rails, mirrors, linen shelves and lighting."),
    ("5. Restaurant (Mana nyaataa)", "Items 70–83", "Crockery/cutlery/linen, hand-washing and toilet capacity, local and international menu, daily menu, furniture quality, service stations, food quality, floor cleanliness, special-diet options, table-linen standards, trained staff, refrigeration and bar equipment, and natural ventilation."),
    ("6. Bar", "Items 84–92", "Layout, alcoholic and non-alcoholic drinks, light snacks, drinks menu, maintenance, shelving, refrigeration, suitable tables and overall floor cleanliness."),
    ("7. Hall / conference (Galmadaffaa)", "Items 93–96", "Function space proportional to the hotel, engineered flooring, matching furniture and gender-segregated toilets sized to the hall's capacity."),
    ("8. Kitchen & storage (Kushina)", "Items 98–111", "Large preparation area, fire safety, separate refrigeration by food type, cold-room, specialised equipment, service lift, separate goods-in and refuse doors, adequate storage, ventilation, refuse handling, utility connections, ceramic washable floors, hand-washing stations and a first-aid box."),
    ("9. Laundry & cleaning (9.1–9.3)", "Items 138–150", "Cleaning of all hotel areas, lost-and-found storage, first-aid and fire equipment, a written cleaning manual, cleaning of guest rooms and public areas; an in-house laundry with modern washing, drying and ironing equipment; a separate linen room; outsourced dry-cleaning service; and a written cleaning schedule with staff safety equipment."),
    ("10. Storage (Kusaa)", "Items 147–150 (repeated)", "Orderly storage, adequate lighting, fire equipment and proper construction. Note: these four items duplicate the numbering of section 9.3 (see §5)."),
    ("11. Public toilets (Kutaa dhiqannaa ummataa)", "Items 151–157", "Gender-segregated hot/cold water, accessible toilets, coat hooks, electric hand-dryers, sterilised paper towels, liquid soap, towels, mirrors, ceramic surfaces and clean air."),
    ("12. Hygiene (Qulqullina)", "Items 158–162", "Six-monthly health-screening certificates for guest-contact staff, safe water connections, pest-control baiting, waste handling and water-treatment service."),
    ("13. Safety & security (Nageenyaa)", "Items 163–174", "Fire equipment per area, emergency phones, emergency exits / evacuation, 24-hour coordinated security, computerised item checking, staff fire / first-aid training, CCTV, fire-hose reels, fire-resistant doors and carpets, a first-aid clinic with on-call doctor, guest insurance, and trained security staff."),
    ("15. Additional services (Tajaajila gargaarsaa)", "Items 175–189", "Standby generator, guest amenity products, tourist information, water-storage for ≥5 days, lost-property handling, music on request, sauna/gym/massage, adequate bedding, designated smoking areas, children's play area, beauty/barber/florist/cake/bakery/shops, in-hotel events, banking, airport shuttle and taxi access."),
    ("16. Staff competence (Dandeettii hojjettootaa)", "Items 190–192", "Trained staff with good conduct, ≥90% trained in their field, and a hotel manager with a hospitality-management qualification and ≥5 years' experience."),
    ("17. Staff services (Tajaajila hojjettootaa)", "Items 193–200", "Personal grooming, clean uniforms, ID badges, individual lockers, separate male/female changing rooms, separate staff washing facilities, staff transport, and a staff canteen seating ≥50% of on-duty staff."),
    ("18. Employee rights & info (Odeeffannoo mirgaa)", "Items 201–202", "An employee handbook covering rights and duties, and a transparent HR system with an administrative manual covering discipline, promotion, transfer and training."),
    ("19. Quality-control system (Sirna to'annoo qulqullinaa)", "Item 211", "A formal quality-assurance / monitoring system (only the section header is present; the criterion text is blank)."),
]
t2 = doc.add_table(rows=1, cols=3)
t2.style = "Light Grid Accent 1"
t2.alignment = WD_TABLE_ALIGNMENT.CENTER
hdr = t2.rows[0].cells
hdr[0].text = "Section"
hdr[1].text = "Items"
hdr[2].text = "What is checked"
for c in hdr:
    for p in c.paragraphs:
        for rn in p.runs:
            rn.bold = True
for name, items, desc in segs:
    row = t2.add_row().cells
    row[0].text = name
    row[1].text = items
    row[2].text = desc
    for p in row[0].paragraphs:
        for rn in p.runs:
            rn.bold = True
for row in t2.rows:
    for c in row.cells:
        for p in c.paragraphs:
            p.paragraph_format.space_after = Pt(2)

doc.add_paragraph()
add_heading("3.4 Closing sections (20–22) and sign-off", level=2)
add_body(
    "After the table the form provides three free-text summary areas. Section 20 records the "
    "strong points observed (የተስታውሉ ጠንካራ ጎኖች); section 21 records the points needing correction "
    "(መስተካከል የሚገባቸው ነጥቦች); and section 22 records the supervising expert's overall description of "
    "the hotel's activity and supervision opinion (የሆቴሉ እንቅስቃሴ አጠቃላይ መግለጫ / ሱፐርቪዝን ያካሄደው ባለሙያ "
    "አስተያየት). Finally there is a four-row table for the inspecting officers' names, signatures "
    "and dates, and a large free-text area for the director's opinion followed by a name, "
    "signature and date line."
)

# ============================== 4. KEY OBSERVATIONS ==============================
add_heading("4. Key Observations", level=1)
add_body(
    "The form is comprehensive and covers virtually every guest-facing and back-of-house area of "
    "a small hotel. Its strength is that each criterion is concrete and observable (for example, "
    "'buildings above G+3 must have a lift carrying at least 6 people', 'front desk open 24 "
    "hours', 'health certificates renewed every six months', 'staff canteen seats at least 50% "
    "of on-duty staff'), which makes the inspection repeatable. It also usefully requires the "
    "seven mandatory legal documents up front, so a hotel cannot be rated without its licences in "
    "order. However, the document as delivered has several structural and formatting defects that "
    "undermine its usability and that an editor should fix before the form is reissued."
)

# ============================== 5. ISSUES ==============================
add_heading("5. Formatting and Structural Issues Found", level=1)
add_body(
    "The following problems were identified by extracting the document text and inspecting the "
    "table structure. They are listed from most to least severe."
)

add_heading("5.1 Broken numbering in the main table", level=2)
add_bullet(" the item numbers jump from 96 to 98; item 97 is absent. This is a real gap in the criterion list, not just a display issue.", bold_lead="Missing item 97 —")
add_bullet(" the sequence jumps from 112 directly to 138. Twenty-five item numbers (113–137) are missing, which suggests a whole block of criteria was deleted or never inserted.", bold_lead="Missing items 113–137 —")
add_bullet(" numbers 147, 148, 149 and 150 appear twice — once under section 9.3 (Kutaa Suphaa / cleaning) and again under section 10 (Kusaa / storage). The second occurrence should be renumbered 151, 152, 153, 154 and the downstream numbers shifted accordingly.", bold_lead="Duplicate items 147–150 —")
add_bullet(" item 186 is listed twice and item 192 is listed twice, each with merged criterion text. These are duplicate rows that should be removed.", bold_lead="Duplicate items 186 and 192 —")
add_bullet(" the major section numbers run 12 → 13 → 15, so section 14 is missing entirely from the table of contents. Either a section was removed or the numbering of section 15 onwards should be renumbered to close the gap.", bold_lead="Missing section 14 —")
add_bullet(" the heading for section 13 is written as '13 .' with a stray space, unlike every other section ('13.').", bold_lead="Inconsistent section label —")

add_heading("5.2 Garbled table header and section sub-headings", level=2)
add_body(
    "The table's header row reads 'Lakki | 1.1 Ala hoteelichaa | jira | Hinjiru', but '1.1 Ala "
    "hoteelichaa' is the first section title, not a column header. The intended four columns are "
    "almost certainly 'Lakki' (item no.), a description column, 'Jira' (Yes) and 'Hin jiru' (No). "
    "The first row has been used as both header and first section title, which conflates two "
    "different things. In addition, the sub-section titles (for example '1.2 Bifa gamoo', '4.1 "
    "Kutaa siree keessummootaa', '9.2 Miiccaa ufata') have been typed vertically into the narrow "
    "first column, so each character occupies its own row. This fragments the heading across many "
    "rows and makes the table very hard to read; the sub-section title should be a single merged "
    "row spanning all four columns instead."
)

add_heading("5.3 No heading styles, no table of contents", level=2)
add_body(
    "None of the document's titles use Word heading styles — all 91 paragraphs are styled either "
    "'Normal' or 'List Paragraph'. As a result the document has no navigable outline, no table of "
    "contents can be generated, and screen readers cannot identify the section structure. The "
    "main section titles (Hordoffii hoteelota urjii 1 fi 2, Sanada madaallii, the 19 thematic "
    "sections and the closing sections 20–22) should each be given an appropriate Heading style."
)

add_heading("5.4 Oversized fill-in lines", level=2)
add_body(
    "Several areas use long runs of dash characters (hundreds of consecutive '-') as fill-in "
    "lines for handwriting, most notably in the hotel-identification block, the three closing "
    "summary sections (20–22) and the director's-opinion area. These runs are far wider than the "
    "page and force horizontal overflow; they should be replaced with proper bottom-border lines "
    "or table cells so the form stays within the printable area."
)

add_heading("5.5 Mixed scripts and incomplete bilingual coverage", level=2)
add_body(
    "The body of the form is in Afaan Oromoo, but the headings of sections 20, 21 and 22 are "
    "given only in Amharic (Ethiopic script) with no Afaan Oromoo equivalent, while every other "
    "section is Afaan Oromoo only. For consistency the form should either be fully bilingual "
    "throughout or use a single language; at minimum the three Amharic-only headings need an "
    "Afaan Oromoo translation added."
)

add_heading("5.6 Blank criterion and minor text defects", level=2)
add_bullet(" the heading for section 19 (Sirna to'annoo qulqullinaa tajaajilaa) is present but its criterion text is empty; only the section number (211) appears.", bold_lead="Empty criterion —")
add_bullet(" a few rows end with a stray comma or full stop (for example items 59, 141, 90, 99), and item 99's sentence is incomplete.", bold_lead="Stray punctuation / incomplete sentences —")
add_bullet(" the owner-nationality field is spelled 'Lammi Itoophiyaa' / 'lammii biyya alaa'; consistent capitalisation would help readability.", bold_lead="Minor casing —")

# ============================== 6. RECOMMENDATIONS ==============================
add_heading("6. Recommendations", level=1)
add_body(
    "Before this form is reissued for field use, the following edits are recommended. They are "
    "ordered so that each fixes a distinct defect identified above."
)
recs = [
    ("Repair the item numbering", "Renumber the entire table as a single continuous sequence 1–N with no gaps or duplicates, and renumber the major sections 1–19 with no missing section (close the gap at 14 and fix the stray '13 .' label)."),
    ("Fix the table header", "Replace the first row with a real four-column header: Lakki | Ibsa qabiyyee (description) | Jira (Yes) | Hin jiru (No). Mark it as a repeating header row so it appears on every page."),
    ("Convert vertical sub-headings to merged rows", "Make each sub-section title (1.2, 4.1, 9.2, etc.) a single row merged across all four columns, instead of one character per row in the first column."),
    ("Apply heading styles and add a table of contents", "Give the document title and each major section a Word Heading style so an outline and a table of contents can be generated and the form is navigable."),
    ("Replace dash fill-lines with bordered cells", "Use table cells or paragraph bottom-borders for all handwriting areas so nothing overflows the page width."),
    ("Restore the missing content", "Re-insert the deleted block of items 113–137 and item 97, or confirm they were intentionally removed; fill in the empty criterion for section 19; remove the duplicate rows for items 186 and 192."),
    ("Standardise the language", "Make the form consistently bilingual (Afaan Oromoo + Amharic) or consistently monolingual; at minimum translate the three Amharic-only headings in sections 20–22."),
    ("Add a footer with page numbers and form version", "A 13-page inspection form should carry page numbers, the form's version / issue date and the issuing directorate in the footer, so printed copies can be traced."),
]
for lead, rest in recs:
    add_bullet(rest, bold_lead=lead + " — ")

doc.add_paragraph()
note = doc.add_paragraph()
rn = note.add_run(
    "Note on method: this analysis was produced by extracting the document text with pandoc and "
    "parsing its structure with python-docx. The file was also rendered to PDF (13 pages) to "
    "confirm the page layout. The numbers cited above (missing item 97, missing items 113–137, "
    "duplicate items 147–150 / 186 / 192, missing section 14, the garbled header and the "
    "character-by-character sub-headings) were verified directly against the extracted table "
    "rows, not estimated."
)
rn.italic = True
rn.font.size = Pt(9)
rn.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

doc.save(OUT)
print("Saved:", OUT)
