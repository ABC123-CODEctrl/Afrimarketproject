"""
Convertit reports/Resume_Executif_AfriMarket.md en .docx formaté.
Exécuter depuis la racine du projet : ./venv/Scripts/python.exe reports/build_docx.py
"""
import re
from pathlib import Path

from docx import Document
from docx.shared import Pt, Cm

ROOT = Path(__file__).resolve().parent.parent

with open(ROOT / "reports" / "Resume_Executif_AfriMarket.md", encoding="utf-8") as f:
    md_text = f.read()

doc = Document()

style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)

for section in doc.sections:
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)


def add_inline(paragraph, text):
    parts = re.split(r'(\*\*.*?\*\*)', text)
    for part in parts:
        if part.startswith('**') and part.endswith('**'):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        else:
            run = paragraph.add_run(part)


lines = md_text.splitlines()
i = 0
table_rows = []


def flush_table():
    global table_rows
    if not table_rows:
        return
    header = table_rows[0]
    body = [r for r in table_rows[1:] if not re.match(r'^[\s\-\|:]+$', r)]
    cells_header = [c.strip() for c in header.strip('|').split('|')]
    t = doc.add_table(rows=1, cols=len(cells_header))
    t.style = "Light Grid Accent 1"
    for j, c in enumerate(cells_header):
        t.rows[0].cells[j].text = c
        for p in t.rows[0].cells[j].paragraphs:
            for r in p.runs:
                r.bold = True
    for row in body:
        cells = [c.strip() for c in row.strip('|').split('|')]
        row_cells = t.add_row().cells
        for j, c in enumerate(cells):
            if j < len(row_cells):
                row_cells[j].text = c
    table_rows = []


while i < len(lines):
    line = lines[i]
    stripped = line.strip()

    if stripped.startswith('|'):
        table_rows.append(stripped)
        i += 1
        continue
    else:
        if table_rows:
            flush_table()

    if stripped == '' or stripped == '---':
        i += 1
        continue
    if stripped.startswith('# '):
        doc.add_heading(stripped[2:], level=0)
    elif stripped.startswith('## '):
        doc.add_heading(stripped[3:], level=1)
    elif stripped.startswith('### '):
        doc.add_heading(stripped[4:], level=2)
    elif re.match(r'^\d+\.\s', stripped):
        p = doc.add_paragraph(style="List Number")
        add_inline(p, re.sub(r'^\d+\.\s', '', stripped))
    elif stripped.startswith('- ') or stripped.startswith('* '):
        p = doc.add_paragraph(style="List Bullet")
        add_inline(p, stripped[2:])
    else:
        p = doc.add_paragraph()
        add_inline(p, stripped)
    i += 1

flush_table()

out_path = ROOT / "reports" / "Resume_Executif_AfriMarket.docx"
doc.save(out_path)
print("docx généré :", out_path)
