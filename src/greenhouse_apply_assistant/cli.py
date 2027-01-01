"""Greenhouse assistant: discover, search, inspect, open, run, refill, plus the LLM pipeline.

Nothing here submits an application. ``open`` prefills a fixed profile whitelist and a
resume in a headed browser, then leaves submission to the human. The LLM commands
(``llm-check``, ``propose``) and the queue commands (``promote``, ``review-server``) are
code steps; the agent is not in the loop (D-065).
"""

import argparse
import fcntl
import io
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import urllib.error
import urllib.request
import webbrowser
from collections import Counter
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from dataclasses import replace
from datetime import datetime, timezone
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Optional, Sequence, Tuple

import yaml

from .answers import (
    _ALIASES,
    Planned,
    Question,
    bank_key,
    normalize_key,
    city_state_zip,
    closest_option,
    custom_questions,
    decline_option,
    employment_history_option,
    is_identity,
    load_bank,
    load_short_form,
    page_question,
    plan_answers,
    profile_address,
)
from .client import InvalidJobUrlError, JobUrl, fetch_greenhouse_job, parse_job_url
from .denylist import denied_by, load_denylist
from .discovery import filter_board, search_board
from .fill import fill_answers, fill_profile, scan_form, upload_resume
from . import llm
from .promote import PromoteError, promote
from .propose import propose as run_propose
from . import store
from .review import DEFAULT_PORT, ReviewServer, serve as serve_review
from .sanitize import load_resume
from .store import (
    OPEN, confidence, files as store_files, find_bank_key, needs_review, read_rows, row_id, unescape,
    unknowns_lock, write_rows,
)
from .search import (
    LOGIN_WAIT_SECONDS,
    REQUEST_GAP_SECONDS,
    fetch_search_posts,
    family_key,
    load_role_families,
    location_params,
    screen_posts,
)


# Resolve from the installed module, not the caller's current directory.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
# Prepared resume PDFs live in role-family subdirectories under this root.
DEFAULT_RESUME_ROOT = Path.home() / "Documents" / "resume" / "role_family_build"
CHROME_FIX = "install Google Chrome from https://www.google.com/chrome"
# `run` leaves its window open: one fresh user-data-dir per run (never the search profile).
REVIEW_ROOT = Path.home() / ".config" / "greenhouse-assistant" / "review-windows"
# Start tab Chrome opens with a new window (Playwright reports the new-tab-page URL).
_START_PAGES = ("about:blank", "chrome://newtab/", "chrome://new-tab-page/")
_MAC_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
# Answer bank (user data, git-ignored) and generated list of unbanked questions.
ANSWERS_PATH = PROJECT_ROOT / "config" / "answers.md"
# Free-response answers for textarea/text questions (matched by ``### Q:`` header).
SHORT_FORM_PATH = PROJECT_ROOT / "config" / "short_form_answers.md"
UNKNOWNS_PATH = PROJECT_ROOT / "data" / "unknowns.md"
# Simple run lock: one write-producing command at a time (flock, released on exit or crash).
RUN_LOCK_PATH = PROJECT_ROOT / "data" / ".run.lock"
_RUN_LOCKED_COMMANDS = {"run", "refill", "daily", "open", "propose"}
# Window left open by the latest `run` (port, profile dir, pid, job tabs); overwritten each run.
WINDOW_STATE_PATH = PROJECT_ROOT / "data" / "review-window.json"
# Local log of prefilled jobs; the owner edits status to "submitted" by hand.
APPLICATIONS_PATH = PROJECT_ROOT / "data" / "applications.md"
_APPLICATIONS_HEAD = "| date | company | title | url | resume | required-empty | status |"
_KEY_WIDTH = 60
# Unattended run summary (M5, SUM-1, D-039): one row per `run` in data/runs.md.
RUNS_PATH = PROJECT_ROOT / "data" / "runs.md"
_RUNS_HEAD = (
    "| time (UTC) | query | read | matched | prefilled | fit pass | mismatches "
    "| required-empty | unanswered | stopped | notes |"
)
# Per-run caps (GRD-1, GRD-3). Values live in config/guardrails.yaml; these are
# only the fallback when that file is missing or a key is absent.
#   max_read: postings given a fit evaluation per run (search, discover --filter)
#   max_prefill: matches kept per run; also max URLs per `open` call
#   max_pages: search result pages read by `search` (~12 jobs each; 3 s apart)
#   max_llm_calls: LLM calls per propose run (D-065); cost cap
#   models: model per LLM step (D-070); --model on propose overrides one run
DEFAULT_GUARDRAILS: Dict[str, Any] = {
    "max_read": 50, "max_prefill": 5, "max_pages": 8, "max_llm_calls": 30,
    "models": {"propose": "claude-sonnet-5-5"},
}
# Pause between jobs when `open` gets several URLs (rate-limit guard).
_OPEN_GAP_SECONDS = 10
# `search` keywords when neither --query nor --family is given.
DEFAULT_QUERY = "Software Engineer"
# Profile keys the preflight reports on (values are never printed).
_PROFILE_KEYS = ("first_name", "last_name", "email", "phone", "city")
_LOCATION_KEYS = ("candidate-location", "country", "state")


def _load_yaml_mapping(path: Path, label: str) -> Mapping[str, Any]:
    try:
        with path.open("r", encoding="utf-8") as source:
            value = yaml.safe_load(source)
    except Exception as exc:
        raise ValueError(f"could not read {label} YAML") from exc
    if not isinstance(value, Mapping):
        raise ValueError(f"{label} YAML must contain a mapping")
    return value


def _project_config_path(filename: str) -> Path:
    return PROJECT_ROOT / "config" / filename


def _guardrails() -> Dict[str, int]:
    """Per-run caps from config/guardrails.yaml; code defaults fill missing keys."""
    caps = {key: value for key, value in DEFAULT_GUARDRAILS.items() if key != "models"}
    path = _project_config_path("guardrails.yaml")
    if not path.is_file():
        return caps
    loaded = _load_yaml_mapping(path, "guardrails")
    for key in caps:
        if key not in loaded:
            continue
        value = loaded[key]
        if isinstance(value, bool) or not isinstance(value, int) or value < 1:
            raise ValueError(f"guardrails {key} must be a positive integer in {path.name}")
        caps[key] = value
    return caps


def _models() -> Dict[str, str]:
    """Model per LLM step (propose) from config/guardrails.yaml `models:` (D-070).

    Unset, blank or unknown keys fall back to DEFAULT_GUARDRAILS["models"].
    """
    models = dict(DEFAULT_GUARDRAILS["models"])
    path = _project_config_path("guardrails.yaml")
    if not path.is_file():
        return models
    loaded = _load_yaml_mapping(path, "guardrails").get("models")
    if isinstance(loaded, Mapping):
        for step in models:
            value = loaded.get(step)
            if isinstance(value, str) and value.strip():
                models[step] = value.strip()
    return models


def _caps(args: argparse.Namespace) -> Dict[str, int]:
    """Config caps, overridden by --limit (max_prefill), --max-read, --pages when given."""
    caps = _guardrails()
    for flag, key in (("limit", "max_prefill"), ("max_read", "max_read"), ("pages", "max_pages")):
        if getattr(args, flag, None) is not None:
            caps[key] = getattr(args, flag)
    return caps


def _run_counts(caps: Mapping[str, int], read: int, matched: int, shown: int, stopped: str) -> str:
    """Run summary head: postings read vs cap, matches, shown, and why reading stopped."""
    return (
        f"read {read}/{caps['max_read']} (max_read), matched {matched}, "
        f"shown {shown} (max_prefill {caps['max_prefill']}), stopped: {stopped}"
    )


def _require_file(value: str, label: str, suffix: Optional[str] = None) -> Path:
    path = Path(value).expanduser()
    if not path.is_file():
        raise ValueError(f"{label} must be an existing local file")
    if suffix is not None and path.suffix.lower() != suffix:
        raise ValueError(f"{label} must have {suffix} extension")
    return path.resolve()


def _resume_root(value: Optional[str]) -> Path:
    return Path(value or os.environ.get("RESUME_ROOT") or DEFAULT_RESUME_ROOT).expanduser()


def _family_dirs(root: Path) -> List[str]:
    if not root.is_dir():
        raise ValueError(f"resume root not found: {root} (set --resume-root or $RESUME_ROOT)")
    return sorted(p.name for p in root.iterdir() if p.is_dir() and not p.name.startswith("."))


def _resume_pdfs(root: Path) -> list:
    """All prepared PDFs as sorted ``family/filename`` relative paths."""
    return sorted(
        path.relative_to(root)
        for path in root.glob("*/*")
        if path.suffix.lower() == ".pdf" and path.is_file()
    )


def _resolve_resume(choice: str, root: Path) -> Path:
    """Pick one PDF: explicit .pdf path, role-family dir, or unique filename substring."""
    if Path(choice).suffix.lower() == ".pdf":
        return _require_file(choice, "PDF resume", ".pdf")
    pdfs = _resume_pdfs(root)
    family = [pdf for pdf in pdfs if pdf.parts[0] == choice]
    matches = family or [pdf for pdf in pdfs if choice.lower() in pdf.name.lower()]
    if len(matches) != 1:
        listing = ", ".join(pdf.as_posix() for pdf in (matches if matches else pdfs))
        reason = "matches several" if matches else "matches none"
        raise ValueError(
            f"--resume {choice!r} {reason}; choose one of: {listing or 'no PDFs found'}"
        )
    return root / matches[0]


def _has_value(profile: Mapping[str, Any], key: str) -> bool:
    value = profile.get(key)
    return isinstance(value, str) and bool(value.strip())


def _question_counts(job: Any) -> Dict[str, int]:
    payload = job.payload
    compliance = payload.get("compliance", [])
    compliance_count = 0
    if isinstance(compliance, list):
        compliance_count = sum(
            len(section.get("questions", []))
            for section in compliance
            if isinstance(section, Mapping)
            and isinstance(section.get("questions", []), list)
        )
    demographic = payload.get("demographic_questions") or []
    if isinstance(demographic, Mapping):
        demographic = demographic.get("questions", [])
    return {
        "application": len(job.questions),
        "compliance": compliance_count,
        "demographic": len(demographic) if isinstance(demographic, list) else 0,
        "location": (
            len(payload["location_questions"])
            if isinstance(payload.get("location_questions"), list)
            else 0
        ),
    }


def _inspect(url: str) -> Dict[str, Any]:
    """Read one public Greenhouse job and report its custom questions and planned answers.

    Inputs: a hosted Greenhouse job URL. Steps: (1) fetch the job JSON over HTTP;
    (2) plan answers from the answer banks, free answers and applicant profile;
    (3) merge the unanswered questions into data/unknowns.md; (4) print a summary
    line to stderr and return the job facts and question counts as a dict.
    Side effects: writes data/unknowns.md only. No browser is opened and nothing
    is submitted.
    """
    job = fetch_greenhouse_job(url)  # HTTP only; no browser
    questions = custom_questions(job.payload)
    profile = _load_yaml_mapping(_project_config_path("applicant.yaml"), "profile")
    answered, unknown = _plan(questions, _answer_layers(job.job_url), _free_answers(), profile)
    _write_unknowns(job.job_url, unknown)  # unanswered questions feed the review table
    print(
        f"unknowns: {UNKNOWNS_PATH} ({len(questions)} questions, "
        f"{len(answered)} answered, {sum(p.fuzzy for p in answered)} via fuzzy bank, {len(unknown)} unknown)",
        file=sys.stderr,
    )
    return {
        "job": {
            "board_token": job.board_token,
            "job_id": job.job_id,
            "url": job.job_url,
            "title": job.payload.get("title"),
            "company": job.payload.get("company_name"),
        },
        "question_counts": _question_counts(job),
    }


# Column indexes into an unknowns row (see _UNKNOWNS_HEAD).
_U_STATUS, _U_JOB, _U_KEY, _U_ANSWER, _U_SOURCE, _U_NOTE = 0, 1, 3, 8, 9, 10


def _write_unknowns(job_url: str, unknown: Sequence[Tuple[Question, str]]) -> None:
    """Merge one job's unanswered questions into data/unknowns.md, keyed by (job URL, key).

    Rows of other jobs are kept. This job's rows are replaced by the current run;
    rows for keys no longer unanswered are dropped, unless they hold an answer or a
    non-open status (D-071), which is kept.
    """
    with unknowns_lock(UNKNOWNS_PATH):
        _merge_unknowns(job_url, unknown)


def _merge_unknowns(job_url: str, unknown: Sequence[Tuple[Question, str]]) -> None:
    job = _cell(job_url)
    fresh: Dict[str, list] = {}
    for question, note in unknown:
        fresh[_cell(question.key)] = [
            OPEN,
            job,
            _cell(question.control),
            _cell(question.key),
            _cell(question.label),
            _cell(question.kind or question.api_type),
            "yes" if question.required else "no",
            _cell(" ; ".join(question.options)),
            "",
            _cell(question.source),
            _cell(note),
        ]
    out: list = []
    for cells in _unknowns_rows():
        if cells[_U_JOB] != job:
            out.append(cells)
        elif cells[_U_KEY] in fresh:
            row = fresh.pop(cells[_U_KEY])
            if _kept(cells):
                # Keep the answer, status, source and note already set on this row.
                for index in (_U_STATUS, _U_ANSWER, _U_SOURCE, _U_NOTE):
                    row[index] = cells[index]
            out.append(row)
        elif _kept(cells):
            out.append(cells)
    out += fresh.values()
    write_rows(UNKNOWNS_PATH, out)


def _unknowns_rows() -> list:
    """Existing queue rows (raw cells, 11 columns); see ``store.parse_rows`` for migration."""
    return [cells for _, cells in read_rows(UNKNOWNS_PATH)]


def _kept(cells: Sequence[str]) -> bool:
    """A row that holds an answer or a non-open status (legacy ``confirmed``; D-071)."""
    return cells[_U_STATUS] != OPEN or bool(cells[_U_ANSWER])


def _answer_layers(job_url: str) -> List[Dict[str, str]]:
    """Answer maps for inspect/open, highest priority first (D-027, D-028).

    Order: ``config/answers.md`` bank, then legacy ``confirmed`` rows of any job (same key),
    then this job's ``open`` rows whose confidence is ``high`` (D-071). Rows with an empty
    answer are ignored; medium, low and other jobs' rows are never used.
    """
    job = _cell(job_url)
    this_job: Dict[str, str] = {}
    confirmed: Dict[str, str] = {}
    for cells in _unknowns_rows():
        answer = cells[_U_ANSWER].replace("\\|", "|").strip()
        key = cells[_U_KEY].replace("\\|", "|").strip()
        if not answer or not key:
            continue
        if cells[_U_STATUS] == "confirmed":
            confirmed.setdefault(key, answer)
        if cells[_U_JOB] == job and cells[_U_STATUS] == OPEN and confidence(cells) == "high":
            this_job.setdefault(key, answer)
    return [load_bank(ANSWERS_PATH), confirmed, this_job]


def _free_answers() -> Dict[str, str]:
    return load_short_form(SHORT_FORM_PATH)


def _selectable(planned: Planned, question: Question) -> bool:
    """Every chosen value is (or closely matches) a page option; unknown options pass."""
    if planned.kind not in ("select", "multi") or not question.options:
        return True
    return all(closest_option(value, question.options) is not None for value in planned.values)


def _plan(
    questions: Sequence[Question],
    layers: Sequence[Mapping[str, str]],
    free: Mapping[str, str] = {},
    profile: Mapping[str, Any] = {},
) -> Tuple[List[Planned], List[Tuple[Question, str]]]:
    """Answer each question from the first layer whose answer resolves to a page option.

    A bank answer that matches no option falls through to the next layer instead of
    becoming a ``mismatch`` (the bank still wins whenever it resolves). After the
    bank layers, ``free`` (short-form answers) applies to text/textarea only, with a
    strict key match (plain ratio), so a header naming another company does not fill.
    """
    answered: List[Planned] = []
    unknown: List[Tuple[Question, str]] = []
    for question in questions:
        if not question.kind:
            if not is_identity(question.key, question.label) or question.required:
                unknown.append((question, "unsupported type"))
            continue
        if is_identity(question.key, question.label):  # EEO self-ID (DO 2026-12-02): conditional
            if not question.required:
                continue  # optional: skip, no row, not counted
            decline = decline_option(question.options)
            covered = any(bank_key(question.key, layer) is not None for layer in layers)
            if decline is not None and covered:  # required: decline option, bank source (D-061)
                answered.append(Planned(question.control, question.key, question.kind, (decline,)))
            else:  # required, no decline option (or no bank decline row): never guess; open row
                note = "required EEO: no decline option" if decline is None else "required EEO: no bank decline row"
                unknown.append((question, note))
            continue
        found: Optional[Planned] = None
        tried = False
        rule = employment_history_option(question)  # hard rule D-049, before any bank layer
        if rule is not None:
            answered.append(Planned(question.control, question.key, question.kind, (rule,)))
            continue
        address = profile_address(question, profile)  # D-050, before the bank layers
        if address is not None:
            answered.append(Planned(question.control, question.key, question.kind, (address,)))
            continue
        if question.kind == "text" and re.search(r"\bcity\b", question.key) and re.search(r"\bzip\b", question.key):
            composed = city_state_zip(layers)  # bank city+state+zip; fails closed without a zip
            if composed is not None:
                answered.append(Planned(question.control, question.key, question.kind, (composed,)))
                continue
        for layer in layers:
            key = bank_key(question.key, layer)
            if key is None:
                continue
            tried = True
            planned, _ = plan_answers([question], {question.key: layer[key]})
            if planned and _selectable(planned[0], question):
                fuzzy = key not in (question.key, _ALIASES.get(question.key))
                found = replace(planned[0], fuzzy=fuzzy)
                break
        if found is None and question.kind in ("text", "textarea"):
            key = bank_key(question.key, free, strict=True)
            if key is not None:
                tried = True
                planned, _ = plan_answers([question], {question.key: free[key]})
                found = planned[0] if planned else None
        if found is None:
            unknown.append((question, "answer not in options" if tried else "no answer"))
        else:
            answered.append(found)
    return answered, unknown


def _page_question(item: Mapping[str, Any]) -> Question:
    """Live-scan item as a Question; an unlabelled checkbox gets key ``checkbox:<id>``."""
    question = page_question(item)
    if item["type"] == "checkbox" and not question.label:
        question = replace(question, key=f"checkbox:{item['id']}", kind="checkbox")
    return question


def _cell(value: str) -> str:
    return " ".join(value.split()).replace("|", "\\|")


def _split_row(line: str) -> List[str]:
    """Cells of one tracker table row; ``\\|`` inside a cell is an escaped pipe, not a separator."""
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())][1:-1]


def _tracked_jobs() -> Dict[Tuple[str, int], str]:
    """(board token, job id) -> tracker status for each data/applications.md row whose url parses.

    Any row counts as tracked, whatever its status text. Missing or empty file gives {}.
    """
    if not APPLICATIONS_PATH.is_file():
        return {}
    tracked: Dict[Tuple[str, int], str] = {}
    for line in APPLICATIONS_PATH.read_text(encoding="utf-8").splitlines():
        cells = _split_row(line)
        if len(cells) != 7:
            continue
        try:
            job = parse_job_url(cells[3])
        except InvalidJobUrlError:
            continue
        tracked.setdefault((job.board_token, job.job_id), cells[6] or "(no status)")
    return tracked


def _record_application(
    company: str, title: str, url: str, resume: str, required_empty: int
) -> None:
    """Append or refresh the job's row; an existing url keeps its status cell."""
    date = datetime.now().astimezone().strftime("%Y-%m-%dT%H:%M")
    fresh = [date, _cell(company), _cell(title), url, _cell(resume), str(required_empty)]
    if APPLICATIONS_PATH.is_file():
        lines = APPLICATIONS_PATH.read_text(encoding="utf-8").splitlines()
    else:
        lines = [_APPLICATIONS_HEAD, "|" + "---|" * 7]
    for index, line in enumerate(lines):
        cells = _split_row(line)
        if len(cells) == 7 and cells[3] == url:
            lines[index] = "| " + " | ".join([fresh[0], *cells[1:4], fresh[4], fresh[5], cells[6]]) + " |"
            break
    else:
        lines.append("| " + " | ".join([*fresh, "prefilled"]) + " |")
    APPLICATIONS_PATH.parent.mkdir(parents=True, exist_ok=True)
    APPLICATIONS_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _table(jobs: Sequence[Any], fits: Optional[Sequence[str]] = None, label: str = "Fit") -> str:
    head = ["#", "Title", "Location", "URL"] + ([label] if fits is not None else [])
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for number, job in enumerate(jobs, 1):
        cells = [
            str(number),
            _cell(str(job.payload.get("title") or "")),
            _cell(_location(job.payload)),
            job.job_url,
        ]
        if fits is not None:
            cells.append(_cell(fits[number - 1]))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def _clip(text: str, width: int) -> str:
    text = " ".join(text.split())
    return text if len(text) <= width else text[: width - 1] + "…"


def _location(payload: Mapping[str, Any]) -> str:
    location = payload.get("location")
    if isinstance(location, Mapping):
        location = location.get("name")
    return location.strip() if isinstance(location, str) else ""


def _discover(args: argparse.Namespace) -> str:
    """List open jobs on a seed job's Greenhouse board as a markdown table.

    Inputs: the seed job URL; ``--filter`` applies fit criteria, context rules and
    the denylist, adds a Fit column and keeps at most ``--limit`` matches (bounded by
    ``--max-read``); ``--out`` also writes the table to a file.
    Steps: (1) list the board; (2) without ``--filter`` tabulate every open
    job, with ``--filter`` fit-evaluate postings and tabulate only the matches;
    (3) append a summary line; (4) write ``--out`` if given and return the text.
    Side effects: only the ``--out`` file. No browser, no application data written,
    never submits.
    """
    search = search_board(args.url)  # list every open, non-prospect job on the board
    # Already-tracked jobs (data/applications.md, any status) are listed as "tracked" but
    # never fit-evaluated, prefilled or counted against --limit.
    tracked = _tracked_jobs()
    listed = [j for j in search.candidates if (j.board_token, j.job_id) in tracked]
    search = replace(
        search,
        candidates=tuple(j for j in search.candidates if (j.board_token, j.job_id) not in tracked),
    )
    if not args.filter:
        # Status column only when some listed job is already tracked (table otherwise unchanged).
        table = _table(
            list(search.candidates) + listed,
            ([""] * len(search.candidates) + ["tracked"] * len(listed)) if listed else None,
            label="Status",
        )
        summary = (
            f"{len(search.candidates)} open jobs on board {search.board_token} "
            f"(listing total {search.total}; {search.prospects} prospect and "
            f"{search.unclassified} unclassified excluded"
            + (f"; {len(listed)} already tracked" if listed else "") + ")"
        )
    else:
        caps = _caps(args)
        criteria, context_rules = _fit_config()
        result = filter_board(
            search, criteria, context_rules, _denylist(),
            max_read=caps["max_read"], max_matches=caps["max_prefill"],
        )
        shown = result.matches
        table = _table(
            [job for job, _ in shown] + listed,
            [fit for _, fit in shown] + ["tracked"] * len(listed),
        )
        reasons = ", ".join(
            f"{code}={count}" for code, count in result.rejection_reason_counts.items()
        )
        summary = (
            f"{_run_counts(caps, result.read, len(result.matches), len(shown), result.stopped)}; "
            f"{result.rejected} rejected of {len(search.candidates)} open jobs on board "
            f"{search.board_token}; {len(listed)} already tracked (not evaluated); "
            f"rejection reasons: {reasons or 'none'}"
        )
    text = f"{table}\n\n{summary}\n"
    if args.out:
        out = Path(args.out).expanduser()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
    return text


def _fit_config() -> Tuple[Mapping[str, Any], Mapping[str, Any]]:
    criteria = _load_yaml_mapping(_project_config_path("criteria.yaml"), "criteria")
    context_path = _project_config_path("context_rules.yaml")
    context_rules = (
        _load_yaml_mapping(context_path, "context rules") if context_path.is_file() else {}
    )
    return criteria, context_rules


def _family_list(root: Path) -> str:
    """`search --family list`: each resume role-family dir and its keywords row (if any)."""
    rows = load_role_families(_project_config_path("role_families.md"))
    lines = [
        f"{name} | {rows.get(family_key(name), '(no row in config/role_families.md)')}"
        for name in _family_dirs(root)
    ]
    return "\n".join(lines) + "\n"


def _family_query(family: str, root: Path) -> Tuple[str, str, str]:
    """(dir name, keywords, PDF `open --resume` would pick) for `search --family`."""
    dirs = _family_dirs(root)
    name = next((d for d in dirs if family_key(d) == family_key(family)), None)
    if name is None:
        raise ValueError(
            f"--family {family!r} is not a resume directory under {root}; "
            f"choose one of: {', '.join(dirs) or 'none'} (or --family list)"
        )
    keywords = load_role_families(_project_config_path("role_families.md")).get(family_key(name))
    if keywords is None:
        raise ValueError(
            f"no keywords for family {name!r}; add a row '| {name} | <keywords> |' "
            "to config/role_families.md"
        )
    resume = _resolve_resume(name, root).relative_to(root).as_posix()
    return name, keywords, resume


def _search(args: argparse.Namespace) -> Tuple[str, Dict[str, Any]]:
    """Logged-in my.greenhouse.io search (server-side location), then fit + denylist.

    Returns the markdown text and run stats for `run` (query, read, matched, shown, stopped).
    """
    if args.family == "list":
        return _family_list(_resume_root(args.resume_root)), {}
    query = args.query or DEFAULT_QUERY
    family_line = ""
    family_terms: List[str] = []
    if args.family is not None:
        name, keywords, resume = _family_query(args.family, _resume_root(args.resume_root))
        query = args.query or keywords
        # The family's own keywords count as allowed title terms for this run
        # (D-029 role gate would otherwise reject e.g. "Applied AI Engineer").
        family_terms = [keywords]
        family_line = f"family {name}: query {query!r}; open --resume {name} would use {resume}\n\n"
    caps = _caps(args)
    posts = fetch_search_posts(
        query, location_params(args.location), caps["max_pages"],
        getattr(args, "login_wait", LOGIN_WAIT_SECONDS),
    )
    kept, not_hosted = screen_posts(posts)  # drop rows not on job-boards before fit
    # Drop already-tracked jobs before any cap or fit read, so they never use --max-read/--limit.
    tracked = _tracked_jobs()
    open_rows = []
    already_tracked = 0
    for result in kept:
        fresh = tuple(j for j in result.candidates if (j.board_token, j.job_id) not in tracked)
        already_tracked += len(result.candidates) - len(fresh)
        if fresh:
            open_rows.append(replace(result, candidates=fresh))
    kept = open_rows
    criteria, context_rules = _fit_config()
    if family_terms:
        allowed = list(criteria.get("allowed_role_terms") or []) + family_terms
        criteria = {**criteria, "allowed_role_terms": allowed}
    denylist = _denylist()
    matches: List[Tuple[Any, str]] = []
    rejected = 0
    reason_counts: Dict[str, int] = {}
    rejections: List[Tuple[Any, Tuple[str, ...]]] = []
    read = 0
    stopped = "exhausted"
    for result in kept:
        if len(matches) >= caps["max_prefill"]:
            stopped = "max_prefill"
            break
        if read >= caps["max_read"]:
            stopped = "max_read"
            break
        if read:
            time.sleep(REQUEST_GAP_SECONDS)  # one fit evaluation per row; spaced
        found = filter_board(result, criteria, context_rules, denylist)
        # A denylisted row is refused without a fit evaluation, so it is not "read".
        read += found.read
        matches += list(found.matches)
        rejected += found.rejected
        for code, count in found.rejection_reason_counts.items():
            reason_counts[code] = reason_counts.get(code, 0) + count
        rejections += list(found.rejections)
    shown = matches[: caps["max_prefill"]]
    table = _search_table(shown)
    reasons = ", ".join(f"{code}={count}" for code, count in sorted(reason_counts.items()))
    summary = (
        f"{_run_counts(caps, read, len(matches), len(shown), stopped)}; "
        f"{rejected} rejected of {len(kept)} rows '{query}' at {args.location} "
        f"({len(posts)} unique results over up to {caps['max_pages']} pages; "
        f"{not_hosted} not on job-boards dropped); {already_tracked} already tracked (skipped); "
        f"rejection reasons: {reasons or 'none'}"
    )
    text = f"{family_line}{table}\n\n{summary}\n"
    if args.out:
        out = Path(args.out).expanduser()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
    stats = {
        "query": query, "read": read, "matched": len(matches), "shown": shown,
        "stopped": stopped, "tracked": already_tracked, "rejections": rejections,
        "reason_counts": reason_counts,
    }
    return text, stats


def _search_table(rows: Sequence[Tuple[Any, str]]) -> str:
    head = ["#", "Board", "Job id", "Company", "Title", "Location", "URL", "Fit"]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for number, (job, fit) in enumerate(rows, 1):
        cells = [
            str(number),
            job.board_token,
            str(job.job_id),
            _cell(str(job.payload.get("company_name") or "")),
            _cell(str(job.payload.get("title") or "")),
            _cell(_location(job.payload)),
            job.job_url,
            _cell(fit),
        ]
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def _denylist() -> list:
    path = _project_config_path("denylist.md")
    if not path.is_file():
        raise ValueError(f"denylist file missing: {path}")
    return load_denylist(path)


def _playwright() -> Any:
    # Lazy import keeps inspect/discover free of browser dependencies.
    from playwright.sync_api import sync_playwright

    return sync_playwright()


def _chrome_binary() -> Optional[str]:
    """Installed Google Chrome app (macOS) or a Chrome-like binary on PATH."""
    if Path(_MAC_CHROME).exists():
        return _MAC_CHROME
    for name in ("google-chrome", "chrome", "chromium"):
        found = shutil.which(name)
        if found:
            return found
    return None


def _chrome_installed() -> bool:
    return _chrome_binary() is not None


def _launch_detached(playwright: Any) -> Tuple[Any, Dict[str, Any]]:
    """Start headed Chrome as its own session (survives this process), attach over CDP.

    The window gets a fresh user-data-dir under REVIEW_ROOT and a free port on
    127.0.0.1. Attaching does not own the browser: the caller must not close it.
    Also returns the window's port, user-data-dir and pid for WINDOW_STATE_PATH.
    """
    binary = _chrome_binary()
    if binary is None:
        raise RuntimeError("Google Chrome not found")
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    REVIEW_ROOT.mkdir(parents=True, exist_ok=True)
    user_dir = tempfile.mkdtemp(prefix=datetime.now().strftime("%Y%m%d-%H%M%S-"), dir=REVIEW_ROOT)
    proc = subprocess.Popen(
        [binary, f"--remote-debugging-port={port}", f"--user-data-dir={user_dir}",
         "--no-first-run", "--no-default-browser-check"],
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    endpoint = f"http://127.0.0.1:{port}"
    deadline = time.monotonic() + 20
    while True:
        try:
            urllib.request.urlopen(f"{endpoint}/json/version", timeout=1).close()
            break
        except OSError:
            if time.monotonic() > deadline:
                raise RuntimeError("Chrome did not open its debugging port")
            time.sleep(0.25)
    window = {"port": port, "user_data_dir": user_dir, "pid": proc.pid}
    return playwright.chromium.connect_over_cdp(endpoint), window


def _save_window(window: Mapping[str, Any], ready: Sequence[Any]) -> None:
    """Record the window `run` left open so `refill` can find its tabs."""
    tabs = [
        {
            "url": job_url.original_url,
            "company": str(job.payload.get("company_name") or ""),
            "title": str(job.payload.get("title") or ""),
            "resume": str(resume_pdf),
        }
        for job_url, job, _, resume_pdf in ready
    ]
    state = {
        "saved_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        **window,
        "tabs": tabs,
    }
    WINDOW_STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    WINDOW_STATE_PATH.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")


def _same_job(landed_url: str, expected: JobUrl) -> bool:
    try:
        landed = parse_job_url(landed_url)
    except InvalidJobUrlError:
        return False
    return (landed.board_token, landed.job_id) == (expected.board_token, expected.job_id)


def _describe(exc: BaseException) -> str:
    """Exception type and first message line; local paths and profile values are allowed."""
    lines = str(exc).strip().splitlines()
    return f"{type(exc).__name__}: {lines[0] if lines else 'no message'}"


def _where(exc: BaseException) -> str:
    """``_describe`` plus the innermost project frame (file:line) and the locator Playwright was waiting on."""
    frames = [f for f in traceback.extract_tb(exc.__traceback__) if "greenhouse_apply_assistant" in f.filename]
    site = f" at {Path(frames[-1].filename).name}:{frames[-1].lineno} {frames[-1].name}" if frames else ""
    waiting = re.search(r"waiting for (.+)", str(exc))
    return _describe(exc) + site + (f"; {waiting.group(1).strip()[:120]}" if waiting else "")


def _fail(name: str, detail: str, fix: Optional[str] = None) -> int:
    print(f"{name}: fail - {detail}", file=sys.stderr)
    if fix:
        print(f"  fix: {fix}", file=sys.stderr)
    return 2


def _open(args: argparse.Namespace) -> int:
    root = _resume_root(args.resume_root)
    if args.resume == ["list"]:
        print("\n".join(pdf.as_posix() for pdf in _resume_pdfs(root)))
        return 0
    # Warn only: an explicit URL is never refused because the tracker already has it.
    tracked = _tracked_jobs()
    for url in args.url:
        try:
            seen = parse_job_url(url)
        except InvalidJobUrlError:
            continue
        status = tracked.get((seen.board_token, seen.job_id))
        if status is not None:
            print(f"warning: {url} is already tracked in data/applications.md (status: {status})",
                  file=sys.stderr)
    # `run --limit N` raises the cap for that run only; direct `open` uses max_prefill.
    max_prefill = getattr(args, "limit", None) or _guardrails()["max_prefill"]
    if len(args.url) > max_prefill:
        return _fail(
            "limit",
            f"{len(args.url)} URLs given; max_prefill is {max_prefill} "
            "(config/guardrails.yaml; --limit on run); open at most that many per run",
        )
    # --resume once applies to every URL; otherwise one --resume per URL, in order.
    if len(args.resume) not in (1, len(args.url)):
        return _fail("resume", "give --resume once, or once per URL")
    choices = args.resume * len(args.url) if len(args.resume) == 1 else args.resume

    # Preflight per URL: a failed job is reported and skipped; the rest still open.
    ready = []
    for url, choice in zip(args.url, choices):
        prepared = _preflight(url, choice, args, root)
        if prepared is not None:
            ready.append(prepared)
    if not ready:
        return 2
    if not _chrome_installed():
        return _fail("browser", "Google Chrome not found", CHROME_FIX)
    print("browser: ok Google Chrome present")

    # One headed browser window; one tab per job. `detach` (run) leaves it open.
    detach = getattr(args, "detach", False)
    with _playwright() as playwright:
        window: Dict[str, Any] = {}
        try:
            if detach:
                WINDOW_STATE_PATH.unlink(missing_ok=True)  # never refill a previous run's window
                browser, window = _launch_detached(playwright)
            else:
                browser = playwright.chromium.launch(channel="chrome", headless=args.headless)
        except Exception as exc:
            return _fail("browser", _describe(exc), CHROME_FIX)
        try:
            context = browser.contexts[0] if detach and browser.contexts else browser.new_context()
            status = 0
            tabs = []
            for index, (job_url, job, profile, resume_pdf) in enumerate(ready):
                if index:
                    time.sleep(_OPEN_GAP_SECONDS)
                tabs.append(context.new_page())
                try:
                    if _prefill(tabs[-1], job_url, job, profile, resume_pdf) != 0:
                        status = 2
                except Exception as exc:  # one job's browser error must not drop the rest
                    _fail("prefill", f"{job_url.board_token} job {job_url.job_id}: {_where(exc)}")
                    status = 2
            if detach:
                _save_window(window, ready)
                # Drop the start page Chrome opened with the window; job tabs stay.
                for page in context.pages:
                    if page not in tabs and page.url in _START_PAGES:
                        page.close()
                return status
            if args.headless:
                return status
            input(
                "Review the form and submit it yourself; this tool never submits. "
                "Press Enter to close the browser."
            )
            return status
        finally:
            if not detach:
                browser.close()


def _preflight(url: str, choice: str, args: argparse.Namespace, root: Path) -> Optional[Tuple[Any, Any, Mapping[str, Any], Path]]:
    """Checks that run before any browser launch; None when this job must not open."""
    try:
        job_url = parse_job_url(url)
    except InvalidJobUrlError as exc:
        _fail("url", str(exc))
        return None
    print(f"url: ok {job_url.board_token} job {job_url.job_id}")

    try:
        job = fetch_greenhouse_job(job_url.original_url)
    except Exception as exc:
        _fail("job", _describe(exc))
        return None
    print(f"job: ok {job.payload.get('title')} | {job.payload.get('company_name')}")
    if not str(job.payload.get("company_name") or "").strip():
        _fail("company", "company_missing: no company name; denylist cannot be checked; not opened")
        return None
    try:
        denied = denied_by(job.payload.get("company_name"), _denylist())
    except ValueError as exc:
        _fail("denylist", str(exc))
        return None
    if denied is not None:
        _fail("company", f"{job.payload.get('company_name')!r} is denylisted ({denied}); not opened")
        return None

    try:
        profile = _load_yaml_mapping(_require_file(args.profile, "profile"), "profile")
    except ValueError as exc:
        _fail("profile", str(exc))
        return None
    present = [key for key in _PROFILE_KEYS if _has_value(profile, key)]
    missing = [key for key in _PROFILE_KEYS if key not in present]
    if not present:
        _fail("profile", f"none of {', '.join(_PROFILE_KEYS)} is set")
        return None
    detail = f"; missing {', '.join(missing)}" if missing else ""
    print(f"profile: {'warn' if missing else 'ok'} present {', '.join(present)}{detail}")

    try:
        resume_pdf = _resolve_resume(choice, root)
    except ValueError as exc:
        _fail("resume", str(exc))
        return None
    with resume_pdf.open("rb") as source:
        header = source.read(5)
    size = resume_pdf.stat().st_size
    if size == 0 or header != b"%PDF-":
        _fail("resume", f"{resume_pdf.name} is empty or not a PDF")
        return None
    print(f"resume: ok {resume_pdf.parent.name}/{resume_pdf.name} ({size} bytes)")
    return job_url, job, profile, resume_pdf


def _prefill(page: Any, job_url: JobUrl, job: Any, profile: Mapping[str, Any], resume_pdf: Path) -> int:
    """Open one job in its tab, prefill, read back and record it. 0 ok, 2 failed."""
    page.goto(job_url.original_url)
    if not _same_job(page.url, job_url):
        return _fail("landing", f"browser landed on {page.url}, not the requested job")
    return _fill_form(page, job_url, job, profile, resume_pdf)


def _fill_form(page: Any, job_url: JobUrl, job: Any, profile: Mapping[str, Any], resume_pdf: Path) -> int:
    """Fill the open application form in place (no navigation), read back, record. 0 ok, 2 failed."""
    if page.locator("#first_name").count() == 0:
        return _fail(
            "form",
            f"application form not found (title {page.title()!r}, "
            f"url {page.url}, inputs {page.locator('input').count()})",
        )
    print("form: ok application form present")
    statuses: Dict[str, str] = dict(fill_profile(page, profile))
    statuses["resume"] = upload_resume(page, resume_pdf)
    for name, status in statuses.items():
        # Location/country/state "missing" only means the profile step found no control
        # under its label; the bank or page fill below reports the real result for it.
        if status == "missing" and name in _LOCATION_KEYS:
            continue
        print(f"{name}: {status}")
    bank = _answer_layers(job.job_url)
    free = _free_answers()
    planned, unknown = _plan(custom_questions(job.payload), bank, free, profile)
    bank_status = fill_answers(page, planned)
    # Live scan after fills: anything not handled above (API omits some DOM questions).
    handled = {"first_name", "last_name", "email", "phone", "candidate-location", "resume"}
    handled |= {item.control for item in planned} | {q.control for q, _ in unknown}
    page_unknown = []
    for item in scan_form(page, sorted(handled), with_options=True):
        question = _page_question(item)
        options = " ; ".join(question.options) or "-"
        print(
            f"page {item['id']}: {question.label or '(no label)'} "
            f"[{item['type']}, required {'yes' if item['required'] else 'no'}, "
            f"{'empty' if item['empty'] else 'filled'}] options: {options}"
        )
        if not item["empty"]:
            continue
        page_planned, page_missed = _plan([question], bank, free, profile)
        for key, status in fill_answers(page, page_planned).items():
            print(f"{key}: {status}")
        page_unknown += page_missed
    # EEO race renders only after Hispanic/Latino is answered; retry the misses now.
    late = [item for item in planned if bank_status.get(item.key) == "missing"]
    bank_status.update(fill_answers(page, late))
    for key, status in bank_status.items():
        shown = key if len(key) <= _KEY_WIDTH else key[: _KEY_WIDTH - 3] + "..."
        print(f"{shown}: {status}")
    # A question the live form now holds (filled before or by this fill) is not unanswered.
    live = {item["id"] for item in scan_form(page, [], with_options=False) if not item["empty"]}
    unknown = [(question, note) for question, note in unknown if question.control not in live]
    _write_unknowns(job.job_url, unknown + page_unknown)
    print(
        f"unanswered: {len(unknown) + len(page_unknown)} "
        "(see data/unknowns.md; run inspect to refresh)"
    )
    required_empty = _required_empty(page)
    print(f"required-empty: {len(required_empty)}")
    for item in required_empty[:20]:
        print(item["label"] or f"(no label: {item['id']})")
    _record_application(
        str(job.payload.get("company_name") or ""),
        str(job.payload.get("title") or ""),
        f"https://job-boards.greenhouse.io/{job_url.board_token}/jobs/{job_url.job_id}",
        f"{resume_pdf.parent.name}/{resume_pdf.name}",
        len(required_empty),
    )
    print(f"recorded: {APPLICATIONS_PATH}")
    return 0


def _required_empty(page: Any) -> list:
    # Required EEO fields count like any other: a required one with a decline filled is not empty;
    # one with no decline option stays empty and counts (DO 2026-12-02). Optional ones never count.
    return [
        item for item in scan_form(page, [], with_options=False)
        if item["required"] and item["empty"]
    ]


def _refill(args: argparse.Namespace) -> int:
    """Fill the window `run` left open: current answer layers, empty fields only, no submit.

    Attaches over CDP to the recorded port and fills each job's existing tab in place
    (no navigation). Tabs the owner closed are skipped. Disconnects without closing Chrome.
    """
    try:
        state = json.loads(WINDOW_STATE_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return _fail("refill", f"no review window recorded ({WINDOW_STATE_PATH.name} missing)",
                     "run `run` first, or `open URL --resume FAMILY`")
    except (OSError, ValueError) as exc:
        return _fail("refill", f"state file unreadable: {_describe(exc)}")
    port = state["port"]
    endpoint = f"http://127.0.0.1:{port}"
    profile = _load_yaml_mapping(_require_file(args.profile, "profile"), "profile")
    override = _resolve_resume(args.resume, _resume_root(None)) if args.resume else None
    with _playwright() as playwright:
        try:
            browser = playwright.chromium.connect_over_cdp(endpoint)
            context = browser.contexts[0]
        except Exception:
            return _fail(
                "refill",
                f"review window is gone (no Chrome on port {port}; pid {state.get('pid')})",
                "run `run` again, or `open URL --resume FAMILY`",
            )
        print(f"window: attached port {port} (pid {state.get('pid')})")
        before = len(context.pages)
        status = 0
        totals = {"before": 0, "after": 0, "tabs": 0}
        for tab in state.get("tabs", []):
            label = f"{tab.get('company')} | {tab.get('title')}"
            try:
                job_url = parse_job_url(tab["url"])
            except InvalidJobUrlError:
                print(f"skipped: {label}; recorded url invalid")
                status = 2
                continue
            page = next((p for p in context.pages if _same_job(p.url, job_url)), None)
            if page is None:
                print(f"skipped: {label}; tab closed, not refilled")
                continue
            resume_pdf = override or Path(tab["resume"])
            if not resume_pdf.is_file():
                print(f"skipped: {label}; resume not found: {resume_pdf.name}")
                status = 2
                continue
            try:
                job = fetch_greenhouse_job(job_url.original_url)
            except Exception as exc:
                print(f"skipped: {label}; {_describe(exc)}")
                status = 2
                continue
            print(f"job: {job_url.board_token} job {job_url.job_id} | {label}")
            empty_before = len(_required_empty(page))
            print(f"required-empty before: {empty_before}")
            if _fill_form(page, job_url, job, profile, resume_pdf) != 0:
                status = 2
            empty_after = len(_required_empty(page))
            print(f"required-empty after: {empty_after}")
            totals["before"] += empty_before
            totals["after"] += empty_after
            totals["tabs"] += 1
        print(f"tabs: {before} before, {len(context.pages)} after")
        args.result = totals  # read by `daily` for its end summary
        # No browser.close(): leaving the `with` only disconnects; Chrome stays open.
        return status


def _run(args: argparse.Namespace) -> int:
    """Unattended `run`: search, prefill the matches in a window left open, log one row.

    Inputs: ``--family`` or ``--resume`` (resume PDF, required), ``--location``,
    ``--pages``, ``--limit``, ``--max-read``, ``--profile``.
    Steps: (1) search as `search` does; (2) if there are matches, open them with
    `_open` (headed, detached, prefill only); (3) parse the `_open` output into
    prefilled/mismatch/required/unanswered counts; (4) append one row to data/runs.md
    and print the run as one line.
    Side effects: browser windows and tabs left open for review; data/runs.md
    (skipped when the browser refused before any stage); prefill via `_fill_form`
    also writes data/applications.md and data/unknowns.md. Never submits.
    A login wall stops the run with notes ``login needed`` (no wait for sign-in).
    """
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%MZ")
    resume = args.resume or args.family
    row: Dict[str, Any] = {
        "query": DEFAULT_QUERY, "read": 0, "matched": 0, "shown": 0, "stopped": "-",
        "prefilled": 0, "mismatches": 0, "required": 0, "unanswered": 0, "notes": "ok",
        "tracked": 0,
    }
    code = 0
    refused = False
    stats_rejections: List[Tuple[Any, Tuple[str, ...]]] = []
    stats_reasons: Dict[str, int] = {}
    try:
        if resume is None:
            raise ValueError("give --family or --resume (the resume PDF open attaches)")
        # Step 1: same query rules as `search`: --family gives its keywords, else DEFAULT_QUERY.
        search_args = argparse.Namespace(
            query=None, out=None, family=args.family, resume_root=args.resume_root,
            location=args.location, pages=args.pages, limit=args.limit,
            max_read=args.max_read, login_wait=0.0,
        )
        _, stats = _search(search_args)
        stats_rejections = stats["rejections"]
        stats_reasons = dict(stats["reason_counts"])
        row.update(
            query=stats["query"], read=stats["read"], matched=stats["matched"],
            shown=len(stats["shown"]), stopped=stats["stopped"], tracked=stats["tracked"],
        )
        if stats["shown"]:
            # Step 2: prefill-only open; output is captured so counts can be parsed.
            open_args = argparse.Namespace(
                url=[job.job_url for job, _ in stats["shown"]], resume=[resume],
                resume_root=args.resume_root, headless=False, detach=True, profile=args.profile,
                limit=args.limit,
            )
            captured = io.StringIO()
            errors = io.StringIO()
            with redirect_stdout(captured), redirect_stderr(errors):
                code = _open(open_args)
            out = captured.getvalue()
            print(out, end="")
            print(errors.getvalue(), end="", file=sys.stderr)
            # Step 3: counts come from the printed lines of the open run.
            row["prefilled"] = len(re.findall(r"^recorded: ", out, re.M))
            row["mismatches"] = len(re.findall(r": mismatch$", out, re.M))
            row["required"] = sum(int(n) for n in re.findall(r"^required-empty: (\d+)$", out, re.M))
            row["unanswered"] = sum(int(n) for n in re.findall(r"^unanswered: (\d+)", out, re.M))
            if code:
                failed = re.search(r"^prefill: fail - (.*)$", errors.getvalue(), re.M)
                row["notes"] = f"open failed ({row['shown'] - row['prefilled']} of {row['shown']} not prefilled)" + (
                    f"; {failed.group(1)[:200]}" if failed else "")
            # Refused before any browser stage: nothing opened, so no runs.md row.
            refused = "browser: ok" not in out
        elif row["matched"] == 0:
            row["notes"] = "no matches"
    except Exception as exc:
        code = 2
        if "login needed" in str(exc):
            row["notes"] = "login needed"
            print("login needed: sign in to my.greenhouse.io in the search profile, then rerun",
                  file=sys.stderr)
        else:
            row["notes"] = _where(exc)
            print(f"error: {_where(exc)}", file=sys.stderr)

    args.result = row  # read by `daily` for its end summary
    for job, codes in stats_rejections:
        print(f"reject: {job.board_token}/{job.job_id} | {_clip(str(job.payload.get('title') or ''), 50)}"
              f" | {_clip(_location(job.payload), 30)} | {','.join(codes)}")
    if stats_reasons or row["tracked"]:
        ranked = sorted(stats_reasons.items(), key=lambda item: (-item[1], item[0]))
        print("rejected: " + ", ".join(f"{code} {n}" for code, n in ranked + [("tracked", row["tracked"])]))
    line = (
        f"{stamp} {row['query']}: read {row['read']}, matched {row['matched']}, "
        f"prefilled {row['prefilled']}, mismatches {row['mismatches']}, "
        f"required-empty {row['required']}, unanswered {row['unanswered']}"
        f", stopped {row['stopped']}, {row['tracked']} already tracked"
        + ("" if row["notes"] == "ok" else f"; notes: {row['notes']}")
    )
    # Step 4: one runs.md row per run, unless the browser refused before any stage.
    if not refused:
        cells = [stamp, row["query"], row["read"], row["matched"], row["prefilled"], row["shown"],
                 row["mismatches"], row["required"], row["unanswered"], row["stopped"], row["notes"]]
        if not RUNS_PATH.is_file():
            RUNS_PATH.parent.mkdir(parents=True, exist_ok=True)
            RUNS_PATH.write_text(_RUNS_HEAD + "\n|" + "---|" * 11 + "\n", encoding="utf-8")
        with RUNS_PATH.open("a", encoding="utf-8") as runs:
            runs.write("| " + " | ".join(_cell(str(c)) for c in cells) + " |\n")
    print(f"{line}; {_pending_count()} unknowns need review")
    return code


def _positive_int(text: str) -> int:
    if not text.isdigit() or int(text) < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return int(text)


def _llm_cap(args: argparse.Namespace) -> int:
    """LLM calls allowed this run: --max-calls, else max_llm_calls in config/guardrails.yaml."""
    return args.max_calls if args.max_calls is not None else _guardrails()["max_llm_calls"]


def _family_resume(args: argparse.Namespace) -> str:
    """Sanitized family resume.md (the only background the LLM sees)."""
    return load_resume(_resume_root(args.resume_root) / args.family / "resume.md")


def _llm_check(args: argparse.Namespace) -> int:
    try:
        llm.complete("Reply with the single word: ok", model=args.model, max_tokens=16, timeout=30)
    except llm.LlmError as exc:
        return _fail("llm", str(exc), "export OPENCODE_API_KEY=... in this shell, then rerun")
    print(f"llm: ok ({llm.model_id(args.model)})")
    return 0


def _pending_count() -> int:
    """Queue rows the Decision Owner must review (D-071)."""
    return sum(1 for _, cells in read_rows(UNKNOWNS_PATH) if needs_review(cells))


def _propose(args: argparse.Namespace) -> int:
    model = args.model or _models()["propose"]
    with unknowns_lock(UNKNOWNS_PATH):
        counts = run_propose(
            store_files(), _family_resume(args), model=model, max_calls=_llm_cap(args), job=args.job,
        )
    args.result = counts  # read by `daily` for its end summary
    for line in counts.handled:
        print(line)
    print(
        f"propose: answered {counts.proposed} (D-049 rule {counts.rule}, tailored {counts.tailored}, "
        f"fresh {counts.fresh}); bank covers {counts.bank}; PII left blank {counts.pii}; "
        f"not in options {counts.not_in_options}; "
        f"no answer {counts.no_answer}; refused {counts.refused}; llm calls {counts.calls}, "
        f"over budget {counts.budget_left}"
    )
    if counts.error:
        return _fail("propose", counts.error, "fix the key or endpoint, then rerun; rows already written are kept")
    return 0


def _promote(args: argparse.Namespace) -> int:
    data = json.loads(Path(args.decisions).expanduser().read_text(encoding="utf-8"))
    items = data["items"] if isinstance(data, dict) else data
    try:
        result = promote(items, store_files())
    except PromoteError as exc:
        return _fail("promote", str(exc))
    for entry in result["receipt"]:
        print(f"{entry['id']}: {entry['outcome']}")
    print("counts: " + ", ".join(f"{k} {v}" for k, v in result["counts"].items()))
    print(f"backup: {result['backup'] or 'none (nothing to write)'}")
    return 0


def _review_server(args: argparse.Namespace) -> int:
    return serve_review(store_files(), args.port)


def _window_open() -> bool:
    """True when `run` left a review window whose Chrome debugging port still answers."""
    try:
        port = json.loads(WINDOW_STATE_PATH.read_text(encoding="utf-8"))["port"]
        urllib.request.urlopen(f"http://127.0.0.1:{port}/json/version", timeout=5).close()
        return True
    except Exception:  # no state file, or window closed: refill is skipped, not an error
        return False


def _review_up(port: int = DEFAULT_PORT) -> bool:
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=3).close()
        return True
    except Exception:
        return False


def _review(args: argparse.Namespace) -> int:
    """Start the review server (or reuse one already up) and open the page in the browser."""
    url = f"http://127.0.0.1:{args.port}/"
    if _review_up(args.port):
        webbrowser.open(url)
        print(f"review: already running; opened {url}")
        return 0
    return serve_review(store_files(), args.port, on_ready=webbrowser.open)


def _queue_counts() -> Counter:
    return Counter(cells[_U_STATUS] for _, cells in read_rows(UNKNOWNS_PATH))


def _status(args: argparse.Namespace) -> int:
    """One screen: queue, last runs, review server, key (yes/no), next action."""
    counts = _queue_counts()
    pending = _pending_count()
    queue = ", ".join(f"{name} {n}" for name, n in sorted(counts.items())) or "empty"
    runs = RUNS_PATH.read_text(encoding="utf-8").splitlines()[-3:] if RUNS_PATH.is_file() else []
    key_set = bool(os.environ.get("OPENCODE_API_KEY", "").strip())
    print(f"queue: {sum(counts.values())} rows ({queue}); need review {pending}")
    print("last runs:" + ("" if runs else " none yet"))
    for line in runs:
        print(f"  {line}")
    print(f"review server 127.0.0.1:{DEFAULT_PORT}: {'up' if _review_up() else 'down'}")
    print(f"OPENCODE_API_KEY set: {'yes' if key_set else 'no'}")
    if pending:
        action = f"review {pending} rows: `greenhouse-assistant review`, then Apply"
    elif not key_set:
        action = "export OPENCODE_API_KEY in this shell so propose runs; or run `daily`"
    else:
        action = "queue clear; run `greenhouse-assistant daily` for the next pass"
    print(f"next: {action}")
    return 0


def _daily_step(number: int, name: str, action: Any) -> Optional[int]:
    """Run one daily step; None when it succeeded, else its exit code (chain stops)."""
    print(f"[{number}/3] {name}: start")
    try:
        code = action()
    except Exception as exc:
        code = 2
        print(f"error: {_describe(exc)}", file=sys.stderr)
    if code:
        print(f"[{number}/3] {name}: fail (exit {code}); later steps not run; fix the message above "
              "and rerun `greenhouse-assistant daily`", file=sys.stderr)
        return code
    return None


def _daily(args: argparse.Namespace) -> int:
    """Daily chain: run (prefill) -> propose -> refill -> end summary and review URL.

    Step 1 is `run` with the daily args. Step 2 is the LLM step: it runs only when
    OPENCODE_API_KEY is set in this environment (else skipped with a note; the key is
    never printed). Step 3 refills the window `run` left open, only if it is still open.
    Stops at the first failed step with a non-zero exit. Never submits. The end summary
    reuses the counters each step already reports (no log file).
    """
    family = args.family
    profile = str(_project_config_path("applicant.yaml"))
    run_ns = argparse.Namespace(
        family=family, resume=None, resume_root=None, location="Mountain View, CA", pages=None,
        limit=None, max_read=None, profile=profile,
    )
    llm_ns = argparse.Namespace(family=family, resume_root=None, job=None, model=None, max_calls=None)
    refill_ns = argparse.Namespace(resume=None, profile=profile)
    # (name, status, detail) per step for the end summary; a failed step stops the chain.
    steps: List[Tuple[str, str, str]] = []
    failed = _daily_step(1, "run", lambda: _run(run_ns))
    row: Dict[str, Any] = getattr(run_ns, "result", {})
    steps.append(("run", "failed" if failed else "ok",
                  f"jobs prefilled {row.get('prefilled', 0)} of {row.get('shown', 0)} shown; "
                  f"required-empty {row.get('required', 0)}; unanswered {row.get('unanswered', 0)}"))
    if failed is None:
        print("[1/3] run: ok")
        if os.environ.get("OPENCODE_API_KEY", "").strip():
            failed = _daily_step(2, "propose", lambda: _propose(llm_ns))
            counts = getattr(llm_ns, "result", None)
            conf = counts.confidence if counts else {"high": 0, "med": 0, "low": 0}
            steps.append(("propose", "failed" if failed else "ok",
                          f"answered {counts.proposed if counts else 0} (high {conf['high']}, "
                          f"med {conf['med']}, low {conf['low']}); llm calls {counts.calls if counts else 0}"))
            if failed is None:
                print("[2/3] propose: ok")
        else:
            print("[2/3] propose: skipped (OPENCODE_API_KEY not set in this environment)")
            steps.append(("propose", "skipped", "OPENCODE_API_KEY not set in this environment"))
    if failed is None:
        if _window_open():
            failed = _daily_step(3, "refill", lambda: _refill(refill_ns))
            rf = getattr(refill_ns, "result", {"before": 0, "after": 0, "tabs": 0})
            if rf["tabs"]:
                detail = f"required-empty {rf['before']} -> {rf['after']}" + (
                    " (nothing changed)" if rf["after"] == rf["before"] else "")
            else:
                detail = "no open job tabs refilled"
            steps.append(("refill", "failed" if failed else "ok", detail))
            if failed is None:
                print("[3/3] refill: ok")
        else:
            print("[3/3] refill: skipped (no open review window from run)")
            steps.append(("refill", "skipped", "no open review window from run"))
    done = {name for name, _, _ in steps}
    for name in ("run", "propose", "refill"):
        if name not in done:
            steps.append((name, "not run", "an earlier step failed"))
    pending = _pending_count()
    print("daily summary (never submits):")
    for name, status, detail in steps:
        print(f"  {name}: {status} - {detail}")
    print(f"  open rows needing review: {pending}")
    if failed is not None:
        action = "fix the failed step above, then rerun `greenhouse-assistant daily`"
    elif pending:
        action = f"review {pending} rows: `greenhouse-assistant review`, then Apply"
    else:
        action = "queue clear; nothing to review"
    print(f"  next: {action}")
    if _review_up():
        print(f"  review: http://127.0.0.1:{DEFAULT_PORT}/ (up)")
    else:
        print(f"  review: http://127.0.0.1:{DEFAULT_PORT}/ NOT reachable; start it with "
              "`greenhouse-assistant review-server` (keep it running)")
    return failed or 0


# --- selftest: product self-check on a temp root (never data/ or config/) -------------------

SELFTEST_KEY = "selftest_sample_question"
SELFTEST_JOB = "https://job-boards.greenhouse.io/selftest/jobs/1"
SELFTEST_ANSWER = "selftest answer"
SELFTEST_CONFLICT_KEY = "selftest_conflict_question"
_SELFTEST_RESUME = "Data engineer: batch and streaming pipelines in Python and SQL. Selftest sample only.\n"


@contextmanager
def _redirect(root: Path) -> Iterator[None]:
    """Point every path this module and store.py use at ``root`` for the block (selftest only)."""
    targets = {
        "PROJECT_ROOT": root,
        "ANSWERS_PATH": root / "config" / "answers.md",
        "SHORT_FORM_PATH": root / "config" / "short_form_answers.md",
        "UNKNOWNS_PATH": root / "data" / "unknowns.md",
        "RUN_LOCK_PATH": root / "data" / ".run.lock",
        "WINDOW_STATE_PATH": root / "data" / "review-window.json",
        "APPLICATIONS_PATH": root / "data" / "applications.md",
        "RUNS_PATH": root / "data" / "runs.md",
    }
    saved = {name: globals()[name] for name in targets}
    saved_store_root = store.PROJECT_ROOT
    globals().update(targets)
    store.PROJECT_ROOT = root
    try:
        yield
    finally:
        globals().update(saved)
        store.PROJECT_ROOT = saved_store_root


def _seed_selftest(root: Path) -> None:
    """Sample bank, resume and one open queue row with no answer, all under the temp root."""
    (root / "config").mkdir(parents=True)
    (root / "config" / "answers.md").write_text("| key | answer | you |\n|---|---|---|\n", encoding="utf-8")
    (root / "config" / "short_form_answers.md").write_text("# Short-form answers\n", encoding="utf-8")
    (root / "resume" / "data_engineer").mkdir(parents=True)
    (root / "resume" / "data_engineer" / "resume.md").write_text(_SELFTEST_RESUME, encoding="utf-8")
    (root / "data").mkdir()
    write_rows(UNKNOWNS_PATH, [[
        OPEN, SELFTEST_JOB, "question_1", SELFTEST_KEY, "Selftest sample question?", "text",
        "no", "", "", "api", "",
    ]])


def _quiet(action: Callable[..., int], *args: Any) -> Tuple[int, str]:
    """Run a CLI step with output captured; returns (exit code, captured text)."""
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = action(*args)
    return code, (err.getvalue() + out.getvalue()).strip()


def _post(port: int, items: List[Dict[str, str]], token: str) -> Tuple[int, Dict[str, Any]]:
    origin = f"http://127.0.0.1:{port}"
    request = urllib.request.Request(
        f"{origin}/decisions", data=json.dumps({"items": items}).encode("utf-8"), method="POST",
        headers={"Content-Type": "application/json", "Origin": origin, "X-Review-Token": token},
    )
    try:
        with urllib.request.urlopen(request, timeout=5) as reply:
            return reply.status, json.loads(reply.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read().decode("utf-8") or "{}")


def _selftest_checks(port: int, results: List[Tuple[str, str, str]], key_set: bool) -> None:
    """Run each check in order; a failed check is recorded and the rest still run."""
    state: Dict[str, Any] = {}
    llm_ns = argparse.Namespace(family="data_engineer", resume_root=str(store.PROJECT_ROOT / "resume"),
                                job=None, model=None, max_calls=None)

    def step(action: Callable[..., int], step_args: argparse.Namespace) -> str:
        code, text = _quiet(action, step_args)
        lines = text.splitlines()
        if code:
            raise AssertionError(lines[0] if lines else f"exit {code}")  # first line: "<step>: fail - ..."
        return lines[-1]

    def page_lists_row() -> str:
        page = urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=5).read().decode("utf-8")
        rid = row_id(read_rows(UNKNOWNS_PATH)[0][0])
        if rid not in page or SELFTEST_KEY not in page:
            raise AssertionError(f"{rid} not on the page")
        state["rid"] = rid
        state["token"] = json.loads(re.search(r"const TOKEN = (\".*?\");", page).group(1))
        return f"{rid} listed; token read from the page (not printed)"

    def page_csp_allows_apply() -> str:
        # The browser blocks the page's fetch('/decisions') unless CSP connect-src allows same origin.
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=5) as reply:
            csp = reply.headers.get("Content-Security-Policy", "")
        directives = {d.split()[0]: d.split()[1:] for d in csp.split(";") if d.strip()}
        allowed = directives.get("connect-src", directives.get("default-src", []))
        if "'self'" not in allowed:
            raise AssertionError("CSP connect-src lacks 'self'; the browser would refuse the Apply POST")
        return "CSP connect-src allows same-origin Apply POST"

    def bad_token_refused() -> str:
        bad = [{"id": state["rid"], "key": SELFTEST_KEY, "decision": "change", "answer": SELFTEST_ANSWER}]
        status, data = _post(port, bad, "wrong-token")
        if status != 403 or data.get("ok"):
            raise AssertionError(f"expected 403, got {status}")
        if not any(cells[_U_STATUS] == OPEN for _, cells in read_rows(UNKNOWNS_PATH)):
            raise AssertionError("queue changed by a refused request")
        return "403; queue unchanged"

    def apply_promotes() -> str:
        items = [{"id": state["rid"], "key": SELFTEST_KEY, "decision": "change", "answer": SELFTEST_ANSWER}]
        status, data = _post(port, items, state["token"])
        if status != 200 or not data.get("ok") or data["counts"]["promoted"] != 1:
            raise AssertionError(f"apply returned {status}: {data.get('error', data.get('counts'))}")
        state["decisions"] = data["decisions"]
        return f"promoted 1; saved {data['decisions']}"

    def bank_written() -> str:
        found = find_bank_key(store.files().answers.read_text(encoding="utf-8"), normalize_key(SELFTEST_KEY))
        if found != SELFTEST_ANSWER:
            raise AssertionError("bank row missing or different")
        return "config/answers.md row present"

    def queue_cleared() -> str:
        if any(unescape(cells[_U_KEY]) == SELFTEST_KEY for _, cells in read_rows(UNKNOWNS_PATH)):
            raise AssertionError("queue row still present")
        return "queue row removed"

    def backup_written() -> str:
        backups = store.files().backups
        if not any(p.name.endswith("-promote") and (p / "answers.md").is_file() for p in backups.iterdir()):
            raise AssertionError("no promote backup folder")
        return "backup folder written under data/backups/"

    def re_promote_already() -> str:
        decisions = store.files().review / state["decisions"]
        code, text = _quiet(_promote, argparse.Namespace(decisions=str(decisions)))
        if code or ": already" not in text:
            raise AssertionError(text.splitlines()[-1] if text else f"exit {code}")
        return "re-promote returns already"

    def snapshot() -> Tuple[str, str, List[str]]:
        files_now = store.files()
        backups = sorted(p.name for p in files_now.backups.iterdir()) if files_now.backups.is_dir() else []
        return files_now.answers.read_text(encoding="utf-8"), UNKNOWNS_PATH.read_text(encoding="utf-8"), backups

    def conflict_seeded() -> str:
        # Two open rows, same bank key, different answers (same question on two jobs).
        rows = [
            [OPEN, SELFTEST_JOB, "question_c1", SELFTEST_CONFLICT_KEY, "Selftest conflict question?", "text",
             "no", "", "Alpha answer", "agent", "high - selftest"],
            [OPEN, SELFTEST_JOB, "question_c2", SELFTEST_CONFLICT_KEY, "Selftest conflict question?", "text",
             "no", "", "Beta answer", "agent", "high - selftest"],
        ]
        write_rows(UNKNOWNS_PATH, rows)
        state["conflict_ids"] = [row_id(no) for no, _ in read_rows(UNKNOWNS_PATH)]
        return f"two rows share one key ({', '.join(state['conflict_ids'])})"

    def conflict_refused() -> str:
        ids = state["conflict_ids"]
        before = snapshot()
        items = [{"id": rid, "key": SELFTEST_CONFLICT_KEY, "decision": "confirm", "answer": ""} for rid in ids]
        status, data = _post(port, items, state["token"])
        if status != 422 or data.get("ok") or sorted(data.get("ids", [])) != sorted(ids):
            raise AssertionError(f"expected 422 naming both rows, got {status} {data.get('ids')}")
        if snapshot() != before:
            raise AssertionError("files changed by a refused batch")
        return f"422 names {', '.join(ids)}; bank, queue and backups unchanged"

    def conflict_resolved_applies() -> str:
        # DO resolves in the same page state: one row skipped, the other kept.
        ids = state["conflict_ids"]
        items = [{"id": ids[0], "key": SELFTEST_CONFLICT_KEY, "decision": "confirm", "answer": ""},
                 {"id": ids[1], "key": SELFTEST_CONFLICT_KEY, "decision": "skip", "answer": ""}]
        status, data = _post(port, items, state["token"])
        if status != 200 or not data.get("ok") or data["counts"]["promoted"] != 1:
            raise AssertionError(f"resubmit returned {status}: {data.get('error', data.get('counts'))}")
        found = find_bank_key(store.files().answers.read_text(encoding="utf-8"), normalize_key(SELFTEST_CONFLICT_KEY))
        if found != "Alpha answer":
            raise AssertionError("resolved answer not in the bank")
        return "resubmit with one row skipped: 200, promoted 1, bank has the kept answer"

    def eeo_conditional() -> str:
        # DO 2026-12-02: EEO self-ID is conditional on `required`. In-memory only (no files, no server).
        decline_opts = ("Male", "Female", "I don't wish to answer")
        bank = [{"gender": "I don't wish to answer", "do you have a disability": "I don't wish to answer"}]

        def question(key: str, required: bool, options: Tuple[str, ...]) -> Question:
            return Question("q_eeo", key, key.capitalize(), "select", "multi_value_single_select", required, options)

        gender_opt = question("gender", False, decline_opts)
        gender_req = question("gender", True, decline_opts)
        disability_req = question("do you have a disability", True, ("Yes", "No"))
        planned, unknown = _plan([gender_opt], bank)
        if planned or unknown:
            raise AssertionError("optional EEO question was not skipped")
        planned, unknown = _plan([gender_req], bank)
        if [p.values for p in planned] != [("I don't wish to answer",)] or unknown:
            raise AssertionError("required EEO question did not get the decline option")
        planned, unknown = _plan([disability_req], bank)
        if planned or [note for _, note in unknown] != ["required EEO: no decline option"]:
            raise AssertionError("required EEO without a decline option did not stay unanswered")
        open_row = ["open", "job", "q_eeo", "do you have a disability", "Do you have a disability?", "select",
                    "yes", "Yes ; No", "", "api", "required EEO: no decline option"]
        optional_row = open_row[:6] + ["no"] + open_row[7:]
        if not store.needs_review(open_row) or store.needs_review(optional_row):
            raise AssertionError("open row not created for required EEO, or optional EEO needs review")
        return ("optional skipped; required gets decline; required with no decline -> open row "
                "(needs review); optional never needs review")

    checks = [
        ("eeo conditional", False, eeo_conditional),
        ("llm-check", True, lambda: step(_llm_check, argparse.Namespace(model=llm.DEFAULT_MODEL))),
        ("propose", True, lambda: step(_propose, llm_ns)),
        ("review page lists row", False, page_lists_row),
        ("review page CSP allows Apply", False, page_csp_allows_apply),
        ("bad token refused", False, bad_token_refused),
        ("apply promotes", False, apply_promotes),
        ("bank row written", False, bank_written),
        ("queue row removed", False, queue_cleared),
        ("backup written", False, backup_written),
        ("re-promote already", False, re_promote_already),
        ("conflict rows seeded", False, conflict_seeded),
        ("conflict refused: 422, nothing written", False, conflict_refused),
        ("conflict resolved resubmit applies", False, conflict_resolved_applies),
    ]
    for name, needs_key, action in checks:
        if needs_key and not key_set:
            results.append(("SKIP", name, "OPENCODE_API_KEY not set"))
            continue
        try:
            results.append(("PASS", name, action()))
        except Exception as exc:
            results.append(("FAIL", name, _describe(exc)))


def _selftest(args: argparse.Namespace) -> int:
    """Product self-check on a temp root (seeded sample; data/ and config/ untouched).

    Exit 1 on any FAIL. SKIP = LLM step without OPENCODE_API_KEY (never printed).
    """
    key_set = bool(os.environ.get("OPENCODE_API_KEY", "").strip())
    results: List[Tuple[str, str, str]] = [
        ("PASS" if key_set else "SKIP", "key present",
         "OPENCODE_API_KEY set (value not shown)" if key_set else "OPENCODE_API_KEY not set; LLM checks skipped"),
    ]
    root = Path(tempfile.mkdtemp(prefix="gh-selftest-"))
    try:
        with _redirect(root), redirect_stderr(io.StringIO()):  # server request log is not printed
            _seed_selftest(root)
            server = ReviewServer(0, store_files())  # ephemeral port, 127.0.0.1 only
            threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                _selftest_checks(server.port, results, key_set)
            finally:
                server.shutdown()
                server.server_close()
    finally:
        shutil.rmtree(root, ignore_errors=True)
    for status, name, detail in results:
        print(f"{status:<4}  {name}: {detail[:160]}")
    counts = Counter(status for status, _, _ in results)
    print(f"selftest: {counts['PASS']} pass, {counts['FAIL']} fail, {counts['SKIP']} skip; "
          f"{'FAIL' if counts['FAIL'] else 'PASS'}")
    return 1 if counts["FAIL"] else 0


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="greenhouse-assistant")
    commands = parser.add_subparsers(dest="command", required=True)

    inspect_parser = commands.add_parser(
        "inspect", help="inspect one public Greenhouse job"
    )
    inspect_parser.add_argument("url")

    discover_parser = commands.add_parser(
        "discover",
        help="list all open jobs on a seed Greenhouse board as a markdown table",
        description=(
            "Search only by default: lists every open job on the seed's board. "
            "--filter additionally applies config/criteria.yaml, config/context_rules.yaml, "
            "and config/denylist.md, adds a Fit column, and keeps at most --limit matches."
        ),
    )
    discover_parser.add_argument("url", help="supported hosted Greenhouse seed job URL")
    discover_parser.add_argument(
        "--filter",
        action="store_true",
        help="apply fit criteria and config/denylist.md after the search; keep only matches",
    )
    discover_parser.add_argument(
        "--limit",
        type=_positive_int,
        metavar="N",
        help="with --filter, keep at most N matches (default: max_prefill in config/guardrails.yaml)",
    )
    discover_parser.add_argument(
        "--max-read",
        type=_positive_int,
        metavar="N",
        help="with --filter, read at most N postings (default: max_read in config/guardrails.yaml)",
    )
    discover_parser.add_argument(
        "--out",
        metavar="PATH",
        help="also write the table to this markdown file (e.g. data/discover-{board}.md)",
    )

    search_parser = commands.add_parser(
        "search",
        help="search logged-in my.greenhouse.io; keep fit matches",
        description=(
            "Read-only search through your own logged-in my.greenhouse.io session "
            "(persistent Chrome profile ~/.config/greenhouse-assistant/chrome-profile; "
            "if signed out, log in in the open window). Keeps rows on job-boards URLs, "
            "applies fit criteria (location from config/criteria.yaml), drops denylisted companies. "
            "Never applies or submits."
        ),
    )
    search_parser.add_argument(
        "--query",
        help=f"search keywords (overrides --family; default '{DEFAULT_QUERY}')",
    )
    search_parser.add_argument(
        "--family",
        metavar="NAME",
        help=(
            "resume role-family dir (e.g. data_platform); its keywords come from "
            "config/role_families.md; 'list' prints the families"
        ),
    )
    search_parser.add_argument(
        "--resume-root",
        metavar="PATH",
        help=f"resume PDF root for --family (default: $RESUME_ROOT or {DEFAULT_RESUME_ROOT})",
    )
    search_parser.add_argument(
        "--location",
        default="Mountain View, CA",
        help="only 'Mountain View, CA' for now: sent as the server location filter (fit decides locations)",
    )
    search_parser.add_argument(
        "--pages",
        type=_positive_int,
        metavar="N",
        help="search result pages to read (default: max_pages in config/guardrails.yaml; 3 s apart)",
    )
    search_parser.add_argument(
        "--limit",
        type=_positive_int,
        metavar="N",
        help="keep at most N matches (default: max_prefill in config/guardrails.yaml)",
    )
    search_parser.add_argument(
        "--max-read",
        type=_positive_int,
        metavar="N",
        help="read at most N postings for fit (default: max_read in config/guardrails.yaml)",
    )
    search_parser.add_argument(
        "--out", metavar="PATH", help="also write the table to this markdown file"
    )

    open_parser = commands.add_parser(
        "open",
        help="open one job in headed Google Chrome and prefill profile fields",
        description=(
            "Prefills first/last name, email, phone, city, and the resume PDF. "
            "Other fields are left for you. Never submits."
        ),
    )
    open_parser.add_argument(
        "url", nargs="+", help="one or more supported hosted Greenhouse job URLs (one tab each)"
    )
    open_parser.add_argument(
        "--resume",
        required=True,
        action="append",
        help=(
            "resume to attach: 'list' (print choices and exit), a role-family "
            "directory (e.g. data_platform), a PDF filename substring "
            "(e.g. Software_Engineer_II), or a .pdf path. Repeat once per URL "
            "(in order) to pick a different resume per job; once applies to all"
        ),
    )
    open_parser.add_argument(
        "--resume-root",
        metavar="PATH",
        help=f"resume PDF root (default: $RESUME_ROOT or {DEFAULT_RESUME_ROOT})",
    )
    open_parser.add_argument(
        "--headless",
        action="store_true",
        help="run Chrome headless and exit after the report (no Enter wait)",
    )
    open_parser.add_argument(
        "--profile",
        default=str(_project_config_path("applicant.yaml")),
        help="private applicant profile (defaults to config/applicant.yaml)",
    )

    run_parser = commands.add_parser(
        "run",
        help="unattended: search, prefill matches in a window left open for review (never submits)",
        description=(
            "Search (as `search`), then open the matches in a headed Chrome window with "
            "prefill only. Exits without waiting; the window and one tab per match stay open "
            "for review. Never submits. Appends one row to data/runs.md and prints it. "
            "If sign-in is needed, stops with notes 'login needed' (exit 2)."
        ),
    )
    run_parser.add_argument("--family", metavar="NAME", help="role-family dir (see search --family list)")
    run_parser.add_argument(
        "--resume", metavar="NAME",
        help="resume to attach (family, filename substring or .pdf); default: --family",
    )
    run_parser.add_argument("--resume-root", metavar="PATH", help=f"resume PDF root (default: $RESUME_ROOT or {DEFAULT_RESUME_ROOT})")
    run_parser.add_argument("--location", default="Mountain View, CA", help="only 'Mountain View, CA' for now")
    run_parser.add_argument("--pages", type=_positive_int, metavar="N", help="search pages (default: max_pages)")
    run_parser.add_argument("--limit", type=_positive_int, metavar="N", help="max matches to open (default: max_prefill)")
    run_parser.add_argument("--max-read", type=_positive_int, metavar="N", help="max postings read (default: max_read)")
    run_parser.add_argument(
        "--profile", default=str(_project_config_path("applicant.yaml")),
        help="private applicant profile (defaults to config/applicant.yaml)",
    )

    refill_parser = commands.add_parser(
        "refill",
        help="fill the window left open by `run` with current answers (never submits)",
        description=(
            "Attach to the Chrome window recorded by the last `run` (data/review-window.json) "
            "and fill each job's tab in place: current bank and confirmed answers, empty fields "
            "only (typed values are kept). Never submits; leaves the window open."
        ),
    )
    refill_parser.add_argument(
        "--resume", metavar="CHOICE",
        help="resume for every tab (family, filename substring or .pdf); default: each job's own",
    )
    refill_parser.add_argument(
        "--profile", default=str(_project_config_path("applicant.yaml")),
        help="private applicant profile (defaults to config/applicant.yaml)",
    )

    daily_parser = commands.add_parser(
        "daily",
        help="daily chain: run, propose (if key set), refill (if window open), review URL (never submits)",
        description=(
            "Runs `run` (prefill), then `propose` "
            "only when OPENCODE_API_KEY is set (else skipped), then `refill` only when the window "
            "from `run` is still open. Prints a status line per step, one line per propose answer, an end summary and the review URL. Stops at "
            "the first failed step (exit 2). Opens live Greenhouse windows; never submits."
        ),
    )
    daily_parser.add_argument(
        "--family", default="data_engineer", metavar="NAME",
        help="role-family dir for run and the LLM step (default: data_engineer)",
    )

    commands.add_parser(
        "llm-check", help="one tiny LLM call; prints ok or the error (never the key)",
    ).add_argument("--model", default=llm.DEFAULT_MODEL)

    llm_parser = commands.add_parser(
        "propose", help="LLM answers for open queue rows with no answer (confidence high|med|low)",
    )
    llm_parser.add_argument("--family", required=True, metavar="NAME",
                            help="role-family dir; its resume.md is the only background")
    llm_parser.add_argument("--resume-root", metavar="PATH",
                            help=f"resume root (default: $RESUME_ROOT or {DEFAULT_RESUME_ROOT})")
    llm_parser.add_argument("--job", metavar="URL", help="only rows for this job URL")
    llm_parser.add_argument("--model", metavar="ID",
                            help="model for this run (default: models.propose in config/guardrails.yaml)")
    llm_parser.add_argument("--max-calls", type=_positive_int, metavar="N",
                            help="LLM calls this run (default: max_llm_calls in guardrails.yaml)")

    promote_parser = commands.add_parser(
        "promote", help="write review decisions JSON to config and the queue (backup, count check)",
    )
    promote_parser.add_argument("decisions", metavar="DECISIONS.json")

    server_parser = commands.add_parser(
        "review-server", help="persistent local review page for the queue (127.0.0.1 only)",
    )
    server_parser.add_argument("--port", type=_positive_int, default=DEFAULT_PORT, metavar="N")
    review_parser = commands.add_parser(
        "review", help="start the review page and open it in the browser (127.0.0.1 only)",
    )
    review_parser.add_argument("--port", type=_positive_int, default=DEFAULT_PORT, metavar="N")
    commands.add_parser(
        "status", help="one screen: queue counts, last runs, review server, key set (yes/no), next step",
    )
    commands.add_parser(
        "selftest", help="self-check on a temp copy: PASS/FAIL/SKIP per check; never touches data/ or config/",
        description=(
            "Builds a temp root with one sample row, then runs llm-check and propose "
            "(skipped without OPENCODE_API_KEY), starts the review server on an ephemeral port, "
            "applies a decision with the page token, and checks promotion, backup, re-promote and "
            "a refused bad token. Exit 1 on any FAIL. Never submits."
        ),
    )
    return parser


def _acquire_run_lock() -> Optional[Any]:
    """Non-blocking exclusive flock on RUN_LOCK_PATH; the open handle holds it. None when held."""
    RUN_LOCK_PATH.parent.mkdir(parents=True, exist_ok=True)
    handle = RUN_LOCK_PATH.open("a")
    try:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        handle.close()
        return None
    return handle


def main(argv: Optional[list] = None) -> int:
    args = _build_parser().parse_args(argv)
    # Held in a local for the whole dispatch (daily's inner steps run here, never re-acquire).
    run_lock = None
    if args.command in _RUN_LOCKED_COMMANDS:
        run_lock = _acquire_run_lock()
        if run_lock is None:
            print("another run is active (data/.run.lock); exiting", file=sys.stderr)
            return 3
    try:
        if args.command == "inspect":
            print(json.dumps(_inspect(args.url), ensure_ascii=False, sort_keys=True))
        elif args.command == "discover":
            print(_discover(args), end="")
        elif args.command == "search":
            print(_search(args)[0], end="")
        elif args.command == "run":
            return _run(args)
        elif args.command == "refill":
            return _refill(args)
        elif args.command == "daily":
            return _daily(args)
        elif args.command == "llm-check":
            return _llm_check(args)
        elif args.command == "propose":
            return _propose(args)
        elif args.command == "promote":
            return _promote(args)
        elif args.command == "review-server":
            return _review_server(args)
        elif args.command == "review":
            return _review(args)
        elif args.command == "status":
            return _status(args)
        elif args.command == "selftest":
            return _selftest(args)
        else:
            return _open(args)
        return 0
    except Exception as exc:
        print(f"error: {_describe(exc)}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
