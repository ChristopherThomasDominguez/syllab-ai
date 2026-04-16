"""
Generate Phase3_Progress_Report.pdf using ReportLab.
Target: max 2 pages, professional university report style.
"""

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether
)
from reportlab.platypus import ListItem, ListFlowable

OUTPUT = "/Users/arminrad/Desktop/College/458/FinalProject/Phase3_Progress_Report.pdf"

# ── Brand palette ──────────────────────────────────────────────────────────────
NAVY   = colors.HexColor("#1A2B4A")
TEAL   = colors.HexColor("#00838F")
LTGRAY = colors.HexColor("#F5F6F8")
MGRAY  = colors.HexColor("#D0D3D8")
DGRAY  = colors.HexColor("#4A4F5A")
WHITE  = colors.white

def build_styles():
    base = getSampleStyleSheet()

    styles = {}

    styles["header_bar"] = ParagraphStyle(
        "header_bar",
        fontName="Helvetica-Bold",
        fontSize=17,
        textColor=WHITE,
        leading=22,
        alignment=TA_LEFT,
    )
    styles["subtitle"] = ParagraphStyle(
        "subtitle",
        fontName="Helvetica",
        fontSize=9,
        textColor=colors.HexColor("#CADDE8"),
        leading=14,
        alignment=TA_LEFT,
    )
    styles["section_title"] = ParagraphStyle(
        "section_title",
        fontName="Helvetica-Bold",
        fontSize=10.5,
        textColor=WHITE,
        leading=14,
        alignment=TA_LEFT,
        leftIndent=6,
    )
    styles["body"] = ParagraphStyle(
        "body",
        fontName="Helvetica",
        fontSize=8.5,
        textColor=DGRAY,
        leading=13,
        alignment=TA_JUSTIFY,
        spaceAfter=4,
    )
    styles["body_bold"] = ParagraphStyle(
        "body_bold",
        fontName="Helvetica-Bold",
        fontSize=8.5,
        textColor=NAVY,
        leading=13,
        spaceAfter=2,
    )
    styles["bullet"] = ParagraphStyle(
        "bullet",
        fontName="Helvetica",
        fontSize=8.5,
        textColor=DGRAY,
        leading=13,
        leftIndent=12,
        firstLineIndent=-8,
        spaceAfter=2,
    )
    styles["code_inline"] = ParagraphStyle(
        "code_inline",
        fontName="Courier",
        fontSize=7.5,
        textColor=colors.HexColor("#1A2B4A"),
        leading=11,
        spaceAfter=2,
    )
    styles["label"] = ParagraphStyle(
        "label",
        fontName="Helvetica-Bold",
        fontSize=7.5,
        textColor=TEAL,
        leading=11,
    )
    return styles


def section_header(title, styles):
    """Returns a colored section header block as a Table (full-width bar)."""
    tbl = Table(
        [[Paragraph(title, styles["section_title"])]],
        colWidths=[6.5 * inch],
    )
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("TOPPADDING",    (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING",   (0, 0), (-1, -1), 8),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 8),
        ("ROUNDEDCORNERS", [3]),
    ]))
    return tbl


def bullet_item(text, styles):
    return Paragraph(f"\u2022\u2002{text}", styles["bullet"])


def build_doc(styles):
    story = []
    SP = Spacer

    # ── HEADER TABLE ──────────────────────────────────────────────────────────
    header_left = [
        Paragraph("SyllabAI", styles["header_bar"]),
        Paragraph("Phase 3: Prototype Progress Report", ParagraphStyle(
            "hs", fontName="Helvetica", fontSize=11, textColor=WHITE, leading=15)),
    ]
    header_right = [
        Paragraph("CECS 458  |  Team 11", ParagraphStyle(
            "hr", fontName="Helvetica-Bold", fontSize=8.5, textColor=WHITE,
            alignment=1, leading=13)),
        Paragraph("Christopher Dominguez, Armine Rad, Arlena Ung", ParagraphStyle(
            "hr2", fontName="Helvetica", fontSize=7.5,
            textColor=colors.HexColor("#CADDE8"), alignment=1, leading=12)),
        Paragraph("Due: April 17, 2026", ParagraphStyle(
            "hr3", fontName="Helvetica-Oblique", fontSize=7.5,
            textColor=colors.HexColor("#CADDE8"), alignment=1, leading=12)),
    ]

    header_tbl = Table(
        [[header_left, header_right]],
        colWidths=[4.0 * inch, 2.5 * inch],
    )
    header_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), NAVY),
        ("TOPPADDING",    (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
        ("LEFTPADDING",   (0, 0), (-1, -1), 14),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 14),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(header_tbl)
    story.append(SP(1, 10))

    # ── SECTION 1: Prototype Overview ────────────────────────────────────────
    story.append(section_header("Section 1: Prototype Overview", styles))
    story.append(SP(1, 6))
    story.append(Paragraph(
        "SyllabAI is a Flask web application that accepts student-uploaded syllabus PDFs, "
        "extracts all academic deadlines using GPT-4o (OpenAI), and displays them in a unified, "
        "conflict-aware calendar with one-click export to Google Calendar.",
        styles["body"]
    ))
    story.append(SP(1, 4))
    story.append(Paragraph("Two prototype tiers were completed this phase:", styles["body"]))
    story.append(bullet_item(
        "<b>PoC (Proof of Concept):</b> Verified that an LLM can reliably extract structured event "
        "data from raw syllabus text across varied formats (tables, prose, footnotes).", styles))
    story.append(bullet_item(
        "<b>MVP (Minimum Viable Product):</b> Full web application with multi-file upload, AI extraction, "
        "color-coded FullCalendar view, cross-course conflict detection, and ICS export.", styles))
    story.append(SP(1, 8))

    # ── SECTION 2: AI Pipeline ────────────────────────────────────────────────
    story.append(section_header("Section 2: AI Pipeline", styles))
    story.append(SP(1, 6))

    pipeline_rows = [
        ["Model", "gpt-4o via OpenAI Python SDK"],
        ["PDF Input", "pdfplumber - handles text-layer and embedded table content"],
        ["Output Format", "Pydantic v2 structured output (client.beta.chat.completions.parse()) - zero post-processing"],
        ["Prompt Caching", "Automatic prefix caching for prompts >=1024 tokens; hits reported via prompt_tokens_details.cached_tokens"],
    ]
    tbl = Table(pipeline_rows, colWidths=[1.3 * inch, 5.2 * inch])
    tbl.setStyle(TableStyle([
        ("FONTNAME",  (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME",  (1, 0), (1, -1), "Helvetica"),
        ("FONTSIZE",  (0, 0), (-1, -1), 8),
        ("TEXTCOLOR", (0, 0), (0, -1), TEAL),
        ("TEXTCOLOR", (1, 0), (1, -1), DGRAY),
        ("TOPPADDING",    (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING",   (0, 0), (-1, -1), 6),
        ("BACKGROUND", (0, 0), (-1, 0), LTGRAY),
        ("BACKGROUND", (0, 2), (-1, 2), LTGRAY),
        ("LINEBELOW",  (0, 0), (-1, -2), 0.25, MGRAY),
        ("VALIGN",     (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(tbl)
    story.append(SP(1, 6))

    story.append(Paragraph("<b>Output Schema (Pydantic):</b>", styles["body_bold"]))
    story.append(bullet_item(
        "<b>ParsedSyllabus:</b> course_name, course_code, instructor, events[]", styles))
    story.append(bullet_item(
        "<b>AcademicEvent:</b> name, date (YYYY-MM-DD or null), type (exam / assignment / quiz / "
        "project / reading / lab / other), weight (high / medium / low), description", styles))

    story.append(SP(1, 5))
    story.append(Paragraph("<b>Fallback logic:</b>", styles["body_bold"]))
    story.append(bullet_item("Ambiguous dates set to null - never fabricated", styles))
    story.append(bullet_item("Image-only PDFs surface a user-visible error with the filename", styles))
    story.append(bullet_item("API failures logged per-file; remaining files continue processing", styles))

    story.append(SP(1, 5))

    # Success criteria inline table
    crit_rows = [
        [Paragraph("<b>Metric</b>", styles["label"]),
         Paragraph("<b>Target</b>", styles["label"]),
         Paragraph("<b>Measurement</b>", styles["label"])],
        ["Precision", "> 90%", "Returned events that match a real deadline"],
        ["Recall",    "> 85%", "Actual deadlines captured"],
        ["Date Coverage", "-", "Events with resolved date / total events (via /api/stats)"],
    ]
    ctbl = Table(crit_rows, colWidths=[1.5 * inch, 0.85 * inch, 4.15 * inch])
    ctbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0), TEAL),
        ("TEXTCOLOR",     (0, 0), (-1, 0), WHITE),
        ("FONTNAME",      (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE",      (0, 0), (-1, -1), 7.5),
        ("TOPPADDING",    (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING",   (0, 0), (-1, -1), 6),
        ("BACKGROUND",    (0, 2), (-1, 2), LTGRAY),
        ("LINEBELOW",     (0, 0), (-1, -2), 0.25, MGRAY),
        ("VALIGN",        (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(ctbl)
    story.append(SP(1, 8))

    # ── SECTION 3: Data Plan ──────────────────────────────────────────────────
    story.append(section_header("Section 3: Data Plan", styles))
    story.append(SP(1, 6))
    story.append(Paragraph(
        "<b>Test corpus:</b> Real CSULB syllabi collected across Engineering, Business, and Liberal Arts "
        "departments to cover structural diversity - table-based, prose-only, and hybrid formats.",
        styles["body"]
    ))
    story.append(Paragraph(
        "<b>Evaluation method:</b> LLM extraction output manually verified against source documents. "
        "Precision and recall computed per syllabus. Date coverage logged via the /api/stats endpoint.",
        styles["body"]
    ))
    story.append(Paragraph(
        "<b>Privacy:</b> Uploaded PDFs are processed entirely in-memory (pdfplumber reads from BytesIO). "
        "No syllabus content is stored to disk or logged. No user data is retained after the server session expires.",
        styles["body"]
    ))
    story.append(SP(1, 4))
    story.append(Paragraph("<b>Edge cases addressed:</b>", styles["body_bold"]))
    story.append(bullet_item("Image-only PDFs: flagged with an explicit error message", styles))
    story.append(bullet_item("Ambiguous dates (\"Week 3\", \"third Tuesday\"): set to null, not fabricated", styles))
    story.append(bullet_item("Year ambiguity: Jan-May mapped to 2026, Aug-Dec to 2025 (documented in system prompt)", styles))
    story.append(bullet_item("Recurring events: each occurrence extracted as a separate event", styles))
    story.append(SP(1, 8))

    # ── SECTION 4: Conflict Detection ─────────────────────────────────────────
    story.append(section_header("Section 4: Conflict Detection", styles))
    story.append(SP(1, 6))
    story.append(Paragraph(
        "Events are grouped by ISO week number. A week is flagged as a conflict if it contains "
        "<b>2+ high-weight events</b> or <b>4+ total events</b>. Severity is <i>critical</i> for "
        "3+ high-weight or 6+ total events in one week.",
        styles["body"]
    ))
    story.append(Paragraph(
        "The conflict sidebar lists each flagged week with a week label, event count, and per-event "
        "breakdown. Conflict weeks are highlighted in <b>orange</b> on the calendar (critical: <b>red</b>).",
        styles["body"]
    ))
    story.append(Paragraph(
        "This is <b>deterministic Python logic</b> - no LLM is used for conflict detection, "
        "making it fast, predictable, and trivially testable.",
        styles["body"]
    ))
    story.append(SP(1, 8))

    # ── SECTION 5: Business Impact ────────────────────────────────────────────
    story.append(section_header("Section 5: Business Impact Addressed", styles))
    story.append(SP(1, 6))
    story.append(bullet_item(
        "<b>Scalability:</b> The conflict detection algorithm is O(n) in the number of events and "
        "operates across any number of uploaded courses with zero additional API calls.", styles))
    story.append(bullet_item(
        "<b>Institutional reporting:</b> The /api/stats endpoint exposes quantitative extraction "
        "metrics (precision, recall, date coverage) suitable for institutional dashboards.", styles))
    story.append(bullet_item(
        "<b>Interoperability:</b> ICS export is compatible with Google Calendar, Apple Calendar, "
        "and Outlook - no vendor lock-in.", styles))

    story.append(SP(1, 10))

    # ── FOOTER LINE ───────────────────────────────────────────────────────────
    story.append(HRFlowable(width="100%", thickness=0.75, color=MGRAY))
    story.append(SP(1, 3))
    story.append(Paragraph(
        "SyllabAI  |  Team 11  |  CECS 458  |  California State University, Long Beach  |  April 2026",
        ParagraphStyle("footer", fontName="Helvetica", fontSize=7,
                       textColor=MGRAY, alignment=TA_CENTER)
    ))

    return story


def main():
    doc = SimpleDocTemplate(
        OUTPUT,
        pagesize=letter,
        leftMargin=0.85 * inch,
        rightMargin=0.85 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
    )
    styles = build_styles()
    story = build_doc(styles)
    doc.build(story)
    print(f"Generated: {OUTPUT}")


if __name__ == "__main__":
    main()
