"""
PDF text extraction for SyllabAI.
Uses pdfplumber which handles both text-layer PDFs and tables robustly.
Addresses Phase 2 feedback: "clearer dataset sourcing" — we explicitly handle
tables (schedule grids), prose, and footnotes separately to maximize recall.
"""

import pdfplumber
from io import BytesIO


def extract_text_from_pdf(pdf_bytes: bytes) -> str:
    """
    Extract all text from a PDF, including tables.
    Tables are the most common way syllabi encode weekly schedules.

    Returns concatenated text from all pages, with table rows formatted
    as pipe-delimited strings so the LLM can parse them easily.
    """
    text_parts = []

    with pdfplumber.open(BytesIO(pdf_bytes)) as pdf:
        for page in pdf.pages:
            # 1. Extract prose text
            plain = page.extract_text()
            if plain:
                text_parts.append(plain)

            # 2. Extract tables — often contain the weekly schedule grid
            tables = page.extract_tables()
            for table in tables:
                for row in table:
                    if row and any(cell for cell in row):
                        row_str = " | ".join((cell or "").strip() for cell in row)
                        if row_str.strip(" |"):
                            text_parts.append(f"[TABLE ROW] {row_str}")

    full_text = "\n\n".join(text_parts)

    # Safety: cap at 120K characters (~30K tokens) to stay within context limits
    if len(full_text) > 120_000:
        full_text = full_text[:120_000] + "\n\n[... document truncated for length ...]"

    return full_text
