"""`promote`: apply Decision Owner review decisions in code (D-047, D-065; answer-bank.md section 3).

Input: a list of items ``{id, key, decision, answer}`` (``id`` = ``U-<line>`` of the queue row
the review page showed). Decisions:
- ``confirm``: promote the row's answer as shown (any confidence; D-071).
- ``change``: promote ``answer`` (DO's text).
- ``skip`` / ``skip-no-text``: no change; the row stays pending.
- ``drop``: remove the row; nothing promoted.
- Not in the batch: an open row whose key has an exact or alias bank entry is removed as
  ``covered`` (the bank answers it at fill time); a blank EEO self-ID row is removed too.

Route: free response (``text``/``textarea``) with a long or multi-line answer goes to
``config/short_form_answers.md`` (``### Q:`` header = question); everything else goes to
``config/answers.md`` (``key | answer | you``). Same key with a different answer: DO wins,
reported as ``changed``. Same key twice in one batch: identical answers dedupe; different answers
raise ``PromoteError`` with the row IDs (``ids``) and nothing is written.

Safety: validate everything, compute the new file texts in memory, check counts
(answers rows = before + new; short-form headers = before + new; queue rows = before -
removed), back up the three files first, then write. Post-write counts are re-read; on any
mismatch or write error all three files are restored from the backup. Nothing is written on
a validation failure. Re-running an applied decision set is a no-op ("already").
"""

import re
from typing import Any, Dict, List, Mapping, Sequence, Tuple

from .answers import bank_exact, decline_option, is_identity, normalize_key, parse_bank
from .store import (
    OPEN, U_ANSWER, U_KEY, U_LABEL, U_OPTIONS, U_REQUIRED, U_STATUS, U_TYPE, Files, backup, bank_row_count,
    find_bank_key, find_short_form, parse_rows, render_rows, row_id, set_bank, set_short_form,
    short_form_count, unescape, unknowns_lock, write_atomic,
)

DECISIONS = ("confirm", "change", "skip", "skip-no-text", "drop")
_ID = re.compile(r"^U-\d{3}$")
_LONG = 200


class PromoteError(ValueError):
    """Validation or count-check failure. Nothing was written. ``ids`` names the rows to fix, if any."""

    def __init__(self, message: str, ids: Sequence[str] = ()):
        super().__init__(message)
        self.ids = list(ids)


def _route(cells: Sequence[str], answer: str) -> str:
    free = cells[U_TYPE] in ("text", "textarea")
    return "short_form" if free and (len(answer) > _LONG or "\n" in answer or cells[U_TYPE] == "textarea") else "bank"


def promote(items: Sequence[Mapping[str, Any]], files: Files) -> Dict[str, Any]:
    """Apply decisions under the unknowns lock (see ``store.unknowns_lock``)."""
    with unknowns_lock(files.unknowns):
        return _promote(items, files)


def _promote(items: Sequence[Mapping[str, Any]], files: Files) -> Dict[str, Any]:
    """Apply decisions. Returns a receipt with per-ID outcomes (no answer text). Raises PromoteError."""
    seen = set()
    for item in items:
        rid = str(item.get("id", ""))
        decision = str(item.get("decision", ""))
        if not _ID.match(rid) or rid in seen:
            raise PromoteError(f"bad or duplicate id {rid!r}")
        if decision not in DECISIONS:
            raise PromoteError(f"{rid}: unknown decision {decision!r}")
        seen.add(rid)

    texts = {
        "unknowns": files.unknowns.read_text(encoding="utf-8") if files.unknowns.is_file() else "",
        "answers": files.answers.read_text(encoding="utf-8") if files.answers.is_file() else "",
        "short": files.short_form.read_text(encoding="utf-8") if files.short_form.is_file() else "",
    }
    rows = {row_id(no): (no, cells) for no, cells in parse_rows(texts["unknowns"])}
    before = {
        "bank": bank_row_count(texts["answers"]),
        "short": short_form_count(texts["short"]),
        "queue": len(rows),
    }
    removed: set = set()  # file line numbers of queue rows to delete
    receipt: List[Dict[str, str]] = []
    by_key: Dict[str, List[Tuple[str, str, str, str]]] = {}  # key -> [(rid, route, answer, label)]
    pending: List[Tuple[str, str, str, str, str]] = []  # (rid, key, route, answer, label)
    counts: Dict[str, int] = {"promoted": 0, "changed": 0, "already": 0, "dropped": 0,
                              "kept": 0, "new": 0, "covered": 0}

    for item in items:
        rid = str(item["id"])
        decision = str(item["decision"])
        key = normalize_key(str(item.get("key", "")))
        if rid not in rows:
            if decision in ("drop", "skip", "skip-no-text"):  # cleared earlier: nothing to do
                counts["already"] += 1
                receipt.append({"id": rid, "outcome": "already"})
                continue
            if decision in ("confirm", "change"):
                answer = str(item.get("answer", "")).strip()
                if _already(texts, key, decision, answer):
                    counts["already"] += 1
                    receipt.append({"id": rid, "outcome": "already"})
                    continue
            raise PromoteError(f"{rid}: no pending queue row (file changed?); nothing written")
        no, cells = rows[rid]
        if cells[U_STATUS] != OPEN:
            raise PromoteError(f"{rid}: row is {cells[U_STATUS]}, not pending; nothing written")
        if str(item.get("key", "")).strip() != unescape(cells[U_KEY]):
            if decision in ("confirm", "change") and _already(texts, key, decision, str(item.get("answer", "")).strip()):
                counts["already"] += 1  # stale ID after an earlier apply; the key is already in the bank
                receipt.append({"id": rid, "outcome": "already"})
                continue
            raise PromoteError(f"{rid}: key mismatch with the page; nothing written")
        if decision in ("skip", "skip-no-text"):
            counts["kept"] += 1
            receipt.append({"id": rid, "outcome": "kept"})
            continue
        if decision == "drop":
            removed.add(no)
            counts["dropped"] += 1
            receipt.append({"id": rid, "outcome": "dropped"})
            continue
        answer = unescape(cells[U_ANSWER]) if decision == "confirm" else str(item.get("answer", "")).strip()
        if not answer:
            raise PromoteError(f"{rid}: empty answer; nothing written")
        if decision == "confirm" and not unescape(cells[U_ANSWER]):
            raise PromoteError(f"{rid}: confirm needs an answer on the row; nothing written")
        route = _route(cells, answer)
        by_key.setdefault(key, []).append((rid, route, answer, unescape(cells[U_LABEL])))
        pending.append((rid, key, route, answer, unescape(cells[U_LABEL])))
        removed.add(no)

    # One bank key takes one answer per batch. Identical answers (same route) dedupe silently;
    # differing answers fail closed and name every row sharing the key, so the page can
    # highlight them. Nothing is written; the DO changes or skips a row and applies again.
    conflicts = [(key, rows_for) for key, rows_for in by_key.items()
                 if len({(route, answer) for _, route, answer, _ in rows_for}) > 1]
    if conflicts:
        ids = [rid for _, rows_for in conflicts for rid, _, _, _ in rows_for]
        names = "; ".join(
            f"'{_short(key)}' on {', '.join(rid for rid, _, _, _ in rows_for)}" for key, rows_for in conflicts
        )
        raise PromoteError(
            f"conflicting answers for one key in this batch: {names}. Change or skip the highlighted "
            "rows so each key has one answer, then Apply again; nothing written",
            ids,
        )

    answers_text, short_text = texts["answers"], texts["short"]
    for rid, key, route, answer, label in pending:
        if route == "bank":
            answers_text, status = set_bank(answers_text, key, answer)
        else:
            short_text, status = set_short_form(short_text, label, key, answer)
        if status == "same":
            counts["already"] += 1
            outcome = "already"
        else:
            counts["promoted"] += 1
            counts["new" if status == "new" else "changed"] += 1
            outcome = f"promoted to {route}" + (" (changed)" if status == "changed" else "")
        receipt.append({"id": rid, "outcome": outcome})

    # Open rows whose question is now covered by an exact or alias bank key are superseded: the
    # bank fills them at the next open/run/refill, so they leave the queue. EEO self-ID rows (DO 2026-12-02):
    # blank and optional -> removed; blank and required -> removed only when the page's decline option
    # and a bank decline row cover it (the bank fills it); otherwise kept for the owner.
    bank_now = parse_bank(answers_text)
    handled = {rid for rid, *_ in pending} | {str(i["id"]) for i in items}
    for rid, (no, cells) in rows.items():
        if no in removed or rid in handled or cells[U_STATUS] != OPEN:
            continue
        key = normalize_key(unescape(cells[U_KEY]))
        label_text = (unescape(cells[U_KEY]), unescape(cells[U_LABEL]))
        options = [o.strip() for o in unescape(cells[U_OPTIONS]).split(" ; ") if o.strip()]
        if is_identity(*label_text) and not unescape(cells[U_ANSWER]):
            if cells[U_REQUIRED] != "yes":
                outcome = "EEO self-ID skipped; removed"  # blank optional EEO row: never needed
            elif decline_option(options) is not None and bank_exact(key, bank_now) is not None:
                outcome = "covered by bank; removed"  # required, decline option and bank row: filled at fill time
            else:
                continue  # required EEO with no decline option (or no bank row): owner decides
        elif bank_exact(key, bank_now) is not None:
            outcome = "covered by bank; removed"
        else:
            continue
        removed.add(no)
        counts["covered"] += 1
        receipt.append({"id": rid, "outcome": outcome})

    kept_rows = [cells for no, cells in parse_rows(texts["unknowns"]) if no not in removed]
    queue_text = render_rows(kept_rows)
    appended_bank = bank_row_count(answers_text) - before["bank"]
    appended_short = short_form_count(short_text) - before["short"]
    expected = {
        "bank": before["bank"] + appended_bank,
        "short": before["short"] + appended_short,
        "queue": before["queue"] - len(removed),
    }
    if (bank_row_count(answers_text), short_form_count(short_text), len(parse_rows(queue_text))) != (
        expected["bank"], expected["short"], expected["queue"]
    ):
        raise PromoteError("count check failed on the new texts; nothing written")
    changed = answers_text != texts["answers"] or short_text != texts["short"] or queue_text != texts["unknowns"]
    if not changed:
        return {"receipt": receipt, "counts": counts, "backup": None}
    target = backup([files.answers, files.short_form, files.unknowns], files.backups, "promote")
    originals = {files.answers: texts["answers"], files.short_form: texts["short"], files.unknowns: texts["unknowns"]}
    try:
        for path, text in ((files.answers, answers_text), (files.short_form, short_text), (files.unknowns, queue_text)):
            write_atomic(path, text)
        after = {
            "bank": bank_row_count(files.answers.read_text(encoding="utf-8")),
            "short": short_form_count(files.short_form.read_text(encoding="utf-8")),
            "queue": len(parse_rows(files.unknowns.read_text(encoding="utf-8"))),
        }
        if after != expected:
            raise PromoteError("count check failed after write; files restored from backup")
    except Exception as exc:
        for path, text in originals.items():
            if path.parent.is_dir():
                path.write_text(text, encoding="utf-8")
        if isinstance(exc, PromoteError):
            raise
        raise PromoteError(f"write failed ({type(exc).__name__}); files restored from backup") from None
    return {"receipt": receipt, "counts": counts, "backup": str(target)}


def _short(key: str) -> str:
    return key if len(key) <= 60 else key[:57] + "..."


def _already(texts: Mapping[str, str], key: str, decision: str, answer: str) -> bool:
    """Row cleared by an earlier run: True when its answer is already in the bank files."""
    if decision == "confirm":  # the row's answer is gone with the row: key presence is the test
        return find_bank_key(texts["answers"], key) is not None or find_short_form(texts["short"], key) is not None
    return find_bank_key(texts["answers"], key) == answer or find_short_form(texts["short"], key) == answer
