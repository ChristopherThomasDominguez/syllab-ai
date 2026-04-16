"""
SyllabAI — Flask web application
AI-powered syllabus parsing and unified academic calendar generation.

Routes:
  GET  /              Upload page
  POST /upload        Process PDF syllabi, return JSON
  GET  /calendar      Calendar view (requires active session)
  GET  /api/events    FullCalendar-compatible event JSON
  GET  /api/conflicts Conflict week data
  GET  /export.ics    Download iCalendar file for Google Calendar import
"""

import os
import uuid
from io import BytesIO
from flask import (
    Flask, render_template, request, jsonify,
    session, make_response
)
from dotenv import load_dotenv

from parser import extract_text_from_pdf
from llm_extractor import extract_events_from_syllabus
from conflict_detector import detect_conflicts

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", os.urandom(24))

# ── In-memory session store ───────────────────────────────────────────────────
# Keyed by UUID stored in Flask's signed cookie session.
# For production: replace with Redis or a DB.
user_sessions: dict = {}

# ── Event type color mapping ─────────────────────────────────────────────────
EVENT_COLORS = {
    "exam":       "#E53935",   # red
    "project":    "#F4511E",   # deep orange
    "assignment": "#1E88E5",   # blue
    "quiz":       "#8E24AA",   # purple
    "reading":    "#43A047",   # green
    "lab":        "#00ACC1",   # cyan
    "other":      "#757575",   # gray
}


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():
    if "files" not in request.files:
        return jsonify({"error": "No files provided"}), 400

    files = request.files.getlist("files")
    valid_files = [f for f in files if f.filename and f.filename.endswith(".pdf")]

    if not valid_files:
        return jsonify({"error": "Please upload at least one PDF file"}), 400

    sid = str(uuid.uuid4())
    session["sid"] = sid

    all_events = []
    syllabi_parsed = []
    errors = []

    for f in valid_files:
        try:
            pdf_bytes = f.read()
            text = extract_text_from_pdf(pdf_bytes)

            if not text.strip():
                errors.append(f"{f.filename}: Could not extract text — may be a scanned/image PDF")
                continue

            parsed = extract_events_from_syllabus(text)

            for event in parsed.events:
                event_dict = event.model_dump()
                event_dict["id"]          = str(uuid.uuid4())
                event_dict["course"]      = parsed.course_name
                event_dict["course_code"] = parsed.course_code or ""
                event_dict["color"]       = EVENT_COLORS.get(event_dict["type"], "#757575")
                all_events.append(event_dict)

            syllabi_parsed.append({
                "filename":    f.filename,
                "course_name": parsed.course_name,
                "course_code": parsed.course_code or "",
                "instructor":  parsed.instructor or "Not specified",
                "event_count": len(parsed.events),
            })

        except Exception as exc:
            errors.append(f"{f.filename}: {str(exc)}")

    if not all_events and errors:
        return jsonify({"error": "Failed to parse any syllabi", "details": errors}), 500

    conflicts = detect_conflicts(all_events)

    user_sessions[sid] = {
        "syllabi":   syllabi_parsed,
        "events":    all_events,
        "conflicts": conflicts,
    }

    return jsonify({
        "success":        True,
        "syllabi_count":  len(syllabi_parsed),
        "event_count":    len(all_events),
        "conflict_count": len(conflicts),
        "errors":         errors,
        "redirect":       "/calendar",
    })


@app.route("/calendar")
def calendar():
    sid = session.get("sid")
    if not sid or sid not in user_sessions:
        return render_template("index.html", error="Session expired — please upload your syllabi again.")

    data = user_sessions[sid]
    events = data["events"]
    high_weight = [e for e in events if e["weight"] == "high"]

    stats = {
        "total_events":   len(events),
        "high_weight":    len(high_weight),
        "conflict_weeks": len(data["conflicts"]),
        "courses":        len(data["syllabi"]),
        "with_dates":     sum(1 for e in events if e.get("date")),
    }

    return render_template(
        "calendar.html",
        syllabi=data["syllabi"],
        stats=stats,
        conflicts=data["conflicts"],
    )


@app.route("/api/events")
def api_events():
    sid = session.get("sid")
    if not sid or sid not in user_sessions:
        return jsonify([])

    events = user_sessions[sid]["events"]
    fc_events = []

    for e in events:
        if not e.get("date"):
            continue

        label = e["course_code"] if e["course_code"] else e["course"][:10]
        fc_events.append({
            "id":    e["id"],
            "title": f"{e['name']} [{label}]",
            "start": e["date"],
            "color": e["color"],
            "extendedProps": {
                "type":        e["type"],
                "weight":      e["weight"],
                "course":      e["course"],
                "course_code": e["course_code"],
                "description": e.get("description") or "",
            },
        })

    return jsonify(fc_events)


@app.route("/api/conflicts")
def api_conflicts():
    sid = session.get("sid")
    if not sid or sid not in user_sessions:
        return jsonify([])
    return jsonify(user_sessions[sid]["conflicts"])


@app.route("/api/stats")
def api_stats():
    """
    Accuracy stats endpoint — used for the Phase 3 evaluation report.
    Shows extraction coverage: how many events have dates vs. total extracted.
    """
    sid = session.get("sid")
    if not sid or sid not in user_sessions:
        return jsonify({})

    events = user_sessions[sid]["events"]
    with_date = [e for e in events if e.get("date")]
    by_type = {}
    for e in events:
        t = e["type"]
        by_type[t] = by_type.get(t, 0) + 1

    return jsonify({
        "total":          len(events),
        "with_date":      len(with_date),
        "date_coverage":  round(len(with_date) / len(events) * 100, 1) if events else 0,
        "by_type":        by_type,
        "high_weight":    sum(1 for e in events if e["weight"] == "high"),
        "conflict_weeks": len(user_sessions[sid]["conflicts"]),
    })


@app.route("/export.ics")
def export_ics():
    sid = session.get("sid")
    if not sid or sid not in user_sessions:
        return "No session found", 404

    events = user_sessions[sid]["events"]
    ics = _build_ics(events)

    resp = make_response(ics)
    resp.headers["Content-Type"] = "text/calendar; charset=utf-8"
    resp.headers["Content-Disposition"] = 'attachment; filename="syllabai-calendar.ics"'
    return resp


# ── ICS generation ────────────────────────────────────────────────────────────

def _build_ics(events: list) -> str:
    """Build a valid iCalendar string from extracted events."""
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//SyllabAI//Academic Calendar//EN",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "X-WR-CALNAME:SyllabAI Academic Calendar",
        "X-WR-TIMEZONE:America/Los_Angeles",
    ]

    for e in events:
        if not e.get("date"):
            continue

        date_compact = e["date"].replace("-", "")
        name    = _ical_escape(e["name"])
        course  = _ical_escape(e.get("course", ""))
        desc    = _ical_escape(e.get("description") or f"{e['type']} — {e['weight']} weight")
        uid     = e.get("id", str(uuid.uuid4()))

        lines += [
            "BEGIN:VEVENT",
            f"UID:{uid}@syllabai.app",
            f"DTSTART;VALUE=DATE:{date_compact}",
            f"SUMMARY:{name} [{course}]",
            f"DESCRIPTION:{desc}",
            f"CATEGORIES:{e['type'].upper()},{e['weight'].upper()}",
            "END:VEVENT",
        ]

    lines.append("END:VCALENDAR")
    return "\r\n".join(lines)


def _ical_escape(text: str) -> str:
    return text.replace("\\", "\\\\").replace(",", "\\,").replace("\n", "\\n")


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    if not os.environ.get("ANTHROPIC_API_KEY"):
        print("WARNING: ANTHROPIC_API_KEY is not set. Copy .env.example to .env and add your key.")
    app.run(debug=True, port=5000)
