"""
Cross-course conflict detection for SyllabAI.

This is pure deterministic Python — no LLM involved.
The LLM extracts events; this module aggregates them across syllabi
and identifies high-density deadline weeks.

Conflict criteria (conservative thresholds):
  - CRITICAL: 3+ high-weight events in one week, OR 6+ total events
  - WARNING:  2+ high-weight events in one week, OR 4+ total events

Addresses Phase 2 feedback: "clearer business scaling logic" —
conflict detection is O(n) and works across any number of courses.
"""

from datetime import datetime, timedelta
from collections import defaultdict
from typing import List, Dict, Any


CRITICAL_HIGH_WEIGHT = 3
CRITICAL_TOTAL       = 6
WARNING_HIGH_WEIGHT  = 2
WARNING_TOTAL        = 4


def detect_conflicts(events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Group events by ISO week and flag weeks that exceed conflict thresholds.

    Returns list of conflict dicts sorted by week start date,
    each containing the week dates, severity, and list of events.
    """
    # Group events by (ISO year, ISO week number)
    week_events: dict = defaultdict(list)

    for event in events:
        date_str = event.get("date")
        if not date_str:
            continue
        try:
            dt = datetime.strptime(date_str, "%Y-%m-%d")
            iso = dt.isocalendar()
            week_key = (iso[0], iso[1])          # (year, week)
            week_events[week_key].append(event)
        except ValueError:
            continue

    conflicts = []
    for (year, week), week_evts in sorted(week_events.items()):
        high_weight = [e for e in week_evts if e.get("weight") == "high"]

        is_critical = len(high_weight) >= CRITICAL_HIGH_WEIGHT or len(week_evts) >= CRITICAL_TOTAL
        is_warning  = len(high_weight) >= WARNING_HIGH_WEIGHT  or len(week_evts) >= WARNING_TOTAL

        if not (is_critical or is_warning):
            continue

        monday = datetime.fromisocalendar(year, week, 1)
        sunday = monday + timedelta(days=6)

        conflicts.append({
            "week_start":        monday.strftime("%Y-%m-%d"),
            "week_end":          sunday.strftime("%Y-%m-%d"),
            "week_label":        monday.strftime("Week of %b %-d"),
            "total_events":      len(week_evts),
            "high_weight_count": len(high_weight),
            "severity":          "critical" if is_critical else "warning",
            "events": [
                {
                    "name":   e["name"],
                    "course": e.get("course", ""),
                    "type":   e["type"],
                    "weight": e["weight"],
                    "date":   e["date"],
                }
                for e in sorted(week_evts, key=lambda x: x.get("date", ""))
            ],
        })

    return conflicts
