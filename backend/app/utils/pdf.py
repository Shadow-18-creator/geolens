"""Convert markdown report text into a clean PDF document."""
import io
import re
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer


def _format_inline(text: str) -> str:
    """Escape XML characters safely and convert simple markdown bold to HTML."""
    safe = escape(text)
    safe = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", safe)
    return safe


def markdown_to_pdf_bytes(title: str, markdown_content: str) -> bytes:
    """Generate a research report PDF from markdown text."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=54,
        leftMargin=54,
        topMargin=54,
        bottomMargin=54,
    )

    base = getSampleStyleSheet()
    title_style = ParagraphStyle("DocTitle", parent=base["Heading1"], fontSize=18, leading=22, textColor=colors.HexColor("#0F172A"), spaceAfter=10)
    h2_style = ParagraphStyle("DocH2", parent=base["Heading2"], fontSize=13, leading=17, textColor=colors.HexColor("#1E293B"), spaceBefore=8, spaceAfter=4)
    h3_style = ParagraphStyle("DocH3", parent=base["Heading3"], fontSize=11, leading=14, textColor=colors.HexColor("#1E293B"), spaceBefore=6, spaceAfter=3)
    body_style = ParagraphStyle("DocBody", parent=base["BodyText"], fontSize=10, leading=14, textColor=colors.HexColor("#334155"), spaceAfter=6)
    disclaimer_style = ParagraphStyle("DocDisclaimer", parent=base["Italic"], fontSize=8, leading=11, textColor=colors.HexColor("#64748B"), spaceBefore=14)

    story = [Paragraph(_format_inline(title), title_style), Spacer(1, 8)]

    for raw_line in markdown_content.split("\n"):
        line = raw_line.strip()
        if not line or line == "---":
            story.append(Spacer(1, 5))
            continue
        if line.startswith("### "):
            story.append(Paragraph(_format_inline(line[4:]), h3_style))
        elif line.startswith("## "):
            story.append(Paragraph(_format_inline(line[3:]), h2_style))
        elif line.startswith("# "):
            story.append(Paragraph(_format_inline(line[2:]), title_style))
        else:
            story.append(Paragraph(_format_inline(line), body_style))

    story.append(Spacer(1, 14))
    story.append(
        Paragraph(
            "DISCLAIMER: GeoLens reports are for research and educational analysis only, never investment advice.",
            disclaimer_style,
        )
    )

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()
