#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Render the expanded Su-35S documents (su35s_expanded.py) into structured
multi-section PDFs and .txt files, replacing the single-paragraph originals.

Writes into ../Su-35S_Flanker-E_Documents/ , preserving each file's original
name and format so the folder and its MANIFEST stay valid.

Cyrillic needs an embedded Unicode font - reportlab's base fonts have no
Cyrillic glyphs - so Arial Unicode.ttf is registered for all body text.
"""

import pathlib
from xml.sax.saxutils import escape

from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (ListFlowable, ListItem, Paragraph,
                               SimpleDocTemplate, Spacer, Table, TableStyle)

from su35s_expanded import DOCS

FONT_PATH = "/Library/Fonts/Arial Unicode.ttf"
FONT = "ArialUnicodeMS"
pdfmetrics.registerFont(TTFont(FONT, FONT_PATH))

OUT = pathlib.Path(__file__).parent.parent / "Su-35S_Flanker-E_Documents"

INK = colors.HexColor("#1A1A1A")
GREY = colors.HexColor("#555555")
RULE = colors.HexColor("#9A9A9A")

S_TITLE = ParagraphStyle("t", fontName=FONT, fontSize=14.5, leading=18.5,
                         textColor=INK, spaceAfter=10)
S_H = ParagraphStyle("h", fontName=FONT, fontSize=10.5, leading=13.5,
                     textColor=INK, spaceBefore=11, spaceAfter=4)
S_P = ParagraphStyle("p", fontName=FONT, fontSize=9.8, leading=14.2,
                     textColor=INK, alignment=TA_JUSTIFY, spaceAfter=6)
S_LI = ParagraphStyle("li", fontName=FONT, fontSize=9.8, leading=13.6,
                      textColor=INK, spaceAfter=3)
S_META = ParagraphStyle("m", fontName=FONT, fontSize=8.8, leading=12.2,
                        textColor=GREY)
S_QUOTE = ParagraphStyle("q", fontName=FONT, fontSize=9.5, leading=14.5,
                         textColor=INK, leftIndent=16, rightIndent=10,
                         spaceBefore=3, spaceAfter=7)
S_FOOT = ParagraphStyle("f", fontName=FONT, fontSize=7.6, leading=10,
                        textColor=GREY, spaceBefore=16)


def kv_table(pairs, label_w=1.85, total_w=6.5):
    rows = [[Paragraph("<b>%s</b>" % escape(k), S_META),
             Paragraph(escape(str(v)), S_META)] for k, v in pairs]
    t = Table(rows, colWidths=[label_w * inch, (total_w - label_w) * inch])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 1.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
    ]))
    return t


def meta_block(pairs):
    t = kv_table(pairs)
    t.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 0.6, RULE),
        ("LINEBELOW", (0, -1), (-1, -1), 0.6, RULE),
        ("TOPPADDING", (0, 0), (-1, 0), 6),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 6),
    ]))
    return t


def build_pdf(path, blocks):
    doc = SimpleDocTemplate(str(path), pagesize=letter,
                            topMargin=0.85 * inch, bottomMargin=0.85 * inch,
                            leftMargin=1.0 * inch, rightMargin=1.0 * inch,
                            title=blocks[0][1])
    story = []
    for kind, val in blocks:
        if kind == "title":
            story.append(Paragraph("<b>%s</b>" % escape(val), S_TITLE))
        elif kind == "meta":
            story.append(meta_block(val))
            story.append(Spacer(1, 4))
        elif kind == "h":
            story.append(Paragraph("<b>%s</b>" % escape(val), S_H))
        elif kind == "p":
            story.append(Paragraph(escape(val), S_P))
        elif kind == "bullets":
            story.append(ListFlowable(
                [ListItem(Paragraph(escape(b), S_LI), leftIndent=14)
                 for b in val],
                bulletType="bullet", bulletFontName=FONT, bulletFontSize=8,
                start="•", leftIndent=12, spaceAfter=6))
        elif kind == "kv":
            story.append(Spacer(1, 2))
            story.append(kv_table(val))
            story.append(Spacer(1, 4))
        elif kind == "quote":
            for line in val.split("\n"):
                story.append(Paragraph("<i>%s</i>" % escape(line), S_QUOTE))
        elif kind == "sig":
            story.append(Paragraph(escape(val), S_FOOT))
    doc.build(story)


def wrap(text, width=88, indent=""):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if len(cur) + len(w) + 1 > width:
            lines.append(indent + cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(indent + cur)
    return lines


def build_txt(path, blocks):
    out = []
    for kind, val in blocks:
        if kind == "title":
            out.append(val)
            out.append("=" * min(len(val), 88))
            out.append("")
        elif kind == "meta":
            w = max(len(k) for k, _ in val)
            for k, v in val:
                out.append("%-*s : %s" % (w, k, v))
            out.append("")
            out.append("-" * 88)
            out.append("")
        elif kind == "h":
            out.append(val)
            out.append("")
        elif kind == "p":
            out.extend(wrap(val))
            out.append("")
        elif kind == "bullets":
            for b in val:
                ls = wrap(b, 84)
                out.append("  - " + ls[0])
                out.extend("    " + x for x in ls[1:])
            out.append("")
        elif kind == "kv":
            w = max(len(k) for k, _ in val)
            for k, v in val:
                out.append("    %-*s : %s" % (w, k, v))
            out.append("")
        elif kind == "quote":
            for line in val.split("\n"):
                for x in wrap(line, 82):
                    out.append("    | " + x)
            out.append("")
        elif kind == "sig":
            out.append("-" * 88)
            out.extend(wrap(val))
            out.append("")
    path.write_text("\n".join(out), encoding="utf-8")


def main():
    if not OUT.exists():
        raise SystemExit("missing folder: %s" % OUT)
    n_pdf = n_txt = 0
    for name, blocks in DOCS.items():
        dest = OUT / name
        if not dest.exists():
            raise SystemExit("unexpected filename (not in folder): %s" % name)
        if name.endswith(".pdf"):
            build_pdf(dest, blocks)
            n_pdf += 1
        else:
            build_txt(dest, blocks)
            n_txt += 1
    print("Rewrote %d PDFs and %d text files in %s" % (n_pdf, n_txt, OUT.name))


if __name__ == "__main__":
    main()
