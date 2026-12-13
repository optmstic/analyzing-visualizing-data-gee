"""
08_build_pdf_report.py
Compiles report/avd_portugal_ghg_report.md + 300-DPI IBCS charts into a
publication-grade, Rui Mendes / IBCS-styled PDF:
  report/avd_portugal_ghg_report.pdf

Features:
- Bundled DejaVu Sans Unicode fonts (zero missing glyphs for CO₂, CH₄, −, →, €).
- Dedicated IBCS Navy/White cover page with clean [Student Name — ID] placeholders.
- Automatic Portrait A4 for chapters + dedicated Landscape A4 page for Chapter 5 ("The Page").
- Running header + "Page X of Y" footer on all content pages.
"""
import os
import re
os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib")

import matplotlib
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame, NextPageTemplate, PageBreak,
    Paragraph, Spacer, Image, Table, TableStyle, HRFlowable, KeepTogether,
)

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MD_PATH = os.path.join(PROJECT_ROOT, "report", "avd_portugal_ghg_report.md")
PDF_PATH = os.path.join(PROJECT_ROOT, "report", "avd_portugal_ghg_report.pdf")

# Official Rui Mendes + IBCS Palette
NAVY = colors.HexColor("#1F3864")
CHARCOAL = colors.HexColor("#262626")
TEXT_DARK = colors.HexColor("#333333")
GREY_DARK = colors.HexColor("#595959")
GREY = colors.HexColor("#7F7F7F")
GREY_LIGHT = colors.HexColor("#D9D9D9")
GREY_PALE = colors.HexColor("#F5F7FA")
AMBER = colors.HexColor("#D95F02")
WHITE = colors.white

# Register bundled Matplotlib DejaVu Sans TTF fonts (100% portable Unicode)
FONT_DIR = os.path.join(matplotlib.get_data_path(), "fonts", "ttf")
pdfmetrics.registerFont(TTFont("DejaVu", os.path.join(FONT_DIR, "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-Italic", os.path.join(FONT_DIR, "DejaVuSans-Oblique.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-BoldItalic", os.path.join(FONT_DIR, "DejaVuSans-BoldOblique.ttf")))
pdfmetrics.registerFontFamily(
    "DejaVu",
    normal="DejaVu",
    bold="DejaVu-Bold",
    italic="DejaVu-Italic",
    boldItalic="DejaVu-BoldItalic",
)


class NumberedCanvas(canvas.Canvas):
    """Two-pass canvas for exact 'Page X of Y' footers (skipping cover page 1)."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_chrome(total_pages)
            super().showPage()
        super().save()

    def _draw_chrome(self, total_pages: int):
        page_num = self._pageNumber
        w, h = self._pagesize
        if page_num == 1:
            # Cover page left vertical Navy accent stripe
            self.saveState()
            self.setFillColor(NAVY)
            self.rect(0, 0, 12 * mm, h, fill=1, stroke=0)
            self.restoreState()
            return

        # Content pages (Portrait or Landscape): crisp IBCS header & footer
        margin = 18 * mm
        self.saveState()
        # Top running header
        self.setFont("DejaVu", 7.8)
        self.setFillColor(GREY)
        self.drawString(margin, h - 12.5 * mm, "Portugal's Decarbonisation Ledger (1990–2024)  ·  LusoTransição Capital, S.A.")
        self.drawRightString(w - margin, h - 12.5 * mm, "NOVA IMS  ·  AVD 2026/2027")
        self.setStrokeColor(GREY_LIGHT)
        self.setLineWidth(0.6)
        self.line(margin, h - 14.5 * mm, w - margin, h - 14.5 * mm)

        # Bottom running footer
        self.line(margin, 14.0 * mm, w - margin, 14.0 * mm)
        self.drawString(margin, 9.5 * mm, "Prepared for Rui Mendes, CEO  ·  Source: Eurostat env_air_gge (02/06/2026)")
        self.drawRightString(w - margin, 9.5 * mm, f"Page {page_num} of {total_pages}")
        self.restoreState()


def md_inline_to_rl(text: str, is_header: bool = False) -> str:
    """Convert inline Markdown (**bold**, *italic*, `code`) into ReportLab XML markup."""
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    if is_header:
        # Keep table header text crisp white (never dark navy on navy!)
        text = re.sub(r"`([^`]+)`", r"\1", text)
    else:
        text = re.sub(r"`([^`]+)`", r'<font face="DejaVu" size="8.4" color="#1F3864">\1</font>', text)
    text = re.sub(r"\*\*\*([^*]+)\*\*\*", r"<b><i>\1</i></b>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", text)
    return text


def build_styles() -> dict:
    return {
        "cover_kicker": ParagraphStyle(
            "cover_kicker", fontName="DejaVu-Bold", fontSize=9.5, leading=13,
            textColor=GREY, spaceAfter=8,
        ),
        "cover_title": ParagraphStyle(
            "cover_title", fontName="DejaVu-Bold", fontSize=23, leading=30,
            textColor=NAVY, spaceAfter=12,
        ),
        "cover_sub": ParagraphStyle(
            "cover_sub", fontName="DejaVu", fontSize=11.5, leading=16.5,
            textColor=GREY_DARK, spaceAfter=22,
        ),
        "cover_meta": ParagraphStyle(
            "cover_meta", fontName="DejaVu", fontSize=9.8, leading=15.5,
            textColor=TEXT_DARK, spaceAfter=4,
        ),
        "h2": ParagraphStyle(
            "h2", fontName="DejaVu-Bold", fontSize=14.5, leading=19,
            textColor=NAVY, spaceBefore=14, spaceAfter=6, keepWithNext=True,
        ),
        "h3": ParagraphStyle(
            "h3", fontName="DejaVu-Bold", fontSize=11.2, leading=15,
            textColor=CHARCOAL, spaceBefore=10, spaceAfter=4, keepWithNext=True,
        ),
        "h4": ParagraphStyle(
            "h4", fontName="DejaVu-Bold", fontSize=10.0, leading=14,
            textColor=NAVY, spaceBefore=8, spaceAfter=3, keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "body", fontName="DejaVu", fontSize=9.3, leading=14.0,
            textColor=TEXT_DARK, spaceAfter=6,
        ),
        "bullet": ParagraphStyle(
            "bullet", fontName="DejaVu", fontSize=9.1, leading=13.4,
            textColor=TEXT_DARK, leftIndent=14, firstLineIndent=-10, spaceAfter=3.2,
        ),
        "quote": ParagraphStyle(
            "quote", fontName="DejaVu", fontSize=9.6, leading=14.5,
            textColor=NAVY, leftIndent=4, rightIndent=4,
        ),
        "caption": ParagraphStyle(
            "caption", fontName="DejaVu-Italic", fontSize=8.0, leading=11,
            textColor=GREY, alignment=TA_CENTER, spaceBefore=3, spaceAfter=10,
        ),
        "tbl_hdr": ParagraphStyle(
            "tbl_hdr", fontName="DejaVu-Bold", fontSize=7.8, leading=10.2, textColor=WHITE,
        ),
        "tbl_cell": ParagraphStyle(
            "tbl_cell", fontName="DejaVu", fontSize=7.4, leading=10.0, textColor=TEXT_DARK,
        ),
    }


def make_scaled_image(img_path: str, max_w: float, max_h: float) -> Image:
    with PILImage.open(img_path) as im:
        pw, ph = im.size
    ratio = min(max_w / pw, max_h / ph)
    return Image(img_path, width=pw * ratio, height=ph * ratio)


def build_pdf():
    with open(MD_PATH, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    styles = build_styles()
    pw, ph = A4
    lw, lh = landscape(A4)
    margin = 18 * mm

    doc = BaseDocTemplate(
        PDF_PATH,
        pagesize=A4,
        title="Portugal's Decarbonisation Ledger (1990–2024)",
        author="NOVA IMS AVD Project Group",
    )

    cover_frame = Frame(26 * mm, 22 * mm, pw - 44 * mm, ph - 44 * mm, id="cover")
    port_frame = Frame(margin, 19 * mm, pw - 2 * margin, ph - 38 * mm, id="portrait")
    land_frame = Frame(margin, 18 * mm, lw - 2 * margin, lh - 36 * mm, id="landscape")

    doc.addPageTemplates([
        PageTemplate(id="cover", frames=[cover_frame], pagesize=A4),
        PageTemplate(id="portrait", frames=[port_frame], pagesize=A4),
        PageTemplate(id="landscape", frames=[land_frame], pagesize=landscape(A4)),
    ])

    story = []

    # --- COVER PAGE ---
    story.append(Spacer(1, 18 * mm))
    story.append(Paragraph("NOVA IMS  ·  ANALYZING AND VISUALIZING DATA (AVD 2026/2027)", styles["cover_kicker"]))
    story.append(Paragraph(
        "Portugal's Decarbonisation Ledger (1990–2024):<br/>Reallocating Transition Capital from Power to Transport and Non-CO₂",
        styles["cover_title"],
    ))
    story.append(Paragraph(
        "An IBCS-standardised, part-to-whole audit of Portugal's greenhouse gas inventory (Eurostat env_air_gge) prepared for CEO Rui Mendes.",
        styles["cover_sub"],
    ))
    story.append(HRFlowable(width="100%", thickness=1.2, color=NAVY, spaceAfter=14))

    meta_lines = [
        "<b>Assigned Reader Persona:</b>  Rui Mendes (47-year-old CEO, former statutory auditor)",
        "<b>Organisation Scenario:</b>  LusoTransição Capital, S.A. — €500M Portuguese Decarbonisation Mandate (2026–2030)",
        "<b>Group Members:</b>  [Student Name 1 — ID]  ·  [Student Name 2 — ID]  ·  [Student Name 3 — ID]",
        "<b>Primary Dataset:</b>  Eurostat env_air_gge (ESTAT:ENV_AIR_GGE 1.0), updated 02/06/2026 (1990–2024, kt / Mt CO₂e)",
        "<b>Reproducibility:</b>  Python Star Schema + Executed Jupyter Notebook + Power BI DAX Blueprint",
    ]
    for m in meta_lines:
        story.append(Paragraph(m, styles["cover_meta"]))

    story.append(Spacer(1, 14 * mm))

    # Big Idea Executive Callout Card on Cover
    big_idea_p = Paragraph(
        "<b>BIG IDEA (ONE SENTENCE)</b><br/><br/>"
        "Because Portugal's coal phase-out has already delivered <b>61.4%</b> of its 2005–2024 gross emissions cut "
        "(<b>−34.48 Mt CO₂e</b>), further national progress is now constrained by stalled <b>Domestic Transport "
        "(35.2% of 2024 gross)</b>, elevated <b>non-CO₂ gases (29.7%, +9.8 pp above EU27)</b>, and <b>+7.42 Mt CO₂e</b> "
        "of volatile land-use emissions and off-balance-sheet international bunkers — requiring <b>Rui Mendes</b> to "
        "reallocate LusoTransição Capital's 2026–2030 mandate away from power generation toward fleet electrification, "
        "landfill and agricultural methane abatement, and strict full-scope carbon accounting.",
        styles["quote"],
    )
    bi_tbl = Table([[big_idea_p]], colWidths=[pw - 44 * mm])
    bi_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), GREY_PALE),
        ("LINEBEFORE", (0, 0), (0, -1), 3.5, NAVY),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 14),
    ]))
    story.append(bi_tbl)

    story.append(NextPageTemplate("portrait"))
    story.append(PageBreak())

    # --- PARSE MARKDOWN BODY (skip cover header lines up to "## Executive Summary") ---
    start_idx = next(i for i, ln in enumerate(lines) if ln.startswith("## Executive Summary"))
    body_lines = lines[start_idx:]

    portrait_w = pw - 2 * margin
    land_w = lw - 2 * margin
    land_h = lh - 44 * mm

    i = 0
    while i < len(body_lines):
        ln = body_lines[i].strip()

        if not ln or ln == "---":
            i += 1
            continue

        # Markdown Table (Appendices only)
        if ln.startswith("|"):
            tbl_lines = []
            while i < len(body_lines) and body_lines[i].strip().startswith("|"):
                tbl_lines.append(body_lines[i].strip())
                i += 1
            # Parse header + rows (skip separator row containing ---)
            parsed = []
            for tl in tbl_lines:
                cells = [c.strip() for c in tl.strip("|").split("|")]
                if all(set(c) <= set("-: ") for c in cells):
                    continue
                parsed.append(cells)
            if parsed:
                ncols = len(parsed[0])
                col_w = [portrait_w / ncols] * ncols
                if ncols == 4:
                    col_w = [portrait_w * 0.28, portrait_w * 0.19, portrait_w * 0.25, portrait_w * 0.28]
                elif ncols == 5:
                    col_w = [portrait_w * 0.36, portrait_w * 0.17, portrait_w * 0.23, portrait_w * 0.13, portrait_w * 0.11]
                data = []
                for r_idx, row in enumerate(parsed):
                    st = styles["tbl_hdr"] if r_idx == 0 else styles["tbl_cell"]
                    data.append([Paragraph(md_inline_to_rl(c, is_header=(r_idx == 0)), st) for c in row])
                t = Table(data, colWidths=col_w, repeatRows=1)
                t.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, GREY_PALE]),
                    ("GRID", (0, 0), (-1, -1), 0.4, GREY_LIGHT),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                    ("LEFTPADDING", (0, 0), (-1, -1), 5),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ]))
                story.append(Spacer(1, 3))
                story.append(t)
                story.append(Spacer(1, 6))
            continue

        # Headings
        if ln.startswith("## "):
            heading_txt = ln[3:].strip()
            if heading_txt.startswith("Chapter 5"):
                # Open Chapter 5 directly on a crisp Landscape A4 page with The Page front-and-center!
                story.append(NextPageTemplate("landscape"))
                story.append(PageBreak())
                story.append(Paragraph(md_inline_to_rl(heading_txt), styles["h2"]))
                story.append(HRFlowable(width="100%", thickness=0.9, color=NAVY, spaceAfter=4))
                i += 1
                continue
            if heading_txt.startswith("Chapter ") or heading_txt.startswith("Appendices"):
                story.append(PageBreak())
            story.append(Paragraph(md_inline_to_rl(heading_txt), styles["h2"]))
            story.append(HRFlowable(width="100%", thickness=0.9, color=NAVY, spaceAfter=8))
            i += 1
            continue

        # Bundle h3/h4 heading with immediately following image so headings are NEVER orphaned!
        if ln.startswith("### ") or ln.startswith("#### "):
            is_h3 = ln.startswith("### ")
            h_para = Paragraph(md_inline_to_rl(ln[4:].strip() if is_h3 else ln[5:].strip()),
                               styles["h3"] if is_h3 else styles["h4"])
            # Look ahead past blank lines for an image
            j = i + 1
            while j < len(body_lines) and not body_lines[j].strip():
                j += 1
            if j < len(body_lines):
                img_m = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", body_lines[j].strip())
                if img_m and os.path.basename(img_m.group(2)) != "the_page_executive_dashboard.png":
                    caption, rel_path = img_m.group(1), img_m.group(2)
                    abs_img = os.path.normpath(os.path.join(os.path.dirname(MD_PATH), rel_path))
                    img_flow = make_scaled_image(abs_img, portrait_w, 85 * mm)
                    cap_flow = Paragraph(md_inline_to_rl(caption), styles["caption"])
                    story.append(KeepTogether([h_para, Spacer(1, 2), img_flow, cap_flow]))
                    i = j + 1
                    continue
            story.append(h_para)
            i += 1
            continue

        # Blockquote
        if ln.startswith("> "):
            q_txt = md_inline_to_rl(ln[2:].strip())
            qp = Table([[Paragraph(q_txt, styles["quote"])]], colWidths=[portrait_w])
            qp.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), GREY_PALE),
                ("LINEBEFORE", (0, 0), (0, -1), 3.0, NAVY),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ]))
            story.append(qp)
            story.append(Spacer(1, 8))
            i += 1
            continue

        # Embedded Image: ![caption](../charts/file.png)
        img_m = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", ln)
        if img_m:
            caption, rel_path = img_m.group(1), img_m.group(2)
            abs_img = os.path.normpath(os.path.join(os.path.dirname(MD_PATH), rel_path))
            if os.path.basename(abs_img) == "the_page_executive_dashboard.png":
                # Already on Landscape A4 from "## Chapter 5" — fit cleanly beneath intro paragraph, then return to Portrait
                story.append(Spacer(1, 2))
                story.append(make_scaled_image(abs_img, land_w, land_h - 40 * mm))
                story.append(NextPageTemplate("portrait"))
                story.append(PageBreak())
            else:
                img_flow = make_scaled_image(abs_img, portrait_w, 85 * mm)
                cap_flow = Paragraph(md_inline_to_rl(caption), styles["caption"])
                story.append(KeepTogether([Spacer(1, 3), img_flow, cap_flow]))
            i += 1
            continue

        # Bullets & numbered lists
        if ln.startswith("- ") or re.match(r"^\d+\.\s+", ln):
            if ln.startswith("- "):
                txt = "•  " + md_inline_to_rl(ln[2:].strip())
            else:
                txt = md_inline_to_rl(ln)
            story.append(Paragraph(txt, styles["bullet"]))
            i += 1
            continue

        # Standard paragraph
        story.append(Paragraph(md_inline_to_rl(ln), styles["body"]))
        i += 1

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Built publication PDF: {PDF_PATH} ({os.path.getsize(PDF_PATH):,} bytes)")


if __name__ == "__main__":
    build_pdf()
