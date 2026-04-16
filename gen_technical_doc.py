"""
Generate Phase3_Technical_Documentation.pdf using ReportLab.
Target: 3-4 pages, professional technical documentation style.
"""

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, KeepTogether, PageBreak
)

OUTPUT = "/Users/arminrad/Desktop/College/458/FinalProject/Phase3_Technical_Documentation.pdf"

# ── Brand palette ──────────────────────────────────────────────────────────────
NAVY    = colors.HexColor("#1A2B4A")
TEAL    = colors.HexColor("#00838F")
LTGRAY  = colors.HexColor("#F5F6F8")
MGRAY   = colors.HexColor("#D0D3D8")
DGRAY   = colors.HexColor("#4A4F5A")
CODE_BG = colors.HexColor("#F0F2F5")
WHITE   = colors.white

PAGE_W = letter[0] - 1.7 * inch   # usable width


def build_styles():
    styles = {}

    styles["h_bar_title"] = ParagraphStyle(
        "h_bar_title",
        fontName="Helvetica-Bold",
        fontSize=18,
        textColor=WHITE,
        leading=24,
    )
    styles["h_bar_sub"] = ParagraphStyle(
        "h_bar_sub",
        fontName="Helvetica",
        fontSize=10,
        textColor=colors.HexColor("#CADDE8"),
        leading=15,
    )
    styles["h_bar_meta"] = ParagraphStyle(
        "h_bar_meta",
        fontName="Helvetica",
        fontSize=8,
        textColor=colors.HexColor("#CADDE8"),
        leading=12,
        alignment=1,
    )
    styles["h_bar_meta_bold"] = ParagraphStyle(
        "h_bar_meta_bold",
        fontName="Helvetica-Bold",
        fontSize=8.5,
        textColor=WHITE,
        leading=13,
        alignment=1,
    )
    styles["section_title"] = ParagraphStyle(
        "section_title",
        fontName="Helvetica-Bold",
        fontSize=10.5,
        textColor=WHITE,
        leading=14,
        leftIndent=4,
    )
    styles["subsection"] = ParagraphStyle(
        "subsection",
        fontName="Helvetica-Bold",
        fontSize=9,
        textColor=NAVY,
        leading=13,
        spaceBefore=6,
        spaceAfter=3,
        borderPad=2,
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
    styles["code"] = ParagraphStyle(
        "code",
        fontName="Courier",
        fontSize=7.5,
        textColor=colors.HexColor("#1A2B4A"),
        leading=11.5,
        leftIndent=8,
        rightIndent=8,
    )
    styles["label"] = ParagraphStyle(
        "label",
        fontName="Helvetica-Bold",
        fontSize=7.5,
        textColor=TEAL,
        leading=11,
    )
    styles["footer"] = ParagraphStyle(
        "footer",
        fontName="Helvetica",
        fontSize=7,
        textColor=MGRAY,
        alignment=TA_CENTER,
    )
    return styles


def section_header(title, styles):
    tbl = Table([[Paragraph(title, styles["section_title"])]], colWidths=[PAGE_W])
    tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), NAVY),
        ("TOPPADDING",    (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING",   (0, 0), (-1, -1), 10),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 10),
    ]))
    return tbl


def code_block(lines, styles):
    """Render a code block with gray background."""
    combined = "<br/>".join(
        line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        for line in lines
    )
    p = Paragraph(combined, styles["code"])
    tbl = Table([[p]], colWidths=[PAGE_W])
    tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), CODE_BG),
        ("TOPPADDING",    (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING",   (0, 0), (-1, -1), 10),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 10),
        ("BOX",           (0, 0), (-1, -1), 0.5, colors.HexColor("#C5CAD3")),
    ]))
    return tbl


def bullet_item(text, styles):
    return Paragraph(f"\u2022\u2002{text}", styles["bullet"])


def sp(h=6):
    return Spacer(1, h)


def build_doc(styles):
    story = []

    # ── HEADER ────────────────────────────────────────────────────────────────
    left_col = [
        Paragraph("SyllabAI", styles["h_bar_title"]),
        Paragraph("Phase 3: Technical Documentation", styles["h_bar_sub"]),
    ]
    right_col = [
        Paragraph("CECS 458  |  Team 11", styles["h_bar_meta_bold"]),
        Paragraph("Christopher Dominguez, Armine Rad, Arlena Ung", styles["h_bar_meta"]),
        Paragraph("April 2026", styles["h_bar_meta"]),
    ]
    hdr = Table([[left_col, right_col]], colWidths=[4.0 * inch, 2.5 * inch])
    hdr.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), NAVY),
        ("TOPPADDING",    (0, 0), (-1, -1), 14),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 14),
        ("LEFTPADDING",   (0, 0), (-1, -1), 14),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 14),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(hdr)
    story.append(sp(10))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 1: System Architecture
    # ═══════════════════════════════════════════════════════════════════════════
    story.append(section_header("1: System Architecture", styles))
    story.append(sp(6))

    # Architecture pipeline diagram (as a table)
    pipeline = [
        "User Browser",
        "Flask  (app.py)",
        "pdfplumber  (parser.py)",
        "OpenAI API  (llm_extractor.py)",
        "ParsedSyllabus  (Pydantic)",
        "conflict_detector.py",
        "Flask Session Store",
        "FullCalendar.js  (frontend)",
    ]
    arrow = colors.HexColor("#00838F")
    pipeline_cells = []
    for i, stage in enumerate(pipeline):
        is_last = i == len(pipeline) - 1
        cell_text = Paragraph(
            stage,
            ParagraphStyle("ps", fontName="Helvetica-Bold" if i in [0, 3, 7] else "Helvetica",
                           fontSize=7.5, textColor=NAVY if not is_last else TEAL,
                           alignment=TA_CENTER, leading=10)
        )
        pipeline_cells.append([cell_text])

    # Display as horizontal flow broken into 2 rows
    row1 = pipeline[:4]
    row2 = pipeline[4:]

    def flow_row(items):
        n = len(items)
        col_w = PAGE_W / n
        cells = []
        for item in items:
            p = Paragraph(item, ParagraphStyle(
                "fl", fontName="Helvetica", fontSize=7.5,
                textColor=NAVY, alignment=TA_CENTER, leading=10))
            cells.append(p)
        tbl = Table([cells], colWidths=[col_w] * n)
        tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), LTGRAY),
            ("BOX",           (0, 0), (-1, -1), 0.5, MGRAY),
            ("INNERGRID",     (0, 0), (-1, -1), 0.5, MGRAY),
            ("TOPPADDING",    (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING",   (0, 0), (-1, -1), 4),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 4),
            ("FONTNAME",      (0, 0), (-1, -1), "Helvetica"),
            ("FONTSIZE",      (0, 0), (-1, -1), 7.5),
            ("TEXTCOLOR",     (0, 0), (-1, -1), NAVY),
            ("ALIGN",         (0, 0), (-1, -1), "CENTER"),
        ]))
        return tbl

    story.append(flow_row(row1))
    story.append(Paragraph(
        "\u25bc  \u25bc  \u25bc  \u25bc",
        ParagraphStyle("arr", fontName="Helvetica", fontSize=9, textColor=TEAL,
                       alignment=TA_CENTER, leading=12)
    ))
    story.append(flow_row(row2))
    story.append(sp(8))

    # Tech Stack table
    story.append(Paragraph("Tech Stack", styles["subsection"]))
    ts_rows = [
        [Paragraph("Component", styles["label"]),
         Paragraph("Technology", styles["label"])],
        ["Backend",           "Python 3, Flask 3.0"],
        ["PDF Extraction",    "pdfplumber - text layers and embedded tables"],
        ["AI Model",          "gpt-4o via OpenAI Python SDK"],
        ["Structured Output", "Pydantic v2 with client.beta.chat.completions.parse()"],
        ["Frontend",          "FullCalendar v6 (CDN), vanilla JavaScript, CSS custom properties"],
        ["Export",            "iCalendar (.ics) generated server-side"],
    ]
    ts_tbl = Table(ts_rows, colWidths=[1.6 * inch, 5.0 * inch - 0.1 * inch])
    ts_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0), TEAL),
        ("TEXTCOLOR",     (0, 0), (-1, 0), WHITE),
        ("FONTNAME",      (0, 1), (-1, -1), "Helvetica"),
        ("FONTNAME",      (0, 1), (0, -1), "Helvetica-Bold"),
        ("TEXTCOLOR",     (0, 1), (0, -1), TEAL),
        ("TEXTCOLOR",     (1, 1), (1, -1), DGRAY),
        ("FONTSIZE",      (0, 0), (-1, -1), 8),
        ("TOPPADDING",    (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING",   (0, 0), (-1, -1), 7),
        ("BACKGROUND",    (0, 2), (-1, 2), LTGRAY),
        ("BACKGROUND",    (0, 4), (-1, 4), LTGRAY),
        ("BACKGROUND",    (0, 6), (-1, 6), LTGRAY),
        ("LINEBELOW",     (0, 0), (-1, -2), 0.25, MGRAY),
        ("VALIGN",        (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(ts_tbl)
    story.append(sp(10))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 2: File Structure
    # ═══════════════════════════════════════════════════════════════════════════
    story.append(section_header("2: File Structure", styles))
    story.append(sp(6))
    story.append(code_block([
        "FinalProject/",
        "├── app.py             : Flask app, 8 routes, ICS generator, session management",
        "├── parser.py          : PDF text + table extraction via pdfplumber",
        "├── llm_extractor.py   : OpenAI API call with structured output + automatic caching",
        "├── conflict_detector.py: Pure-Python ISO-week conflict detection",
        "├── requirements.txt    - openai, flask, pdfplumber, python-dotenv, pydantic",
        "├── templates/",
        "│   ├── index.html     : Drag-and-drop upload page",
        "│   └── calendar.html  : FullCalendar view with conflict sidebar",
        "└── static/",
        "    ├── style.css      : Full CSS with CSS custom properties",
        "    └── app.js         : Upload logic + FullCalendar init (XSS-safe DOM methods)",
    ], styles))
    story.append(sp(10))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 3: Key Code: Pydantic Output Schema
    # ═══════════════════════════════════════════════════════════════════════════
    story.append(section_header("3: Key Code: Pydantic Output Schema", styles))
    story.append(sp(6))
    story.append(Paragraph(
        "The LLM is constrained to return JSON matching this exact schema. "
        "No regex or manual parsing is required.",
        styles["body"]
    ))
    story.append(sp(4))
    story.append(code_block([
        "class AcademicEvent(BaseModel):",
        "    name: str",
        "    date: Optional[str] = None       # YYYY-MM-DD or null",
        '    type: Literal["exam", "assignment", "quiz", "project", "reading", "lab", "other"]',
        '    weight: Literal["high", "medium", "low"]',
        "    description: Optional[str] = None",
        "",
        "class ParsedSyllabus(BaseModel):",
        "    course_name: str",
        "    course_code: Optional[str] = None",
        "    instructor: Optional[str] = None",
        "    events: List[AcademicEvent]",
    ], styles))
    story.append(sp(10))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 4: Key Code: LLM Extraction Call
    # ═══════════════════════════════════════════════════════════════════════════
    story.append(section_header("4: Key Code: LLM Extraction Call", styles))
    story.append(sp(6))
    story.append(code_block([
        'response = client.beta.chat.completions.parse(',
        '    model="gpt-4o",',
        '    messages=[',
        '        {"role": "system", "content": SYSTEM_PROMPT},',
        '        {"role": "user", "content": f"Parse this syllabus:\\n\\n{syllabus_text}"}',
        '    ],',
        '    response_format=ParsedSyllabus,',
        ")",
        "result = response.choices[0].message.parsed  # Validated ParsedSyllabus instance",
    ], styles))
    story.append(sp(6))
    story.append(Paragraph(
        "<b>Prompt Caching:</b> OpenAI automatically caches stable prompt prefixes >= 1024 tokens. "
        "On repeated syllabus batches the system prompt is served from cache; hits are reported via "
        "response.usage.prompt_tokens_details.cached_tokens, reducing effective input token cost.",
        styles["body"]
    ))
    story.append(sp(10))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 5: Key Code: Conflict Detection
    # ═══════════════════════════════════════════════════════════════════════════
    story.append(section_header("5: Key Code: Conflict Detection", styles))
    story.append(sp(6))
    story.append(code_block([
        "def detect_conflicts(events):",
        "    week_events = defaultdict(list)",
        "    for event in events:",
        '        if event.get("date"):',
        '            dt = datetime.strptime(event["date"], "%Y-%m-%d")',
        "            week_key = dt.isocalendar()[:2]   # (year, week_number)",
        "            week_events[week_key].append(event)",
        "",
        "    conflicts = []",
        "    for (year, week), evts in sorted(week_events.items()):",
        '        high = [e for e in evts if e["weight"] == "high"]',
        "        if len(high) >= 2 or len(evts) >= 4:",
        "            monday = datetime.fromisocalendar(year, week, 1)",
        "            conflicts.append({...})",
        "    return conflicts",
    ], styles))
    story.append(sp(6))
    story.append(Paragraph(
        "This is deterministic Python logic - no LLM is involved. "
        "Complexity is O(n) in the number of events, with no additional API calls regardless of "
        "how many courses are uploaded.",
        styles["body"]
    ))
    story.append(sp(10))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 6: API Routes
    # ═══════════════════════════════════════════════════════════════════════════
    story.append(section_header("6: API Routes", styles))
    story.append(sp(6))
    route_rows = [
        [Paragraph("Route", styles["label"]),
         Paragraph("Method", styles["label"]),
         Paragraph("Description", styles["label"])],
        ["/",              "GET",  "Upload page (index.html)"],
        ["/upload",        "POST", "Accept PDFs \u2192 extract text \u2192 call OpenAI \u2192 detect conflicts \u2192 store in session"],
        ["/calendar",      "GET",  "Render calendar view with conflict sidebar"],
        ["/api/events",    "GET",  "Return FullCalendar-formatted JSON (color-coded by event type)"],
        ["/api/conflicts", "GET",  "Return conflict week data for sidebar"],
        ["/api/stats",     "GET",  "Return accuracy metrics: date_coverage, by_type, high_weight count"],
        ["/export.ics",    "GET",  "Generate and download iCalendar file"],
    ]
    rt = Table(route_rows, colWidths=[1.45 * inch, 0.65 * inch, 4.5 * inch - 0.1 * inch])
    rt.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0), TEAL),
        ("TEXTCOLOR",     (0, 0), (-1, 0), WHITE),
        ("FONTNAME",      (0, 1), (-1, -1), "Helvetica"),
        ("FONTNAME",      (0, 1), (0, -1), "Courier"),
        ("TEXTCOLOR",     (0, 1), (0, -1), NAVY),
        ("TEXTCOLOR",     (1, 1), (1, -1), colors.HexColor("#00838F")),
        ("FONTNAME",      (1, 1), (1, -1), "Helvetica-Bold"),
        ("TEXTCOLOR",     (2, 1), (2, -1), DGRAY),
        ("FONTSIZE",      (0, 0), (-1, -1), 7.8),
        ("TOPPADDING",    (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING",   (0, 0), (-1, -1), 7),
        ("BACKGROUND",    (0, 2), (-1, 2), LTGRAY),
        ("BACKGROUND",    (0, 4), (-1, 4), LTGRAY),
        ("BACKGROUND",    (0, 6), (-1, 6), LTGRAY),
        ("LINEBELOW",     (0, 0), (-1, -2), 0.25, MGRAY),
        ("VALIGN",        (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(rt)
    story.append(sp(10))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 7: Event Color Coding
    # ═══════════════════════════════════════════════════════════════════════════
    story.append(section_header("7: Event Color Coding", styles))
    story.append(sp(6))
    color_rows = [
        [Paragraph("Event Type", styles["label"]),
         Paragraph("Hex Color", styles["label"]),
         Paragraph("Rationale", styles["label"])],
        ["exam",       "#E53935", "Red - highest visual priority"],
        ["project",    "#F4511E", "Deep orange - near-exam urgency"],
        ["assignment", "#1E88E5", "Blue - frequent, moderate visibility"],
        ["quiz",       "#8E24AA", "Purple - distinct from assignment"],
        ["reading",    "#43A047", "Green - lower urgency"],
        ["lab",        "#00ACC1", "Cyan - practical session indicator"],
        ["other",      "#757575", "Gray - neutral, low prominence"],
    ]
    col_widths = [1.2 * inch, 1.1 * inch, 4.3 * inch - 0.1 * inch]
    ct = Table(color_rows, colWidths=col_widths)
    ct.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0), TEAL),
        ("TEXTCOLOR",     (0, 0), (-1, 0), WHITE),
        ("FONTNAME",      (0, 1), (-1, -1), "Helvetica"),
        ("FONTNAME",      (0, 1), (0, -1), "Helvetica-Bold"),
        ("TEXTCOLOR",     (0, 1), (0, -1), NAVY),
        ("FONTNAME",      (1, 1), (1, -1), "Courier"),
        ("TEXTCOLOR",     (2, 1), (2, -1), DGRAY),
        ("FONTSIZE",      (0, 0), (-1, -1), 8),
        ("TOPPADDING",    (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING",   (0, 0), (-1, -1), 7),
        ("BACKGROUND",    (0, 2), (-1, 2), LTGRAY),
        ("BACKGROUND",    (0, 4), (-1, 4), LTGRAY),
        ("BACKGROUND",    (0, 6), (-1, 6), LTGRAY),
        ("LINEBELOW",     (0, 0), (-1, -2), 0.25, MGRAY),
    ]))
    story.append(ct)
    story.append(sp(4))
    story.append(Paragraph(
        "High-weight events additionally receive a darker right-border visual indicator "
        "in the calendar grid to draw further attention.",
        styles["body"]
    ))
    story.append(sp(10))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 8: Security Notes
    # ═══════════════════════════════════════════════════════════════════════════
    story.append(section_header("8: Security Notes", styles))
    story.append(sp(6))
    story.append(bullet_item(
        "<b>XSS prevention:</b> All dynamic text in the JavaScript modal uses "
        "<font name='Courier'>textContent</font> (never <font name='Courier'>innerHTML</font>). "
        "LLM-extracted event names are treated as untrusted input.", styles))
    story.append(bullet_item(
        "<b>No data persistence:</b> Syllabus PDFs are read into memory "
        "(<font name='Courier'>BytesIO</font>) and never written to disk.", styles))
    story.append(bullet_item(
        "<b>Session isolation:</b> Each upload generates a UUID session key stored in a signed "
        "Flask cookie. Session data is server-side only - no cross-user leakage.", styles))
    story.append(sp(10))

    # ═══════════════════════════════════════════════════════════════════════════
    # SECTION 9: Creativity: Academic Weight Prioritization
    # ═══════════════════════════════════════════════════════════════════════════
    story.append(section_header("9: Creativity: Academic Weight Prioritization", styles))
    story.append(sp(6))
    story.append(Paragraph(
        "Beyond simple date extraction, SyllabAI classifies every event by academic weight "
        "(high / medium / low) using explicit rules in the system prompt - for example, "
        "\"high = worth \u226515% of grade OR a final/midterm exam.\" This weight data drives "
        "four distinct downstream features:",
        styles["body"]
    ))
    story.append(sp(4))

    weight_rows = [
        [Paragraph("#", styles["label"]),
         Paragraph("Feature", styles["label"]),
         Paragraph("How Weight Is Used", styles["label"])],
        ["1", "Calendar Visual Priority",
         "High-weight events display a darker border indicator in the FullCalendar grid"],
        ["2", "Conflict Detection Thresholds",
         "2+ high-weight events in one ISO week triggers a conflict flag"],
        ["3", "Sidebar Conflict Summaries",
         "High-weight count shown separately from total event count per conflict week"],
        ["4", "ICS Export Categories",
         "EXAM,HIGH embedded in the CATEGORIES field of each .ics VEVENT"],
    ]
    wt = Table(weight_rows, colWidths=[0.3 * inch, 1.9 * inch, 4.4 * inch - 0.1 * inch])
    wt.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0), TEAL),
        ("TEXTCOLOR",     (0, 0), (-1, 0), WHITE),
        ("FONTNAME",      (0, 1), (-1, -1), "Helvetica"),
        ("FONTNAME",      (1, 1), (1, -1), "Helvetica-Bold"),
        ("TEXTCOLOR",     (1, 1), (1, -1), NAVY),
        ("TEXTCOLOR",     (2, 1), (2, -1), DGRAY),
        ("FONTSIZE",      (0, 0), (-1, -1), 8),
        ("TOPPADDING",    (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING",   (0, 0), (-1, -1), 7),
        ("BACKGROUND",    (0, 2), (-1, 2), LTGRAY),
        ("BACKGROUND",    (0, 4), (-1, 4), LTGRAY),
        ("LINEBELOW",     (0, 0), (-1, -2), 0.25, MGRAY),
        ("VALIGN",        (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(wt)
    story.append(sp(14))

    # ── FOOTER ────────────────────────────────────────────────────────────────
    story.append(HRFlowable(width="100%", thickness=0.75, color=MGRAY))
    story.append(sp(3))
    story.append(Paragraph(
        "SyllabAI  |  Team 11  |  CECS 458  |  California State University, Long Beach  |  April 2026",
        styles["footer"]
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
