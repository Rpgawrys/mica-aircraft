#!/usr/bin/env python3
"""Render evidence_content.py entries into real .pdf / .txt files, then zip
the whole AutoGraph package (xlsx + evidence/) into one deliverable.

Cyrillic text needs a Unicode-capable font embedded in the PDF - reportlab's
built-in base fonts (Helvetica, Times) don't have Cyrillic glyphs. Registers
the system's Arial Unicode.ttf (present on macOS at /Library/Fonts/) for that.

Usage:
    python3 build_xlsx.py       # must run first - produces the xlsx
    python3 render_evidence.py  # renders evidence + zips everything
"""

# NOTE (Su-35S documents are overridden) ---------------------------------------
# The 20 Su-35S Flanker-E documents in this corpus are NO LONGER generated from
# evidence_content.py. They were expanded to full length (median ~260 words,
# multi-section) and now live in:
#     Dod_KG_Aircraft/su35s_expanded.py       (strong variant - names the aircraft)
#     Dod_KG_Aircraft/su35s_weak_variant.py   (weak variant  - never names it)
# and are written into both corpora by:
#     Dod_KG_Aircraft/propagate_su35s.py
#
# Running THIS script will overwrite those 20 files with the old one-paragraph
# stubs. If you run it, re-run propagate_su35s.py afterwards to restore them.
# ------------------------------------------------------------------------------


from pathlib import Path
from xml.sax.saxutils import escape
from zipfile import ZipFile

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from evidence_content import EVIDENCE

HERE = Path(__file__).parent
OUT_DIR = HERE / "autograph_package"
EVIDENCE_DIR = OUT_DIR / "evidence"
XLSX_FILE = OUT_DIR / "aircraft_kg_base_data.xlsx"
ZIP_FILE = HERE / "Dod_KG_Aircraft_autograph_package.zip"

FONT_PATH = "/Library/Fonts/Arial Unicode.ttf"
FONT_NAME = "ArialUnicodeMS"

pdfmetrics.registerFont(TTFont(FONT_NAME, FONT_PATH))

TITLE_STYLE = ParagraphStyle("TitleStyle", fontName=FONT_NAME, fontSize=15, leading=19, spaceAfter=10)
META_STYLE = ParagraphStyle("MetaStyle", fontName=FONT_NAME, fontSize=9, leading=13, textColor="#555555", spaceAfter=16)
BODY_STYLE = ParagraphStyle("BodyStyle", fontName=FONT_NAME, fontSize=11, leading=16, spaceAfter=10)


def render_pdf(entry, path):
    doc = SimpleDocTemplate(
        str(path), pagesize=letter,
        topMargin=0.9 * inch, bottomMargin=0.9 * inch,
        leftMargin=0.9 * inch, rightMargin=0.9 * inch,
    )
    story = [
        Paragraph(escape(entry["title"]), TITLE_STYLE),
        Paragraph(f"{escape(entry['doc_type'])} — {escape(entry['source_name'])} — {entry['date']}", META_STYLE),
        Spacer(1, 4),
        Paragraph(escape(entry["body"]), BODY_STYLE),
    ]
    doc.build(story)


def render_txt(entry, path):
    lines = [
        entry["title"],
        "=" * len(entry["title"]),
        "",
        entry["doc_type"],
        f"Source: {entry['source_name']}",
        f"Date: {entry['date']}",
        "",
        entry["body"],
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def main():
    if not XLSX_FILE.exists():
        raise SystemExit(f"{XLSX_FILE} not found - run build_xlsx.py first")

    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    for entry in EVIDENCE:
        path = EVIDENCE_DIR / entry["filename"]
        if entry["format"] == "pdf":
            render_pdf(entry, path)
        else:
            render_txt(entry, path)
    print(f"Rendered {len(EVIDENCE)} evidence files into {EVIDENCE_DIR}")

    with ZipFile(ZIP_FILE, "w") as zf:
        zf.write(XLSX_FILE, arcname=XLSX_FILE.name)
        for f in sorted(EVIDENCE_DIR.iterdir()):
            zf.write(f, arcname=f"evidence/{f.name}")
    print(f"Wrote {ZIP_FILE}")


if __name__ == "__main__":
    main()
