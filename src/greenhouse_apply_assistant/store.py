"""Shared state I/O for the code pipeline (propose, promote, review server).

Row helpers take explicit paths so the same code runs against a temp copy of data/.
Files: ``data/unknowns.md`` (queue table, 11 columns), ``config/answers.md`` (bank),
``config/short_form_answers.md`` (``### Q:`` free responses), ``data/applications.md``.

Queue status (D-071): one status, ``open``. Confidence (``high|med|low``) is the first
word of ``note``. Rows needing Decision Owner review are ``open`` and not (answered with
high confidence). Legacy ``unanswered`` and ``proposed`` rows read as ``open``; they are
rewritten as ``open`` on the next write. Legacy ``confirmed`` rows stay readable.
"""

import fcntl
import re
import shutil
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator, List, Optional, Sequence, Tuple

from .answers import is_identity, normalize_key

PROJECT_ROOT = Path(__file__).resolve().parents[2]
UNKNOWNS_HEAD = [
    "status", "job", "id", "key", "label", "type", "required", "options", "answer", "source", "note",
]
U_STATUS, U_JOB, U_ID, U_KEY, U_LABEL, U_TYPE, U_REQUIRED, U_OPTIONS, U_ANSWER, U_SOURCE, U_NOTE = range(11)
OPEN = "open"
LEGACY_OPEN = ("proposed", "unanswered")  # read as OPEN (D-071); never written again
CONFIDENCE = ("high", "med", "low")
_CONFIDENCE = re.compile(r"^\s*(high|med|low)\b", re.I)
_SPLIT = re.compile(r"(?<!\\)\|")
_SHORT_HEADER = re.compile(r"^#{2,4}\s*Q:\s*(.+?)\s*$")


@dataclass(frozen=True)
class Files:
    unknowns: Path
    answers: Path
    short_form: Path
    applications: Path
    backups: Path
    review: Path


def files(root: Optional[Path] = None) -> Files:
    root = root or PROJECT_ROOT  # read at call time so selftest can redirect it
    data = root / "data"
    return Files(
        unknowns=data / "unknowns.md",
        answers=root / "config" / "answers.md",
        short_form=root / "config" / "short_form_answers.md",
        applications=data / "applications.md",
        backups=data / "backups",
        review=data / "review",
    )


def cell(value: str) -> str:
    """One table cell: whitespace collapsed, pipes escaped (``\\|``)."""
    return " ".join(str(value).split()).replace("|", "\\|")


def split_row(line: str) -> List[str]:
    """Cells of one markdown table row; ``\\|`` inside a cell is not a separator."""
    return [c.strip() for c in _SPLIT.split(line.strip())][1:-1]


def unescape(value: str) -> str:
    return value.replace("\\|", "|").strip()


def parse_rows(text: str) -> List[Tuple[int, List[str]]]:
    """(file line number, cells) for each queue row; line numbers are the stable row IDs.

    Pre-AGT-3 files (10 columns, no ``answer``) are migrated in memory; other lines are dropped.
    Legacy statuses ``proposed``/``unanswered`` are read as ``open`` (D-071).
    """
    rows = []
    for number, line in enumerate(text.splitlines(), 1):
        cells = split_row(line)
        if len(cells) == 10 and cells[1].startswith("https://"):
            # Old order: ... options, note, source -> new: ... options, answer, source, note.
            cells = cells[:8] + ["", cells[9], cells[8]]
        if len(cells) == len(UNKNOWNS_HEAD) and cells[U_JOB].startswith("https://"):
            if cells[U_STATUS] in LEGACY_OPEN:
                cells[U_STATUS] = OPEN
            rows.append((number, cells))
    return rows


def confidence(cells: Sequence[str]) -> str:
    """``high``, ``med``, ``low`` from the note's first word; empty when none (D-071)."""
    match = _CONFIDENCE.match(unescape(cells[U_NOTE]))
    return match.group(1).lower() if match else ""


def needs_review(cells: Sequence[str]) -> bool:
    """Open row the Decision Owner must decide: no answer, or a medium/low answer (D-071)."""
    if cells[U_STATUS] != OPEN:
        return False
    if is_identity(unescape(cells[U_KEY]), unescape(cells[U_LABEL])) and cells[U_REQUIRED] != "yes":
        return False  # optional EEO self-ID: never needs review (DO 2026-12-02)
    return not (unescape(cells[U_ANSWER]) and confidence(cells) == "high")


def render_rows(cells_list: Sequence[Sequence[str]]) -> str:
    lines = ["| " + " | ".join(UNKNOWNS_HEAD) + " |", "|" + "---|" * len(UNKNOWNS_HEAD)]
    lines += ["| " + " | ".join(cells) + " |" for cells in cells_list]
    return "\n".join(lines) + "\n"


def read_rows(path: Path) -> List[Tuple[int, List[str]]]:
    if not path.is_file():
        return []
    return parse_rows(path.read_text(encoding="utf-8"))


def write_rows(path: Path, cells_list: Sequence[Sequence[str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_rows(cells_list), encoding="utf-8")


def row_id(line_no: int) -> str:
    return f"U-{line_no:03d}"


def applications_lookup(path: Path, url: str) -> Tuple[str, str]:
    """(company, title) from the tracker row for this job URL; 'unknown' when absent."""
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            cells = split_row(line)
            if len(cells) == 7 and cells[3] == url:
                return cells[1], cells[2]
    return "unknown company", "unknown title"


@contextmanager
def unknowns_lock(unknowns: Path) -> Iterator[None]:
    """Exclusive flock on ``data/.unknowns.lock`` around a read-modify-write of unknowns.md.

    Serializes CLI runs (open, propose) and review-server Apply so no update is lost.
    Blocking; not re-entrant (do not nest).
    """
    lock = unknowns.with_name(".unknowns.lock")
    lock.parent.mkdir(parents=True, exist_ok=True)
    with lock.open("w") as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(handle, fcntl.LOCK_UN)


def write_atomic(path: Path, text: str) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)


def backup(paths: Sequence[Path], backups: Path, label: str) -> Path:
    """Copy existing files into a new timestamped folder under data/backups/ (never overwrites)."""
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    target = backups / f"{stamp}-{label}"
    target.mkdir(parents=True, exist_ok=False)
    for path in paths:
        if path.is_file():
            shutil.copy2(path, target / path.name)
    return target


def bank_row_count(text: str) -> int:
    """Data rows of config/answers.md (table rows minus header and separator)."""
    count = 0
    for line in text.splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = [unescape(c) for c in _SPLIT.split(line.strip())[1:-1]]
        if len(cells) < 2 or cells[0].lower() == "key" or set(cells[0]) <= set("-: "):
            continue
        count += 1
    return count


def short_form_count(text: str) -> int:
    return sum(1 for line in text.splitlines() if _SHORT_HEADER.match(line))


def find_bank_key(text: str, key: str) -> Optional[str]:
    """Current answer for a bank key (first matching row), else None."""
    for line in text.splitlines():
        if not line.lstrip().startswith("|"):
            continue
        cells = [unescape(c) for c in _SPLIT.split(line.strip())[1:-1]]
        if len(cells) >= 2 and cells[0].lower() != "key" and normalize_key(cells[0]) == key:
            return cells[1]
    return None


def find_short_form(text: str, key: str) -> Optional[str]:
    """Current body (``A:`` stripped) of the ``### Q:`` section normalizing to key, else None."""
    lines = text.splitlines()
    for index, line in enumerate(lines):
        match = _SHORT_HEADER.match(line)
        if match and normalize_key(match.group(1)) == key:
            body = "\n".join(_section(lines, index)).strip()
            return body[2:].strip() if body.startswith("A:") else body
    return None


def _section(lines: List[str], start: int) -> List[str]:
    """Body lines after header ``start``, up to the next line starting with ``#``."""
    end = start + 1
    while end < len(lines) and not lines[end].startswith("#"):
        end += 1
    return lines[start + 1:end]


def set_bank(text: str, key: str, answer: str) -> Tuple[str, str]:
    """Set ``key | answer | you`` in config/answers.md text. Returns (text, same|changed|new)."""
    lines = text.splitlines()
    fresh = f"| {cell(key)} | {cell(answer)} | you |"
    last_table = None
    for index, line in enumerate(lines):
        if not line.lstrip().startswith("|"):
            continue
        last_table = index
        cells = [unescape(c) for c in _SPLIT.split(line.strip())[1:-1]]
        if len(cells) >= 2 and cells[0].lower() != "key" and normalize_key(cells[0]) == key:
            if cells[1] == answer.strip():
                return text, "same"
            lines[index] = fresh
            return "\n".join(lines) + "\n", "changed"
    if last_table is None:
        lines.append(fresh)
    else:
        lines.insert(last_table + 1, fresh)
    return "\n".join(lines) + "\n", "new"


def set_short_form(text: str, label: str, key: str, answer: str) -> Tuple[str, str]:
    """Set the ``### Q: label`` section body to answer. Returns (text, same|changed|new)."""
    lines = text.splitlines()
    body = ["", *(f"A: {line}" if i == 0 else line for i, line in enumerate(answer.splitlines())), ""]
    for index, line in enumerate(lines):
        match = _SHORT_HEADER.match(line)
        if match and normalize_key(match.group(1)) == key:
            current = "\n".join(_section(lines, index)).strip()
            current = current[2:].strip() if current.startswith("A:") else current
            if current == answer.strip():
                return text, "same"
            end = index + 1 + len(_section(lines, index))
            lines[index + 1:end] = body
            return "\n".join(lines).rstrip("\n") + "\n", "changed"
    lines += ["", f"### Q: {label}", *body]
    return "\n".join(lines).rstrip("\n") + "\n", "new"
