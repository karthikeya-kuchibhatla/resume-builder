"""
Single-page ATS resume generator.

Core idea: binary-search over font size to find the LARGEST font that still
lets the whole resume fit on exactly one page. This guarantees:
  - the page is never mostly empty (font is maximized)
  - content never spills to a second page (hard constraint)
without ever dropping bullet points to make things fit.
"""

from io import BytesIO
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.units import inch
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.lib import colors


MARGIN = 0.45 * inch


def build_styles(font_size: float):
    """All styles scale off a single base font size."""
    name_size = font_size + 8
    heading_size = font_size + 1
    body_size = font_size
    leading = font_size * 1.18

    return {
        "name": ParagraphStyle(
            "name", fontName="Helvetica-Bold", fontSize=name_size,
            leading=name_size * 1.1, spaceAfter=2,
        ),
        "contact": ParagraphStyle(
            "contact", fontName="Helvetica", fontSize=body_size - 0.5,
            leading=leading, spaceAfter=6, textColor=colors.HexColor("#333333"),
        ),
        "section": ParagraphStyle(
            "section", fontName="Helvetica-Bold", fontSize=heading_size,
            leading=heading_size * 1.2, spaceBefore=6, spaceAfter=3,
            textColor=colors.HexColor("#1a1a1a"), borderColor=colors.HexColor("#1a1a1a"),
        ),
        "body": ParagraphStyle(
            "body", fontName="Helvetica", fontSize=body_size,
            leading=leading, spaceAfter=1, alignment=TA_LEFT,
        ),
        "bullet": ParagraphStyle(
            "bullet", fontName="Helvetica", fontSize=body_size,
            leading=leading, leftIndent=10, spaceAfter=1,
        ),
        "role_line": ParagraphStyle(
            "role_line", fontName="Helvetica-Bold", fontSize=body_size,
            leading=leading, spaceAfter=0,
        ),
        "date_line": ParagraphStyle(
            "date_line", fontName="Helvetica-Oblique", fontSize=body_size - 0.5,
            leading=leading, alignment=2,  # right align
        ),
    }


def _section_header(text, styles):
    p = Paragraph(f'<font color="#1a1a1a">{text.upper()}</font>', styles["section"])
    return p


def build_story(data: dict, font_size: float):
    styles = build_styles(font_size)
    story = []

    # Name + contact
    story.append(Paragraph(data.get("name", ""), styles["name"]))
    contact_bits = [c for c in [
        data.get("email"), data.get("phone"), data.get("linkedin"), data.get("location")
    ] if c]
    story.append(Paragraph(" | ".join(contact_bits), styles["contact"]))

    # Summary
    if data.get("summary"):
        story.append(_section_header("Professional Summary", styles))
        story.append(Paragraph(data["summary"], styles["body"]))
        story.append(Spacer(1, 4))

    # Experience
    if data.get("experience"):
        story.append(_section_header("Experience", styles))
        for exp in data["experience"]:
            row = Table(
                [[
                    Paragraph(f'{exp.get("title","")} — {exp.get("company","")}', styles["role_line"]),
                    Paragraph(exp.get("dates", ""), styles["date_line"]),
                ]],
                colWidths=[4.7 * inch, 2.0 * inch],
            )
            row.setStyle(TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
            ]))
            story.append(row)
            for bullet in exp.get("bullets", []):
                story.append(Paragraph(f"• {bullet}", styles["bullet"]))
            story.append(Spacer(1, 3))

    # Projects
    if data.get("projects"):
        story.append(_section_header("Projects", styles))
        for proj in data["projects"]:
            story.append(Paragraph(f'<b>{proj.get("name","")}</b>', styles["body"]))
            for bullet in proj.get("bullets", []):
                story.append(Paragraph(f"• {bullet}", styles["bullet"]))
            story.append(Spacer(1, 3))

    # Education
    if data.get("education"):
        story.append(_section_header("Education", styles))
        for edu in data["education"]:
            story.append(Paragraph(
                f'{edu.get("degree","")}, {edu.get("school","")} ({edu.get("dates","")})',
                styles["body"],
            ))
        story.append(Spacer(1, 3))

    # Skills
    if data.get("skills"):
        story.append(_section_header("Skills", styles))
        story.append(Paragraph(", ".join(data["skills"]), styles["body"]))

    return story


def render_at_size(data: dict, font_size: float):
    """Render the resume at a given font size, return (pdf_bytes, page_count)."""
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=LETTER,
        topMargin=MARGIN,
        bottomMargin=MARGIN,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        title=data.get("name", "Resume"),
    )
    story = build_story(data, font_size)

    page_count = {"n": 0}

    def _count(canvas, _doc):
        page_count["n"] += 1

    doc.build(story, onFirstPage=_count, onLaterPages=_count)
    return buffer.getvalue(), page_count["n"]


def generate_single_page_resume(data: dict, lo: float = 6.0, hi: float = 13.0, tolerance: float = 0.25):
    """
    Binary search for the largest font size that still fits on one page.
    Never drops content -- if even `lo` doesn't fit on one page, we return
    the best (smallest/most-likely-to-fit) attempt rather than truncating.
    """
    best_pdf, best_pages = render_at_size(data, lo)
    best_size = lo

    if best_pages > 1:
        # Even the smallest allowed size overflows -- return it anyway,
        # caller can decide how to warn the user.
        return best_pdf, lo, False

    low, high = lo, hi
    while high - low > tolerance:
        mid = (low + high) / 2
        pdf_bytes, pages = render_at_size(data, mid)
        if pages <= 1:
            best_pdf, best_size, best_pages = pdf_bytes, mid, pages
            low = mid
        else:
            high = mid

    return best_pdf, round(best_size, 2), True
