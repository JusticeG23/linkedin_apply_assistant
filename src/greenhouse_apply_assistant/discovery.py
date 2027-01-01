"""One-board, read-only Greenhouse job search and optional fit filter.

``search_board`` lists open jobs on the seed's board. ``filter_board`` applies
the fit evaluator to a search result. Neither submits anything.
"""

import re
from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .client import (
    FetchError,
    GreenhouseJob,
    InvalidResponseError,
    fetch_greenhouse_board_jobs,
    fetch_greenhouse_job,
    parse_job_url,
)
from .denylist import denied_by
from .fit import FitResult, evaluate_greenhouse_fit


class DiscoveryError(ValueError):
    """Safe, fixed-code discovery failure."""

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


@dataclass(frozen=True)
class SearchResult:
    board_token: str
    company: Optional[str]
    candidates: Tuple[GreenhouseJob, ...]
    total: int
    prospects: int
    unclassified: int


@dataclass(frozen=True)
class FilterResult:
    matches: Tuple[Tuple[GreenhouseJob, str], ...]
    rejected: int
    rejection_reason_counts: Dict[str, int]
    # "read" = postings given a fit evaluation (detail fetch when needed).
    read: int = 0
    # Why reading stopped: exhausted, max_read, or max_prefill (GRD-3).
    stopped: str = "exhausted"
    # Per read posting that did not match: (job, reason codes). For `run` output only.
    rejections: Tuple[Tuple[GreenhouseJob, Tuple[str, ...]], ...] = ()


def _positive_job_id(value: Any) -> Optional[int]:
    if isinstance(value, bool) or not isinstance(value, (int, str)):
        return None
    if isinstance(value, str):
        if not value.isascii() or not value.isdigit():
            return None
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        return None
    return parsed if parsed > 0 else None


def _valid_internal_job_id(value: Any) -> bool:
    """Accept non-empty opaque IDs; Greenhouse does not document a numeric type."""
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return value > 0
    return isinstance(value, str) and bool(value.strip())


def _nonempty_text(value: Any) -> Optional[str]:
    return value.strip() if isinstance(value, str) and value.strip() else None


def _company_rejection_active(criteria: Mapping[str, Any]) -> bool:
    company = criteria.get("company")
    company_exclusions = company.get("exclude", ()) if isinstance(company, Mapping) else ()
    legacy_rejections = criteria.get("reject_role_terms", ())
    return bool(company_exclusions) or bool(legacy_rejections)


def search_board(seed_url: str) -> SearchResult:
    """Validate the seed, then list every open, non-prospect job on its board."""
    try:
        seed = parse_job_url(seed_url)
    except Exception as exc:
        raise DiscoveryError("invalid_seed_url") from exc

    try:
        seed_job = fetch_greenhouse_job(seed.original_url)
    except (FetchError, InvalidResponseError, ValueError) as exc:
        raise DiscoveryError("seed_detail_unavailable") from exc
    if seed_job.board_token != seed.board_token or seed_job.job_id != seed.job_id:
        raise DiscoveryError("seed_identity_mismatch")
    seed_company = _nonempty_text(seed_job.payload.get("company_name"))

    try:
        listing = fetch_greenhouse_board_jobs(seed.board_token)
    except Exception as exc:
        raise DiscoveryError("board_listing_unavailable") from exc

    seen_ids = set()
    candidates: List[GreenhouseJob] = []
    prospects = 0
    unclassified = 0
    for raw in listing.jobs:
        job_id = _positive_job_id(raw.get("id"))
        title = _nonempty_text(raw.get("title"))
        try:
            parsed_url = parse_job_url(raw.get("absolute_url"))
        except Exception as exc:
            raise DiscoveryError("invalid_listing_job") from exc
        if (
            job_id is None
            or title is None
            or parsed_url.board_token != seed.board_token
            or parsed_url.job_id != job_id
            or job_id in seen_ids
        ):
            raise DiscoveryError("invalid_listing_job")
        seen_ids.add(job_id)

        # Greenhouse documents null internal_job_id as a prospect post. It is
        # distinct from the public listing id, which is not evidence of a job.
        if "internal_job_id" in raw and raw["internal_job_id"] is None:
            prospects += 1
            continue
        if not _valid_internal_job_id(raw.get("internal_job_id")):
            unclassified += 1
            continue

        location = raw.get("location")
        if isinstance(location, Mapping):
            location = location.get("name")
        payload: Dict[str, Any] = dict(raw)
        payload["title"] = title
        payload["company_name"] = seed_company
        if _nonempty_text(location) is not None:
            payload["location"] = {"name": _nonempty_text(location)}
        candidates.append(
            GreenhouseJob(
                board_token=seed.board_token,
                job_id=job_id,
                job_url=parsed_url.original_url,
                questions=(),
                payload=payload,
            )
        )

    if len(seen_ids) != listing.total:
        # Defensive: the validated list response must stay complete end-to-end.
        raise DiscoveryError("incomplete_board_listing")

    return SearchResult(
        board_token=seed.board_token,
        company=seed_company,
        candidates=tuple(candidates),
        total=listing.total,
        prospects=prospects,
        unclassified=unclassified,
    )


def _evaluate(
    job: GreenhouseJob,
    criteria: Mapping[str, Any],
    context_rules: Mapping[str, Any],
) -> FitResult:
    try:
        return evaluate_greenhouse_fit(job, criteria, context_rules)
    except Exception as exc:
        raise DiscoveryError("invalid_fit_configuration") from exc


def _judge(
    search: SearchResult,
    candidate: GreenhouseJob,
    criteria: Mapping[str, Any],
    rules: Mapping[str, Any],
) -> Tuple[Optional[GreenhouseJob], FitResult]:
    """Evaluate fit, fetching one job detail only when listing content is missing."""
    result = _evaluate(candidate, criteria, rules)
    content = candidate.payload.get("content")
    needs_detail = not isinstance(content, str) or not content.strip()
    needs_detail = needs_detail or any(
        reason.startswith("content_unavailable:") for reason in result.reasons
    )
    if not needs_detail:
        return candidate, result
    try:
        detailed = fetch_greenhouse_job(candidate.job_url)
    except Exception:
        return None, FitResult(False, ("detail_unavailable",))
    if detailed.board_token != search.board_token or detailed.job_id != candidate.job_id:
        return None, FitResult(False, ("detail_unavailable",))
    payload = dict(detailed.payload)
    payload["company_name"] = search.company
    # Search rows carry LinkedIn's listed locations (the search's own location, not the employer's).
    # Use them only to supplement a remote-like or missing board location (e.g. "Remote, US" +
    # "Mountain View, CA"). A concrete board city (e.g. "Houston, TX") is authoritative: a listed
    # Bay Area city must not make it pass (DO 2026-12-01, botauto 5491569008).
    listed = _location_name(candidate.payload)
    primary = _location_name(payload)
    if listed and listed != primary and (not primary or re.search(r"\bremote\b", primary, re.I)):
        payload["location"] = {"name": "; ".join(part for part in (primary, listed) if part)}
    candidate = GreenhouseJob(
        board_token=search.board_token,
        job_id=candidate.job_id,
        job_url=candidate.job_url,
        questions=(),
        payload=payload,
    )
    return candidate, _evaluate(candidate, criteria, rules)


def _location_name(payload: Mapping[str, Any]) -> Optional[str]:
    location = payload.get("location")
    if isinstance(location, Mapping):
        location = location.get("name")
    return _nonempty_text(location)


def _fit_label(result: FitResult) -> str:
    if not result.notes:
        return result.status
    return f"{result.status}: {', '.join(result.notes)}"


def _rejection_codes(result: FitResult) -> Tuple[str, ...]:
    return tuple(
        reason
        for reason in result.reasons
        if not reason.startswith(("criteria_passed:", "criteria_matched:"))
        and reason != "context_rules:passed"
    )


def filter_board(
    search: SearchResult,
    criteria: Mapping[str, Any],
    context_rules: Optional[Mapping[str, Any]] = None,
    denylist: Sequence[str] = (),
    max_read: Optional[int] = None,
    max_matches: Optional[int] = None,
) -> FilterResult:
    """Apply fit criteria to each searched job; return matches and reason counts.

    Stops early once ``max_read`` postings were read or ``max_matches`` matches
    were found (checked before reading the next posting).
    """
    rules = {} if context_rules is None else context_rules
    if not isinstance(criteria, Mapping) or not isinstance(rules, Mapping):
        raise DiscoveryError("invalid_fit_configuration")

    denied = denied_by(search.company, denylist)
    if denied is not None:
        # Whole board belongs to one company: refuse it without fetching details.
        return FilterResult(
            matches=(),
            rejected=len(search.candidates),
            rejection_reason_counts={"company_denylisted": len(search.candidates)},
        )
    if not (search.company or "").strip():
        # Fail closed: no company name means the denylist cannot be checked.
        return FilterResult(
            matches=(),
            rejected=len(search.candidates),
            rejection_reason_counts={"company_missing": len(search.candidates)},
        )

    company_rejection_active = _company_rejection_active(criteria)
    matches: List[Tuple[GreenhouseJob, str]] = []
    reason_counts: Counter[str] = Counter()
    rejected = 0
    read = 0
    stopped = "exhausted"
    rejections: List[Tuple[GreenhouseJob, Tuple[str, ...]]] = []
    for candidate in search.candidates:
        if max_matches is not None and len(matches) >= max_matches:
            stopped = "max_prefill"
            break
        if max_read is not None and read >= max_read:
            stopped = "max_read"
            break
        read += 1
        job, result = _judge(search, candidate, criteria, rules)
        if job is None:
            reasons: Tuple[str, ...] = ("detail_unavailable",)
        elif any(r.startswith("content_unavailable:") for r in result.reasons):
            reasons = _rejection_codes(result)
        elif search.company is None and company_rejection_active:
            reasons = ("seed_company_unavailable",)
        elif not result.passed:
            reasons = _rejection_codes(result)
        else:
            matches.append((job, _fit_label(result)))
            continue
        reason_counts.update(reasons)
        rejections.append((candidate, reasons))
        rejected += 1

    return FilterResult(
        matches=tuple(matches),
        rejected=rejected,
        rejection_reason_counts=dict(sorted(reason_counts.items())),
        read=read,
        stopped=stopped,
        rejections=tuple(rejections),
    )
