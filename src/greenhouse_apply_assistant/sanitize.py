"""Outbound text rules for LLM payloads (D-044, D-050, D-054, D-065).

Resume sanitizer (rules in docs/runbooks/answer-bank.md section 2): drop lines with an
email, phone number or URL/handle site; keep street and suite lines (D-050). Also refuses
any payload that contains an SSN-like or card-like number (AGENTS.md PII rule).
"""

import re
from pathlib import Path
from typing import Tuple

_DROP = (
    re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+"),
    re.compile(r"(\+\d{1,3}[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}"),
    re.compile(r"https?://|www\.|\b[\w-]+\.(com|io|dev|net|org|ai)\b"),
)
# Never sent: SSN-shaped and card-shaped numbers (checked on whole payloads).
_FORBIDDEN = (
    re.compile(r"\b\d{3}-\d{2}-\d{4}\b"),
    re.compile(r"\b(?:\d[ -]?){13,19}\b"),
)


def sanitize_resume(text: str) -> Tuple[str, int, int]:
    """(kept text, kept line count, dropped line count)."""
    kept, dropped = [], 0
    for line in text.splitlines(keepends=True):
        if any(pattern.search(line) for pattern in _DROP):
            dropped += 1
        else:
            kept.append(line)
    return "".join(kept), len(kept), dropped


def load_resume(path: Path) -> str:
    """Sanitized resume text for an LLM payload. Raises if the file is missing."""
    if not path.is_file():
        raise ValueError(f"resume source not found: {path}")
    text, kept, dropped = sanitize_resume(path.read_text(encoding="utf-8"))
    print(f"resume: sanitized kept {kept} dropped {dropped}")
    return text


def check_outbound(text: str) -> None:
    """Raise if a payload carries an SSN-like or card-like number. Never echoes the match."""
    for pattern in _FORBIDDEN:
        if pattern.search(text):
            raise ValueError("payload refused: contains an SSN- or card-like number")
