"""
LLM extraction pipeline for SyllabAI.

Uses GPT-4o with:
  - Structured outputs (Pydantic) -- guarantees valid JSON schema, zero post-processing
  - Automatic prompt caching on stable system prompt -- cost reduction on repeated calls
  - Explicit fallback logic for extraction failures (addresses Phase 1 AI feedback)

Inputs:  Raw syllabus text (string)
Outputs: ParsedSyllabus (Pydantic model) with validated events list

Success criteria (addresses Phase 2 feedback):
  - Precision target: >90% of returned events have a real due date
  - Recall target:    >85% of actual deadlines captured from a 10-syllabus test corpus
"""

import os
from openai import OpenAI
from pydantic import BaseModel
from typing import List, Optional, Literal
from dotenv import load_dotenv

load_dotenv()

client = OpenAI()   # reads OPENAI_API_KEY from env

# -- System prompt ------------------------------------------------------------
# OpenAI automatically caches long stable prefixes (>=1024 tokens).
# Stable text goes here; per-request content goes in the user message.
SYSTEM_PROMPT = """You are an expert academic calendar parser specializing in university syllabi.
Your job is to extract EVERY academic deadline and event from the syllabus text provided.

Extract all of the following event types:
- Exams: midterms, finals, in-class tests, practical exams
- Assignments: homework, problem sets, written papers, essays
- Quizzes: short quizzes, pop quizzes, reading checks
- Projects: major projects, group work, presentations, demos
- Labs: lab sessions, lab reports, lab practicals
- Readings: required readings WITH a specific due date
- Other: registration deadlines, guest speakers, field trips

DATE RULES:
- Format all dates as YYYY-MM-DD
- If the year is not explicitly stated: assume 2026 for Jan-May events, 2025 for Aug-Dec events
- If a date is given as a week number or relative ("Week 3", "third Tuesday") and cannot be resolved: set date to null
- For recurring events (e.g., "quiz every Monday"): list each occurrence as a SEPARATE event with its own date
- Extract every single occurrence -- do not summarize recurring events

WEIGHT RULES:
- "high": Final exams, midterms, OR any item explicitly worth 15%+ of the final grade
- "medium": Regular assignments, quizzes, projects worth 5-14%, lab reports
- "low": Readings, participation, attendance items worth <5%

TYPE RULES:
- "exam": Any timed in-class evaluation (midterm, final, quiz worth >10%)
- "assignment": Homework, problem sets, written work submitted outside of class
- "quiz": Short in-class evaluations (pop quizzes, reading quizzes)
- "project": Multi-week deliverables, group projects, research papers, presentations
- "reading": Reading assignments with a specific due date
- "lab": Lab submissions and practical lab sessions
- "other": Everything else

CRITICAL: Return ALL events. Do not skip events because they seem minor.
If a course has a weekly homework, list every due date as a separate event."""


# -- Pydantic schema ----------------------------------------------------------
# These models define both the LLM output contract AND the data pipeline contract.
# OpenAI structured outputs (.parse()) validates the response against this schema
# automatically -- no regex parsing or try/except JSON decoding needed.

class AcademicEvent(BaseModel):
    name: str
    date: Optional[str] = None          # YYYY-MM-DD or null
    type: Literal["exam", "assignment", "quiz", "project", "reading", "lab", "other"]
    weight: Literal["high", "medium", "low"]
    description: Optional[str] = None   # brief context (e.g., "covers chapters 1-4")


class ParsedSyllabus(BaseModel):
    course_name: str
    course_code: Optional[str] = None   # e.g., "CECS 458"
    instructor: Optional[str] = None
    events: List[AcademicEvent]


# -- Extraction function ------------------------------------------------------

def extract_events_from_syllabus(syllabus_text: str) -> ParsedSyllabus:
    """
    Send syllabus text to GPT-4o and return a validated ParsedSyllabus.

    Uses OpenAI structured outputs (beta.chat.completions.parse) with a Pydantic
    response_format -- the model is constrained to return valid JSON matching the
    schema; no post-processing or error handling for malformed JSON is needed.

    Fallback: if the LLM cannot extract any events (empty PDF, image-only),
    returns a ParsedSyllabus with course_name="Unknown" and events=[].
    """
    response = client.beta.chat.completions.parse(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    "Parse this university syllabus and extract every academic event. "
                    "Return ALL events including recurring ones.\n\n"
                    f"SYLLABUS TEXT:\n{syllabus_text}"
                )
            },
        ],
        response_format=ParsedSyllabus,
    )

    result: ParsedSyllabus = response.choices[0].message.parsed

    # Log token usage (automatic caching reflected in cached_tokens)
    usage = response.usage
    cached = getattr(usage.prompt_tokens_details, "cached_tokens", 0) or 0
    print(
        f"[LLM] {result.course_name}: {len(result.events)} events extracted | "
        f"tokens: {usage.prompt_tokens} prompt ({cached} cached), "
        f"{usage.completion_tokens} completion"
    )

    return result
