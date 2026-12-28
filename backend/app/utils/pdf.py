# PDF export helpers
import io
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def markdown_to_pdf_bytes(title: str, markdown_content: str) -> bytes:
    """Generate a clean research report PDF from markdown content."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=54,
        leftMargin=54,
        topMargin=54,
        bottomMargin=54,
    )
    
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#0F172A'),
        spaceAfter=12,
    )
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['BodyText'],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#334155'),
        spaceAfter=8,
    )
    disclaimer_style = ParagraphStyle(
        'DocDisclaimer',
        parent=styles['Italic'],
        fontSize=8,
        leading=11,
        textColor=colors.HexColor('#64748B'),
        spaceBefore=16,
    )

    story = [
        Paragraph(title, title_style),
        Spacer(1, 12),
    ]

    for line in markdown_content.split('\n'):
        line_clean = line.strip()
        if not line_clean:
            story.append(Spacer(1, 6))
            continue
        # Strip simple markdown header tags for PDF text
        if line_clean.startswith('### '):
            h_style = ParagraphStyle('H3', parent=styles['Heading3'], fontSize=12, leading=15, textColor=colors.HexColor('#1E293B'))
            story.append(Paragraph(line_clean[4:], h_style))
        elif line_clean.startswith('## '):
            h_style = ParagraphStyle('H2', parent=styles['Heading2'], fontSize=14, leading=18, textColor=colors.HexColor('#1E293B'))
            story.append(Paragraph(line_clean[3:], h_style))
        elif line_clean.startswith('# '):
            story.append(Paragraph(line_clean[2:], title_style))
        else:
            story.append(Paragraph(line_clean, body_style))

    story.append(Spacer(1, 16))
    story.append(Paragraph("DISCLAIMER: GeoLens reports are for research and educational analysis only, never investment advice.", disclaimer_style))

    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()
