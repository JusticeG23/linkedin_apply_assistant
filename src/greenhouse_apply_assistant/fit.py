"""Deterministic Greenhouse job-fit checks without exposing criterion values."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from html.parser import HTMLParser
import re
from typing import Any, Dict, List, Optional, Tuple

from .context_rules import evaluate_context_rules
from .job_sections import section_text, split_job_sections

from .client import GreenhouseJob


_FIT_FIELDS = ("title", "company", "location")
_CRITERION_KINDS = ("include", "exclude")
_LEGACY_FIT_MAPPINGS = {
    "allowed_locations": ("location", "include"),
    "reject_role_terms": ("title", "exclude"),
}
_SCORE_ONLY_FIELDS = {"preferred_company_terms"}
_CONTENT_FIELDS = {"max_required_yoe", "hard_gap_terms", "target_min_base"}
_DEFAULT_CONTENT_CRITERIA = {"max_required_yoe": 5, "target_min_base": 200000}

# Match legacy money/experience parsing semantics.
_MONEY_SUFFIX_BOUNDARY = r"(?![\dA-Za-z])(?!\.\d)(?!(?:\s*(?:[mM]\b|million|billion)))"
_COMP_RE = re.compile(rf"\$\s*(\d+(?:,\d{{3}})?)([kK])?{_MONEY_SUFFIX_BOUNDARY}")
_COMP_RANGE_RE = re.compile(
    rf"\$\s*(\d+(?:,\d{{3}})?)([kK])?{_MONEY_SUFFIX_BOUNDARY}(?:\s*(?:/yr|/year|a year))?"
    rf"\s*[-–—]\s*\$?\s*(\d+(?:,\d{{3}})?)([kK])?{_MONEY_SUFFIX_BOUNDARY}(?:\s*(?:/yr|/year|a year))?",
    re.I,
)
_YOE_RANGE_RE = re.compile(r"(?<![\d.])(\d{1,2})\s*[-–—]\s*(\d{1,2})\+?\s*(?:years|yrs|year)", re.I)
_YOE_PLUS_RE = re.compile(r"(?<![\d.])(\d{1,2})\s*\+?\s*(?:years|yrs|year)", re.I)


@dataclass(frozen=True)
class AdaptedCriteria:
    """Native checks and recognized legacy criteria projected for Greenhouse."""

    criteria: Mapping[str, Mapping[str, Sequence[str]]]
    unsupported: Tuple[str, ...] = ()
    blocking_unsupported: Tuple[str, ...] = ()
    legacy_criteria: Optional[Mapping[str, Any]] = None


def adapt_criteria(criteria: Mapping[str, Any]) -> AdaptedCriteria:
    """Project existing criteria schema onto safe Greenhouse-supported checks.

    Score-only legacy fields are informational. Easy Apply is inapplicable to
    Greenhouse and is ignored. Unknown active rejection fields fail closed.
    """
    if not isinstance(criteria, Mapping):
        raise TypeError("criteria must be a mapping")

    adapted: Dict[str, Dict[str, List[str]]] = {}
    legacy: Dict[str, Any] = {}
    unsupported: List[str] = []
    blocking: List[str] = []

    for key, value in criteria.items():
        if key in _FIT_FIELDS:
            if not isinstance(value, Mapping):
                raise TypeError(f"criteria for {key!r} must be a mapping")
            unknown_kinds = set(value) - set(_CRITERION_KINDS)
            if unknown_kinds:
                raise ValueError(f"unsupported criteria for {key!r}")
            adapted[key] = {kind: list(value.get(kind, ())) for kind in _CRITERION_KINDS}
            continue

        if key in _LEGACY_FIT_MAPPINGS:
            target, kind = _LEGACY_FIT_MAPPINGS[key]
            terms = _term_sequence(value, str(key))
            adapted.setdefault(target, {"include": [], "exclude": []})[kind].extend(terms)
            if key == "reject_role_terms":
                legacy[str(key)] = terms
            continue

        if key in _CONTENT_FIELDS:
            if _is_inactive(value) and not _zero_is_active_yoe(key, value):
                continue
            _validate_legacy_value(str(key), value)
            legacy[str(key)] = value
            # Keep the pre-existing title/location-only CLI fail-closed until
            # it adopts evaluate_greenhouse_fit; direct evaluator handles it.
            unsupported.append(str(key))
            blocking.append(str(key))
            continue

        if key == "hybrid_allowed_locations":
            if _is_inactive(value):
                continue
            legacy[str(key)] = _term_sequence(value, str(key))
            unsupported.append(str(key))
            blocking.append(str(key))
            continue

        if key == "allowed_role_terms":
            # D-029: title must contain one of these (role gate, not score).
            if not _is_inactive(value):
                legacy[str(key)] = _term_sequence(value, str(key))
            continue

        if key in _SCORE_ONLY_FIELDS:
            if not _is_inactive(value):
                _term_sequence(value, str(key))
                unsupported.append(str(key))
            continue

        if key == "require_easy_apply":
            # Always surface that a configured LinkedIn-only switch was ignored,
            # including false values, without making it a blocker.
            unsupported.append(str(key))
            continue

        if not _is_inactive(value):
            unsupported.append(str(key))
            blocking.append(str(key))

    _validate_criteria(adapted)
    return AdaptedCriteria(
        criteria=adapted,
        unsupported=tuple(sorted(set(unsupported))),
        blocking_unsupported=tuple(sorted(set(blocking))),
        legacy_criteria=legacy,
    )


def _validate_legacy_value(field: str, value: Any) -> None:
    if field == "hard_gap_terms":
        _term_sequence(value, field)
        return
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"criteria field {field!r} must be numeric")
    if value < 0:
        raise ValueError(f"criteria field {field!r} must be non-negative")


def _term_sequence(value: Any, field: str) -> List[str]:
    if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
        raise TypeError(f"criteria field {field!r} must be a sequence of strings")
    if any(not isinstance(term, str) or not term.strip() for term in value):
        raise ValueError(f"criteria field {field!r} must contain non-empty strings")
    return [term.strip() for term in value]


def _is_inactive(value: Any) -> bool:
    if value is None or value is False:
        return True
    if isinstance(value, (str, bytes)):
        return not value
    if isinstance(value, (Sequence, Mapping)):
        return len(value) == 0
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return value == 0
    return False


def _zero_is_active_yoe(field: str, value: Any) -> bool:
    return (
        field == "max_required_yoe"
        and isinstance(value, (int, float))
        and not isinstance(value, bool)
        and value == 0
    )


def _content_criterion_is_active(field: str, value: Any) -> bool:
    return _zero_is_active_yoe(field, value) or not _is_inactive(value)


@dataclass(frozen=True)
class FitResult:
    """Outcome containing only safe reason codes and supported field names."""

    passed: bool
    reasons: Tuple[str, ...]
    notes: Tuple[str, ...] = ()

    @property
    def status(self) -> str:
        if not self.passed:
            return "fail"
        return "pass_with_notes" if self.notes else "pass"


def evaluate_job_fit(
    job: GreenhouseJob,
    criteria: Mapping[str, Mapping[str, Sequence[str]]],
) -> FitResult:
    """Evaluate native title/company/location substring checks.

    Retained for compatibility with the current Greenhouse CLI. Diagnostics
    contain reason codes only; configured terms never appear in output.
    """
    normalized = _validate_criteria(criteria)
    values = _public_values(job)
    reasons: List[str] = []
    failed = False
    for field in _FIT_FIELDS:
        field_criteria = normalized.get(field)
        if not field_criteria:
            continue
        value = values[field]
        includes = field_criteria["include"]
        excludes = field_criteria["exclude"]
        if includes:
            if value is None:
                reasons.append(f"metadata_missing:{field}.include")
                failed = True
            elif not any(term.casefold() in value.casefold() for term in includes):
                reasons.append(f"criteria_unmatched:{field}.include")
                failed = True
            else:
                reasons.append(f"criteria_matched:{field}.include")
        if excludes:
            if value is None:
                reasons.append(f"metadata_unavailable:{field}.exclude")
            elif any(term.casefold() in value.casefold() for term in excludes):
                reasons.append(f"criteria_matched_exclusion:{field}")
                failed = True
    return FitResult(passed=not failed, reasons=tuple(reasons))


def evaluate_greenhouse_fit(
    job: GreenhouseJob,
    criteria: Mapping[str, Any],
    context_rules: Optional[Mapping[str, Any]] = None,
) -> FitResult:
    """Apply safe existing deterministic filters to one Greenhouse posting.

    Uses only public title/company/location and ``payload.content``. Active
    content-dependent checks fail closed when content cannot be normalized.
    No applicant data, board search, network access, queue, or LLM is used.
    """
    adapted = adapt_criteria(criteria)
    values = _public_values(job)
    legacy = dict(adapted.legacy_criteria or {})
    for field, default in _DEFAULT_CONTENT_CRITERIA.items():
        legacy.setdefault(field, default)
    reasons: List[str] = []
    notes: List[str] = []
    failed = False

    # Native location includes are evaluated below because hybrid location
    # allowlists have an additional context condition.
    native_checks = {
        field: value
        for field, value in adapted.criteria.items()
        if field != "location"
    }
    if "location" in adapted.criteria:
        native_checks["location"] = {
            "include": (),
            "exclude": adapted.criteria["location"].get("exclude", ()),
        }
    native_result = evaluate_job_fit(job, native_checks)
    reasons.extend(native_result.reasons)
    failed |= not native_result.passed

    # D-029 role gate: title must contain an allowed role term (normalized substring).
    allowed_roles = legacy.get("allowed_role_terms", ())
    if allowed_roles:
        if values["title"] is None:
            reasons.append("metadata_missing:role.include")
            failed = True
        elif _contains_role_term(values["title"], allowed_roles):
            reasons.append("criteria_matched:role.include")
        else:
            reasons.append("criteria_unmatched:role.include")
            failed = True

    # Legacy role rejection considered both title and company text.
    role_terms = legacy.get("reject_role_terms", ())
    company = values["company"]
    if company is not None and _contains_any(company, role_terms):
        reason = "criteria_matched_exclusion:title"
        if reason not in reasons:
            reasons.append(reason)
        failed = True

    directly_handled_legacy = set(legacy)
    for field in adapted.blocking_unsupported:
        if field in directly_handled_legacy:
            continue
        reasons.append(f"unsupported_active_criteria:{field}")
        failed = True

    content = _content_text(job.payload)
    active_content_fields = [
        field
        for field in _CONTENT_FIELDS
        if field in legacy and _content_criterion_is_active(field, legacy[field])
    ]
    active_context = bool(context_rules)

    # Context checks and legacy hard filters use required/qualification sections
    # where available, falling back to full posting text as legacy did.
    full_text = " ".join(
        value for value in (values["title"], values["company"], values["location"], content) if value
    )
    hard_text = ""
    preferred_text = ""
    responsibilities_text = ""
    if content is not None:
        sections = split_job_sections(content)
        required_text = section_text(sections, {"required"})
        qualifications_text = section_text(sections, {"qualifications"})
        preferred_text = section_text(sections, {"preferred"})
        responsibilities_text = section_text(sections, {"responsibilities"})
        hard_text = " ".join((required_text, qualifications_text)).strip()
        if not hard_text and not (preferred_text or responsibilities_text):
            hard_text = full_text

    if (active_content_fields or active_context) and content is None:
        for field in sorted(active_content_fields):
            reasons.append(f"content_unavailable:{field}")
            failed = True
        if active_context:
            reasons.append("content_unavailable:context_rules")
            failed = True
    elif content is not None:
        hard_yoe = _required_min_yoe(hard_text)
        if "max_required_yoe" in active_content_fields and hard_yoe is not None:
            if hard_yoe > legacy["max_required_yoe"]:
                reasons.append("criteria_rejected:max_required_yoe")
                failed = True
            else:
                reasons.append("criteria_passed:max_required_yoe")

        if "hard_gap_terms" in active_content_fields:
            terms = legacy["hard_gap_terms"]
            if _contains_any(hard_text, terms):
                reasons.append("criteria_rejected:hard_gap_terms")
                failed = True
            else:
                reasons.append("criteria_passed:hard_gap_terms")
            for section_name, section in (
                ("preferred", preferred_text),
                ("responsibilities", responsibilities_text),
            ):
                if section and _contains_any(section, terms):
                    note = f"informational_match:hard_gap_terms:{section_name}"
                    if note not in notes:
                        notes.append(note)

        if "target_min_base" in active_content_fields:
            estimated_base = _estimate_base(content)
            if estimated_base is not None and estimated_base < legacy["target_min_base"]:
                reasons.append("criteria_rejected:target_min_base")
                failed = True
            elif estimated_base is not None:
                reasons.append("criteria_passed:target_min_base")

        if active_context:
            if not _valid_context_rules(context_rules):
                reasons.append("invalid_context_rules")
                failed = True
            else:
                try:
                    matches = evaluate_context_rules(hard_text, context_rules or {})
                except (AttributeError, TypeError, ValueError):
                    reasons.append("invalid_context_rules")
                    failed = True
                else:
                    if any(match.reject for match in matches):
                        reasons.append("context_rules:rejected")
                        failed = True
                    else:
                        reasons.append("context_rules:passed")

    # Location allowlist semantics: direct locations always qualify; hybrid
    # locations qualify only when posting text explicitly supplies hybrid context.
    legacy_locations = legacy.get("hybrid_allowed_locations", ())
    native_location = adapted.criteria.get("location", {})
    configured_allowed = bool(native_location.get("include"))
    if configured_allowed:
        location = values["location"]
        direct = any(term.casefold() in (location or "").casefold() for term in native_location["include"])
        hybrid = bool(legacy_locations) and content is not None and "hybrid" in content.casefold() and any(
            term.casefold() in (location or "").casefold() for term in legacy_locations
        )
        if location is None:
            reasons.append("metadata_missing:location.include")
            failed = True
        elif not direct and not hybrid:
            needs_context = bool(legacy_locations)
            if needs_context and content is None:
                reasons.append("content_unavailable:hybrid_location")
                failed = True
            else:
                reasons.append("criteria_unmatched:location.include")
                failed = True
        else:
            reasons.append("criteria_matched:location.include")

    return FitResult(passed=not failed, reasons=tuple(reasons), notes=tuple(notes))


def _validate_criteria(criteria: Mapping[str, Any]) -> Dict[str, Dict[str, Tuple[str, ...]]]:
    if not isinstance(criteria, Mapping):
        raise TypeError("criteria must be a mapping")
    normalized: Dict[str, Dict[str, Tuple[str, ...]]] = {}
    for field, field_criteria in criteria.items():
        if field not in _FIT_FIELDS:
            raise ValueError(f"unsupported fit field: {field!r}")
        if not isinstance(field_criteria, Mapping):
            raise TypeError(f"criteria for {field!r} must be a mapping")
        unknown_kinds = set(field_criteria) - set(_CRITERION_KINDS)
        if unknown_kinds:
            raise ValueError(f"unsupported criteria for {field!r}")
        normalized[field] = {"include": (), "exclude": ()}
        for kind in _CRITERION_KINDS:
            terms = field_criteria.get(kind, ())
            if isinstance(terms, (str, bytes)) or not isinstance(terms, Sequence):
                raise TypeError(f"{field!r} {kind} terms must be a sequence of strings")
            if any(not isinstance(term, str) or not term.strip() for term in terms):
                raise ValueError(f"{field!r} {kind} terms must be non-empty strings")
            normalized[field][kind] = tuple(term.strip() for term in terms)
    return normalized


def _public_values(job: GreenhouseJob) -> Dict[str, Optional[str]]:
    payload = job.payload if isinstance(job.payload, Mapping) else {}
    title = _nonempty_text(payload.get("title"))
    company = _nonempty_text(payload.get("company_name"))
    if company is None:
        raw_company = payload.get("company")
        company = _nonempty_text(raw_company.get("name")) if isinstance(raw_company, Mapping) else _nonempty_text(raw_company)
    location_value = payload.get("location")
    if isinstance(location_value, Mapping):
        location_value = location_value.get("name")
    location = _nonempty_text(location_value)
    return {"title": title, "company": company, "location": location}


def _nonempty_text(value: Any) -> Optional[str]:
    return value.strip() if isinstance(value, str) and value.strip() else None


class _PlainTextParser(HTMLParser):
    _BLOCKS = {"address", "article", "br", "dd", "div", "dl", "dt", "h1", "h2", "h3", "h4", "li", "ol", "p", "section", "table", "tr"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: List[str] = []
        self.hidden_depth = 0

    def handle_starttag(self, tag: str, attrs: Any) -> None:
        if tag.lower() in {"script", "style", "noscript"}:
            self.hidden_depth += 1
        elif not self.hidden_depth and tag.lower() in self._BLOCKS:
            self.parts.append(" ")

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in {"script", "style", "noscript"} and self.hidden_depth:
            self.hidden_depth -= 1
        elif not self.hidden_depth and tag.lower() in self._BLOCKS:
            self.parts.append(" ")

    def handle_data(self, data: str) -> None:
        if not self.hidden_depth:
            self.parts.append(data)


def _content_text(payload: Any) -> Optional[str]:
    if not isinstance(payload, Mapping):
        return None
    content = payload.get("content")
    if not isinstance(content, str) or not content.strip():
        return None
    try:
        parser = _PlainTextParser()
        parser.feed(content)
        parser.close()
    except (ValueError, AssertionError):
        return None
    text = " ".join("".join(parser.parts).split())
    return text or None


def _contains_any(text: str, terms: Sequence[str]) -> bool:
    folded = text.casefold()
    return any(term.casefold() in folded for term in terms)


def _role_key(text: str) -> str:
    """Casefold; punctuation and '_' become spaces ("Front-End" == "front end")."""
    return " ".join(re.sub(r"[\W_]+", " ", text.casefold()).split())


def _contains_role_term(title: str, terms: Sequence[str]) -> bool:
    folded = _role_key(title)
    return any(_role_key(term) in folded for term in terms if _role_key(term))


def _required_min_yoe(text: str) -> Optional[int]:
    requirements = [int(match.group(1)) for match in _YOE_RANGE_RE.finditer(text)]
    without_ranges = _YOE_RANGE_RE.sub("", text)
    requirements.extend(int(match.group(1)) for match in _YOE_PLUS_RE.finditer(without_ranges))
    return max(requirements) if requirements else None


def _normalize_money(amount: str, suffix: Optional[str]) -> int:
    value = int(amount.replace(",", ""))
    return value * 1000 if suffix else value


def _estimate_base(text: str) -> Optional[int]:
    range_match = _COMP_RANGE_RE.search(text)
    if range_match:
        low = _normalize_money(range_match.group(1), range_match.group(2))
        high = _normalize_money(range_match.group(3), range_match.group(4))
        return int((low + high) / 2)
    match = _COMP_RE.search(text)
    if not match:
        return None
    return _normalize_money(match.group(1), match.group(2))


def _valid_context_rules(rules: Any) -> bool:
    if not isinstance(rules, Mapping):
        return False
    for rule in rules.values():
        if not isinstance(rule, Mapping):
            return False
        for key in ("anchors", "required_context", "soft_context"):
            value = rule.get(key, ())
            if isinstance(value, (str, bytes)) or not isinstance(value, Sequence):
                return False
            if any(not isinstance(item, str) for item in value):
                return False
    return True
