"""Answer bank: load config/answers.md and match it to custom application questions.

Keys are normalized labels. Select/multi answers match a live option label (case-insensitive) or, failing
that, the closest option (rapidfuzz, score >= 60; reported as ``ok~``). Text
answers are used as written.
"""

import difflib
import re
import string
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

try:
    from rapidfuzz import fuzz, process
except ImportError:  # difflib fallback below
    fuzz = process = None


HEADER = "| key | answer | source |\n|---|---|---|\n"
# Controls covered by the basic profile prefill or the resume upload.
BASIC_CONTROLS = frozenset(
    {"first_name", "last_name", "email", "phone", "candidate-location", "resume"}
)
_KINDS = {
    "input_text": "text",
    "textarea": "textarea",
    "multi_value_single_select": "select",
    "multi_value_multi_select": "multi",
}
_SEPARATOR = " ; "
_UNESCAPED_PIPE = re.compile(r"(?<!\\)\|")
_MIN_SCORE = 60


@dataclass(frozen=True)
class Question:
    control: str
    key: str
    label: str
    kind: str  # text | textarea | select | multi; empty when unsupported
    api_type: str
    required: bool
    options: Tuple[str, ...]
    source: str = "api"  # api | page (found by live form scan)


@dataclass(frozen=True)
class Planned:
    control: str
    key: str
    kind: str
    values: Tuple[str, ...]
    approx: bool = False  # True when a value is the closest option, not an exact match


def normalize_key(label: str) -> str:
    """Lowercase, collapse whitespace, strip trailing punctuation (e.g. `*`, `:`, `?`)."""
    return " ".join(str(label).split()).lower().rstrip(string.punctuation + " ")


def closest_option(answer: str, options: Sequence[str]) -> Optional[str]:
    """Option label closest to ``answer`` (score >= _MIN_SCORE), else None."""
    if not options:
        return None
    if process is not None:
        hit = process.extractOne(answer, list(options), scorer=fuzz.WRatio)
        label, score = (hit[0], hit[1]) if hit else (None, 0)
    else:
        label = max(options, key=lambda o: difflib.SequenceMatcher(None, answer.lower(), o.lower()).ratio())
        score = 100 * difflib.SequenceMatcher(None, answer.lower(), label.lower()).ratio()
    return label if label is not None and score >= _MIN_SCORE else None


def load_bank(path: Path) -> Dict[str, str]:
    """Return key -> answer. Creates the file with only a header row when absent."""
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(HEADER, encoding="utf-8")
        return {}
    bank: Dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line.startswith("|"):
            continue
        cells = [cell.strip().replace("\\|", "|") for cell in _UNESCAPED_PIPE.split(line)[1:-1]]
        if len(cells) < 2:
            continue
        key = normalize_key(cells[0])
        if key and key != "key":
            bank[key] = cells[1]
    return bank


def custom_questions(payload: Mapping[str, Any]) -> List[Question]:
    """Application and compliance questions, minus basic profile and file controls."""
    groups: List[Any] = [payload.get("questions")]
    compliance = payload.get("compliance")
    if isinstance(compliance, list):
        groups += [s.get("questions") for s in compliance if isinstance(s, Mapping)]
    found = []
    for group in groups:
        if not isinstance(group, list):
            continue
        for item in group:
            question = _question(item)
            if question is not None:
                found.append(question)
    return found


def _question(item: Any) -> "Question | None":
    if not isinstance(item, Mapping):
        return None
    fields = [f for f in item.get("fields") or [] if isinstance(f, Mapping)]
    if not fields:
        return None
    names = {f.get("name") for f in fields}
    types = {f.get("type") for f in fields}
    if names & BASIC_CONTROLS or "input_file" in types:
        return None
    first = fields[0]
    label = " ".join(str(item.get("label") or "").split())
    options = tuple(
        str(v.get("label")) for v in first.get("values") or [] if isinstance(v, Mapping)
    )
    return Question(
        control=str(first.get("name") or ""),
        key=normalize_key(label),
        label=label,
        kind=_KINDS.get(first.get("type"), ""),
        api_type=str(first.get("type")),
        required=bool(item.get("required")),
        options=options,
    )


def page_question(item: Mapping[str, Any]) -> Question:
    """Turn one live-form scan item (see fill.scan_form) into a Question."""
    kinds = {"text": "text", "textarea": "textarea", "combobox": "select", "checkbox": "multi"}
    kind = kinds.get(item["type"], "")
    label = " ".join(str(item.get("label") or "").split())
    return Question(
        control=str(item["id"]),
        key=normalize_key(label),
        label=label,
        kind=kind,
        api_type=f"page:{item['type']}",
        required=bool(item.get("required")),
        options=tuple(str(o) for o in item.get("options") or []),
        source="page",
    )


def plan_answers(
    questions: Sequence[Question], bank: Mapping[str, str]
) -> Tuple[List[Planned], List[Tuple[Question, str]]]:
    """Split questions into bank-answered (valid) and unknown (with a note)."""
    answered: List[Planned] = []
    unknown: List[Tuple[Question, str]] = []
    for question in questions:
        if not question.kind:
            unknown.append((question, "unsupported type"))
            continue
        answer = bank.get(question.key, "").strip()
        if not answer:
            unknown.append((question, "no answer"))
            continue
        approx = False
        if question.kind in ("select", "multi"):
            # Options may be a partial (virtualized) list, so a non-exact value is
            # resolved to the closest visible option at fill time, not here.
            by_fold = {option.strip().casefold(): option for option in question.options}
            values: List[str] = []
            for part in answer.split(_SEPARATOR):
                label = by_fold.get(part.strip().casefold())
                approx = approx or label is None
                values.append(label or part.strip())
            if question.kind == "select" and len(values) != 1:
                unknown.append((question, "answer not in options"))
                continue
            chosen: Tuple[str, ...] = tuple(values)
        else:
            chosen = (answer,)
        answered.append(Planned(question.control, question.key, question.kind, chosen, approx))
    return answered, unknown
