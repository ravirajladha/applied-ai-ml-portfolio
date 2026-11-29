"""Convert docs/report/REPORT.md into docs/report/Group80.docx (Word).

Handles what the report uses: headings, paragraphs with **bold** and `code`, bullet and numbered
lists, pipe tables, fenced code blocks, horizontal rules and images that exist on disk (a missing
screenshot becomes a visible placeholder line, so nothing is silently dropped).

Run from the project folder after `pip install --only-binary=:all: -e ".[report]"`:
    .venv\\Scripts\\python.exe docs\\report\\export_docx.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "REPORT.md"
TARGET = HERE / "Group80.docx"

INLINE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)")
IMAGE = re.compile(r"^!\[(?P<alt>[^\]]*)\]\((?P<path>[^)]+)\)\s*$")


def add_inline(paragraph, text: str) -> None:
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            paragraph.add_run(part[2:-2]).bold = True
        elif part.startswith("`") and part.endswith("`"):
            run = paragraph.add_run(part[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(9.5)
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            paragraph.add_run(part[1:-1]).italic = True
        else:
            paragraph.add_run(part)


def add_table(doc, rows: list[list[str]]) -> None:
    header, body = rows[0], [r for r in rows[1:] if not all(set(c.strip()) <= set("-: ") for c in r)]
    table = doc.add_table(rows=1 + len(body), cols=len(header))
    table.style = "Light Grid Accent 1"
    for col, text in enumerate(header):
        cell = table.rows[0].cells[col]
        cell.text = ""
        add_inline(cell.paragraphs[0], text.strip())
        for run in cell.paragraphs[0].runs:
            run.bold = True
    for r, row in enumerate(body, start=1):
        for col in range(len(header)):
            cell = table.rows[r].cells[col]
            cell.text = ""
            add_inline(cell.paragraphs[0], row[col].strip() if col < len(row) else "")
    doc.add_paragraph()


def split_row(line: str) -> list[str]:
    return [c for c in line.strip().strip("|").split("|")]


def convert(source: Path = SOURCE, target: Path = TARGET) -> tuple[Path, int, int]:
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)
    lines = source.read_text(encoding="utf-8").splitlines()
    images = missing = 0
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if stripped.startswith("```"):
            block = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            para = doc.add_paragraph()
            run = para.add_run("\n".join(block))
            run.font.name = "Consolas"
            run.font.size = Pt(8.5)
            i += 1
            continue
        if stripped.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            add_table(doc, rows)
            continue
        image = IMAGE.match(stripped)
        if image:
            path = (source.parent / image["path"]).resolve()
            if path.is_file():
                doc.add_picture(str(path), width=Inches(6.2))
                doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
                caption = doc.add_paragraph(image["alt"])
                caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
                caption.runs[0].italic = True
                images += 1
            else:
                para = doc.add_paragraph()
                run = para.add_run(f"[Screenshot to add: {image['path']} ({image['alt']})]")
                run.italic = True
                run.font.color.rgb = RGBColor(0xC0, 0x30, 0x30)
                missing += 1
            i += 1
            continue
        heading = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if heading:
            doc.add_heading(heading[2], level=min(len(heading[1]) - 1, 3) if len(heading[1]) > 1 else 0)
        elif stripped == "---":
            doc.add_page_break()
        elif re.match(r"^[-*]\s+", stripped):
            add_inline(doc.add_paragraph(style="List Bullet"), re.sub(r"^[-*]\s+", "", stripped))
        elif re.match(r"^\d+\.\s+", stripped):
            add_inline(doc.add_paragraph(style="List Number"), re.sub(r"^\d+\.\s+", "", stripped))
        elif stripped:
            add_inline(doc.add_paragraph(), stripped)
        i += 1
    doc.save(target)
    return target, images, missing


if __name__ == "__main__":
    out, found, missing = convert()
    print(f"wrote {out} ({found} screenshots embedded, {missing} placeholders)")
    sys.exit(0)
