"""Three-command Greenhouse assistant: inspect, discover, open.

Nothing here submits an application. ``open`` prefills a fixed profile
whitelist and a resume in a headed browser, then leaves submission to the human.
"""

import argparse
import json
import os
import re
import shutil
import sys
from datetime import datetime
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any, Dict, Optional, Sequence, Tuple

import yaml

from .answers import Question, custom_questions, load_bank, page_question, plan_answers
from .client import InvalidJobUrlError, JobUrl, fetch_greenhouse_job, parse_job_url
from .discovery import filter_board, search_board
from .fill import fill_answers, fill_profile, scan_form, upload_resume


# Resolve from the installed module, not the caller's current directory.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
# Prepared resume PDFs live in role-family subdirectories under this root.
DEFAULT_RESUME_ROOT = Path.home() / "Documents" / "resume" / "role_family_build"
CHROME_FIX = "install Google Chrome from https://www.google.com/chrome"
# Answer bank (user data, git-ignored) and generated list of unbanked questions.
ANSWERS_PATH = PROJECT_ROOT / "config" / "answers.md"
UNKNOWNS_PATH = PROJECT_ROOT / "data" / "unknowns.md"
# Local log of prefilled jobs; the owner edits status to "submitted" by hand.
APPLICATIONS_PATH = PROJECT_ROOT / "data" / "applications.md"
_APPLICATIONS_HEAD = "| date | company | title | url | resume | required-empty | status |"
_KEY_WIDTH = 60
# Profile keys the preflight reports on (values are never printed).
_PROFILE_KEYS = ("first_name", "last_name", "email", "phone", "city")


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


def _require_file(value: str, label: str, suffix: Optional[str] = None) -> Path:
    path = Path(value).expanduser()
    if not path.is_file():
        raise ValueError(f"{label} must be an existing local file")
    if suffix is not None and path.suffix.lower() != suffix:
        raise ValueError(f"{label} must have {suffix} extension")
    return path.resolve()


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


def _unknowns_table(unknown: Sequence[Tuple[Question, str]]) -> str:
    head = ["id", "key", "label", "type", "required", "options", "note", "source"]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for question, note in unknown:
        cells = [
            question.control,
            question.key,
            question.label,
            question.kind or question.api_type,
            "yes" if question.required else "no",
            " ; ".join(question.options),
            note,
            question.source,
        ]
        lines.append("| " + " | ".join(_cell(c) for c in cells) + " |")
    return "\n".join(lines) + "\n"


def _inspect(url: str) -> Dict[str, Any]:
    job = fetch_greenhouse_job(url)
    questions = custom_questions(job.payload)
    answered, unknown = plan_answers(questions, load_bank(ANSWERS_PATH))
    _write_unknowns(unknown)
    print(
        f"unknowns: {UNKNOWNS_PATH} ({len(questions)} questions, "
        f"{len(answered)} answered, {len(unknown)} unknown)",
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


def _write_unknowns(unknown: Sequence[Tuple[Question, str]]) -> None:
    UNKNOWNS_PATH.parent.mkdir(parents=True, exist_ok=True)
    UNKNOWNS_PATH.write_text(_unknowns_table(unknown), encoding="utf-8")


def _cell(value: str) -> str:
    return " ".join(value.split()).replace("|", "\\|")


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
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())][1:-1]
        if len(cells) == 7 and cells[3] == url:
            lines[index] = "| " + " | ".join([fresh[0], *cells[1:4], fresh[4], fresh[5], cells[6]]) + " |"
            break
    else:
        lines.append("| " + " | ".join([*fresh, "prefilled"]) + " |")
    APPLICATIONS_PATH.parent.mkdir(parents=True, exist_ok=True)
    APPLICATIONS_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _table(jobs: Sequence[Any], fits: Optional[Sequence[str]] = None) -> str:
    head = ["#", "Title", "Location", "URL"] + (["Fit"] if fits is not None else [])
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


def _location(payload: Mapping[str, Any]) -> str:
    location = payload.get("location")
    if isinstance(location, Mapping):
        location = location.get("name")
    return location.strip() if isinstance(location, str) else ""


def _discover(args: argparse.Namespace) -> str:
    """Render the same-board search (or filtered) result as a markdown table."""
    search = search_board(args.url)
    if not args.filter:
        table = _table(search.candidates)
        summary = (
            f"{len(search.candidates)} open jobs on board {search.board_token} "
            f"(listing total {search.total}; {search.prospects} prospect and "
            f"{search.unclassified} unclassified excluded)"
        )
    else:
        criteria = _load_yaml_mapping(_project_config_path("criteria.yaml"), "criteria")
        context_path = _project_config_path("context_rules.yaml")
        context_rules = (
            _load_yaml_mapping(context_path, "context rules")
            if context_path.is_file()
            else {}
        )
        result = filter_board(search, criteria, context_rules)
        table = _table([job for job, _ in result.matches], [fit for _, fit in result.matches])
        reasons = ", ".join(
            f"{code}={count}" for code, count in result.rejection_reason_counts.items()
        )
        summary = (
            f"{len(result.matches)} matched, {result.rejected} rejected of "
            f"{len(search.candidates)} open jobs on board {search.board_token}; "
            f"rejection reasons: {reasons or 'none'}"
        )
    text = f"{table}\n\n{summary}\n"
    if args.out:
        out = Path(args.out).expanduser()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
    return text


def _playwright() -> Any:
    # Lazy import keeps inspect/discover free of browser dependencies.
    from playwright.sync_api import sync_playwright

    return sync_playwright()


def _chrome_installed() -> bool:
    """Installed Google Chrome app (macOS) or a Chrome-like binary on PATH."""
    if Path("/Applications/Google Chrome.app").exists():
        return True
    return any(shutil.which(name) for name in ("google-chrome", "chrome", "chromium"))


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


def _fail(name: str, detail: str, fix: Optional[str] = None) -> int:
    print(f"{name}: fail - {detail}", file=sys.stderr)
    if fix:
        print(f"  fix: {fix}", file=sys.stderr)
    return 2


def _open(args: argparse.Namespace) -> int:
    root = Path(args.resume_root or os.environ.get("RESUME_ROOT") or DEFAULT_RESUME_ROOT)
    root = root.expanduser()
    if args.resume == "list":
        print("\n".join(pdf.as_posix() for pdf in _resume_pdfs(root)))
        return 0

    # Preflight: each check runs before the browser launches and fails fast.
    try:
        job_url = parse_job_url(args.url)
    except InvalidJobUrlError as exc:
        return _fail("url", str(exc))
    print(f"url: ok {job_url.board_token} job {job_url.job_id}")

    try:
        job = fetch_greenhouse_job(job_url.original_url)
    except Exception as exc:
        return _fail("job", _describe(exc))
    print(f"job: ok {job.payload.get('title')} | {job.payload.get('company_name')}")

    try:
        profile = _load_yaml_mapping(_require_file(args.profile, "profile"), "profile")
    except ValueError as exc:
        return _fail("profile", str(exc))
    present = [key for key in _PROFILE_KEYS if _has_value(profile, key)]
    missing = [key for key in _PROFILE_KEYS if key not in present]
    if not present:
        return _fail("profile", f"none of {', '.join(_PROFILE_KEYS)} is set")
    detail = f"; missing {', '.join(missing)}" if missing else ""
    print(f"profile: {'warn' if missing else 'ok'} present {', '.join(present)}{detail}")

    try:
        resume_pdf = _resolve_resume(args.resume, root)
    except ValueError as exc:
        return _fail("resume", str(exc))
    with resume_pdf.open("rb") as source:
        header = source.read(5)
    size = resume_pdf.stat().st_size
    if size == 0 or header != b"%PDF-":
        return _fail("resume", f"{resume_pdf.name} is empty or not a PDF")
    print(f"resume: ok {resume_pdf.parent.name}/{resume_pdf.name} ({size} bytes)")

    if not _chrome_installed():
        return _fail("browser", "Google Chrome not found", CHROME_FIX)
    print("browser: ok Google Chrome present")

    with _playwright() as playwright:
        try:
            browser = playwright.chromium.launch(channel="chrome", headless=args.headless)
        except Exception as exc:
            return _fail("browser", _describe(exc), CHROME_FIX)
        try:
            page = browser.new_page()
            page.goto(job_url.original_url)
            if not _same_job(page.url, job_url):
                return _fail("landing", f"browser landed on {page.url}, not the requested job")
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
                print(f"{name}: {status}")
            bank = load_bank(ANSWERS_PATH)
            planned, unknown = plan_answers(custom_questions(job.payload), bank)
            for key, status in fill_answers(page, planned).items():
                shown = key if len(key) <= _KEY_WIDTH else key[: _KEY_WIDTH - 3] + "..."
                print(f"{shown}: {status}")
            # Live scan after fills: anything not handled above (API omits some DOM questions).
            handled = {"first_name", "last_name", "email", "phone", "candidate-location", "resume"}
            handled |= {item.control for item in planned} | {q.control for q, _ in unknown}
            page_unknown = []
            for item in scan_form(page, sorted(handled), with_options=True):
                question = page_question(item)
                options = " ; ".join(question.options) or "-"
                print(
                    f"page {item['id']}: {question.label or '(no label)'} "
                    f"[{item['type']}, required {'yes' if item['required'] else 'no'}, "
                    f"{'empty' if item['empty'] else 'filled'}] options: {options}"
                )
                if not item["empty"]:
                    continue
                page_planned, page_missed = plan_answers([question], bank)
                for key, status in fill_answers(page, page_planned).items():
                    print(f"{key}: {status}")
                page_unknown += page_missed
            _write_unknowns(unknown + page_unknown)
            print(
                f"unanswered: {len(unknown) + len(page_unknown)} "
                "(see data/unknowns.md; run inspect to refresh)"
            )
            required_empty = [
                item for item in scan_form(page, [], with_options=False)
                if item["required"] and item["empty"]
            ]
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
            if args.headless:
                return 0
            input(
                "Review the form and submit it yourself; this tool never submits. "
                "Press Enter to close the browser."
            )
            return 0
        finally:
            browser.close()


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
            "--filter additionally applies config/criteria.yaml and, when present, "
            "config/context_rules.yaml, adding a Fit column."
        ),
    )
    discover_parser.add_argument("url", help="supported hosted Greenhouse seed job URL")
    discover_parser.add_argument(
        "--filter",
        action="store_true",
        help="apply fit criteria after the search; keep only matches",
    )
    discover_parser.add_argument(
        "--out",
        metavar="PATH",
        help="also write the table to this markdown file (e.g. data/discover-{board}.md)",
    )

    open_parser = commands.add_parser(
        "open",
        help="open one job in headed Google Chrome and prefill profile fields",
        description=(
            "Prefills first/last name, email, phone, city, and the resume PDF. "
            "Other fields are left for you. Never submits."
        ),
    )
    open_parser.add_argument("url", help="supported hosted Greenhouse job URL")
    open_parser.add_argument(
        "--resume",
        required=True,
        help=(
            "resume to attach: 'list' (print choices and exit), a role-family "
            "directory (e.g. data_platform), a PDF filename substring "
            "(e.g. Software_Engineer_II), or a .pdf path"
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
    return parser


def main(argv: Optional[list] = None) -> int:
    args = _build_parser().parse_args(argv)
    try:
        if args.command == "inspect":
            print(json.dumps(_inspect(args.url), ensure_ascii=False, sort_keys=True))
        elif args.command == "discover":
            print(_discover(args), end="")
        else:
            return _open(args)
        return 0
    except Exception as exc:
        print(f"error: {_describe(exc)}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
