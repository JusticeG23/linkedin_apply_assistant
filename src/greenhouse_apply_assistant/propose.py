"""`propose`: code-invoked LLM proposals for open queue rows with no answer (D-027, D-028, D-065, D-071).

Rules (docs/runbooks/answer-bank.md section 2): D-049 employment-history rule and bank
hits are applied first (no LLM); PII is left blank for the Decision Owner; EEO self-ID
questions get no LLM proposal (D-072: required ones are decided by bank decline or owner). Free response matched to a
``### Q:`` header is tailored (matched answer only sent, company and title swapped); otherwise a fresh answer from the sanitized
resume, confidence ``low`` when no header matched. Output rows stay ``open`` with the
model's confidence (``high|med|low``) first in ``note``; ``source=agent``; never bank.
Only ``high`` answers are used by the form fill (D-071). Calls are capped per run
(``max_llm_calls``).
"""

import re
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from . import llm
from .answers import (
    Question, bank_key, closest_option, employment_history_option, is_identity, load_bank, load_short_form,
)
from .sanitize import check_outbound
from .store import (
    OPEN, U_ANSWER, U_ID, U_JOB, U_KEY, U_LABEL, U_NOTE, U_OPTIONS, U_REQUIRED, U_SOURCE,
    U_STATUS, U_TYPE, Files, applications_lookup, cell, read_rows, unescape, write_rows,
)

# Keys/labels whose answers are never proposed (AGENTS.md PII; D-050(d) list). Left blank.
PII_LABEL = re.compile(
    r"\bssn\b|social security|passport|government|national id|\btax id\b|\bitin\b|"
    r"driver'?s licen|routing|\bbank\b|account number|\biban\b|credit card|debit card|"
    r"card number|payment|password|latitude|longitude|\bgps\b",
    re.I,
)
FREE_TYPES = ("text", "textarea")
SYSTEM_FRESH = (
    "You fill one job application question for the applicant. Answer only from the resume "
    "and the question. Never invent employers, dates, titles, credentials or numbers. If the "
    "resume does not support an answer, give your best short answer with CONFIDENCE: low. "
    "Plain text, no markdown."
)
SYSTEM_TAILOR = (
    "You adapt a prior answer for a new job application. Keep every fact and claim of the "
    "prior answer; change only the company and job title to the ones given. Do not add or "
    "remove claims. Plain text, no markdown."
)


@dataclass
class Counts:
    proposed: int = 0
    rule: int = 0
    tailored: int = 0
    fresh: int = 0
    bank: int = 0
    pii: int = 0
    not_in_options: int = 0
    no_answer: int = 0
    refused: int = 0
    calls: int = 0
    budget_left: int = 0
    error: str = ""
    notes: List[str] = field(default_factory=list)
    confidence: Dict[str, int] = field(default_factory=lambda: {"high": 0, "med": 0, "low": 0})
    handled: List[str] = field(default_factory=list)  # one display line per question handled


def row_question(cells: Sequence[str]) -> Question:
    options = tuple(o.strip() for o in unescape(cells[U_OPTIONS]).split(" ; ") if o.strip())
    return Question(
        control=cells[U_ID], key=cells[U_KEY], label=unescape(cells[U_LABEL]),
        kind=cells[U_TYPE], api_type=cells[U_TYPE], required=cells[U_REQUIRED] == "yes",
        options=options, source="api",
    )


def clean(text: str, limit: int = 300) -> str:
    """One table-safe line: no pipes, no semicolons (note field separator)."""
    return " ".join(text.replace("|", "/").replace(";", ",").split())[:limit]


def set_proposal(cells: List[str], answer: str, note: str) -> None:
    cells[U_STATUS] = OPEN
    cells[U_ANSWER] = cell(answer)
    cells[U_SOURCE] = "agent"
    cells[U_NOTE] = cell(clean(note))


def _cut(text: str, limit: int) -> str:
    flat = " ".join(text.split())
    return flat if len(flat) <= limit else flat[: limit - 3] + "..."


def _log(counts: Counts, cells: Sequence[str], question: Question, answer: str, level: str, source: str) -> None:
    """Display line for one handled question: job id, label, answer, confidence, source."""
    job = cells[U_JOB].rstrip("/")
    job_id = job.rsplit("/", 1)[-1]
    counts.handled.append(
        f"propose: job {job_id} | {_cut(question.label, 60)} | {_cut(answer, 80)} | {level} | {source}"
    )


def parse_reply(text: str) -> Tuple[str, str]:
    """(confidence high|med|low, answer). Missing confidence means low."""
    match = re.search(r"^\s*CONFIDENCE\s*:\s*(high|med|medium|low)\b", text, re.I | re.M)
    level = match.group(1).lower() if match else "low"
    level = {"medium": "med"}.get(level, level)
    found = re.search(r"^\s*ANSWER\s*:[ \t]*", text, re.I | re.M)
    answer = text[found.end():].strip() if found else ""
    return level, answer


def _values(question: Question, answer: str) -> Optional[str]:
    """Option-checked answer for select/multi/checkbox; the text itself for free fields."""
    if not question.options or question.kind not in ("select", "multi", "checkbox"):
        return answer
    parts = [p.strip() for p in answer.split(";")] if question.kind == "multi" else [answer]
    chosen = [closest_option(part, question.options) for part in parts if part]
    if not chosen or any(option is None for option in chosen):
        return None
    return " ; ".join(chosen)


def _fresh_prompt(question: Question, company: str, title: str, resume: str) -> str:
    options = f"Options (copy one option text exactly): {' ; '.join(question.options)}\n" if question.options else ""
    return (
        f"Job: {title} at {company}\n"
        f"Question: {question.label}\n"
        f"Field type: {question.kind}; required: {'yes' if question.required else 'no'}\n"
        f"{options}"
        f"Resume:\n<<<\n{resume}\n>>>\n"
        "Reply in exactly this format and nothing else:\n"
        "CONFIDENCE: high|med|low\nANSWER:\n<answer text>"
    )


def _tailor_prompt(question: Question, company: str, title: str, header: str, matched: str) -> str:
    return (
        f"Job: {title} at {company}\n"
        f"Question: {question.label}\n"
        f'Prior answer (matched header "{header}"):\n<<<\n{matched}\n>>>\n'
        "Reply in exactly this format and nothing else:\n"
        "CONFIDENCE: high|med|low (high only if the only change is company and title)\n"
        "ANSWER:\n<answer text>"
    )


def propose(
    files: Files,
    resume: str,
    *,
    model: str,
    max_calls: int,
    job: Optional[str] = None,
    complete: Callable[..., str] = llm.complete,
) -> Counts:
    """Fill proposals into data/unknowns.md. Writes once at the end; stops on LLM error."""
    counts = Counts()
    bank = load_bank(files.answers)
    short = load_short_form(files.short_form)
    numbered = read_rows(files.unknowns)
    cells_list = [cells for _, cells in numbered]
    for cells in cells_list:
        if cells[U_STATUS] != OPEN or unescape(cells[U_ANSWER]):
            continue
        if job and cells[U_JOB] != job:
            continue
        question = row_question(cells)
        label_text = f"{cells[U_KEY]} {question.label}"
        if PII_LABEL.search(label_text):
            counts.pii += 1
            continue
        if is_identity(label_text):  # EEO self-ID: never LLM-guessed; decided by the bank or the owner (D-061)
            continue
        rule = employment_history_option(question)  # D-049, before any LLM or bank layer
        if rule is not None:
            set_proposal(cells, rule, "high - D-049 employment-history rule")
            counts.rule += 1
            counts.confidence["high"] += 1
            _log(counts, cells, question, rule, "high", "D-049 rule")
            counts.proposed += 1
            continue
        if bank_key(cells[U_KEY], bank) is not None:
            counts.bank += 1  # the bank fills this at the next open or refill
            continue
        company, title = applications_lookup(files.applications, cells[U_JOB])
        header = None
        if question.kind in FREE_TYPES:
            header = bank_key(cells[U_KEY], short, strict=True)
        if counts.calls >= max_calls:
            counts.budget_left += 1
            continue
        try:
            if header is not None:
                prompt = _tailor_prompt(question, company, title, header, short[header])
                system = SYSTEM_TAILOR
            else:
                prompt = _fresh_prompt(question, company, title, resume)
                system = SYSTEM_FRESH
            check_outbound(prompt)
        except ValueError:
            counts.refused += 1
            continue
        try:
            reply = complete(prompt, model=model, system=system, max_tokens=1200)
        except llm.LlmError as exc:
            counts.error = str(exc)  # stop: remaining rows stay open and blank
            break
        counts.calls += 1
        level, answer = parse_reply(reply)
        if not answer:
            counts.no_answer += 1
            _log(counts, cells, question, "(none: reply had no ANSWER)", "-", "LLM")
            continue
        value = _values(question, answer if question.kind == "textarea" else " ".join(answer.split()))
        if value is None:
            counts.not_in_options += 1
            _log(counts, cells, question, f"(none: not an option) {answer}", "-", "LLM")
            continue
        if header is not None:
            basis = f'tailored from header "{clean(header, 300)}"'
            counts.tailored += 1
        elif question.kind in FREE_TYPES:
            level, basis = "low", "no short_form match"  # D-028: fresh free response is low
            counts.fresh += 1
        else:
            basis = "LLM from resume"
            counts.fresh += 1
        set_proposal(cells, value, f"{level} - {basis}")
        counts.proposed += 1
        counts.confidence[level] = counts.confidence.get(level, 0) + 1
        _log(counts, cells, question, value, level, "LLM tailored" if header is not None else "LLM fresh")
    write_rows(files.unknowns, cells_list)
    return counts
