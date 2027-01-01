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
_KEY_MIN_SCORE = 90  # bank key vs question label (token_set_ratio)
_KEY_MARGIN = 5  # best fuzzy key must beat the runner-up by this much
_FUZZY_COVER = 0.5  # fuzzy key: shared tokens >= this share of BOTH question and key tokens
_FUZZY_LEN = 1.5  # fuzzy key: at most this many times the question's token count
# Equivalent "no answer / decline" option wordings (normalized).
_DECLINE = frozenset(
    {
        "i don't wish to answer",
        "i do not wish to answer",
        "decline to self identify",
        "decline to self-identify",
        "decline to answer",
        "prefer not to say",
        "prefer not to answer",
        "i choose not to disclose",
    }
)
# Label fragments that never fuzzy-match a bank key (exact match still applies).
_NO_FUZZY = ("address", "zip", "postal", "social security", "ssn", "passport", "government",
             "national id", "tax", "bank", "routing", "account", "card", "payment")
# Live label key -> bank key, for wordings the fuzzy matcher misses (normalized keys).
_ALIASES = {
    "portfolio url (github, tableau, etc": "portfolio website",
    "privacy notice acknowledgement": "personal information policy",
    "linkedin url": "linkedin profile url",
    "do you need, or will you need in the future, any immigration-related support or sponsorship from earnin in order to begin or continue employment with earnin": "will you now or in the future require sponsorship for employment visa status",
    "california consumer privacy act (ccpa": "personal information policy",
    "current company": "who is your current (or most recent) employer",
    "current employer": "who is your current (or most recent) employer",
    "current title": "what is your current (or most recent) title",
    "current job title": "what is your current (or most recent) title",
    # Two-word location labels are never fuzzy (len < 3 gate); map them explicitly.
    "current location": "your location",
    "location": "your location",
    "location (city": "your location",
    "where are you located": "your location",
    "where are you currently located": "your location",
    # EEO wordings (D-061 decline aliases; itD demographic_questions) -> existing decline rows in config/answers.md.
    "are you a veteran or active member of the united states armed forces": "veteran status",
    "veteranstatus": "are you a protected veteran",
    "i identify my ethnicity as": "race",
    "i have a physical disability, or have a history/record of having a disability": "do you have a disability",
    "what is your preferred pronoun": "what are your personal pronouns",
    "how would you describe your gender identity": "gender identity",
    "how would you describe your sexual orientation": "sexual orientation",
    "how would you describe your racial/ethnic background": "racial/ethnic background",
    "do you have a disability or chronic condition (physical, visual, auditory, cognitive, mental, emotional, or other) that substantially limits one or more of your major life activities, including mobility, communication (seeing, hearing, speaking), and learning": "do you have a disability",
    # Fuzzy matches to "country" were refused by the token-coverage gate; map the wording.
    "current country of residence": "country",
    "country of residence": "country",
}
_US_STATES = {
    ab: name
    for ab, name in (
        pair.split(":", 1)
        for pair in (
            "AL:alabama,AK:alaska,AZ:arizona,AR:arkansas,CA:california,CO:colorado,CT:connecticut,"
            "DE:delaware,FL:florida,GA:georgia,HI:hawaii,ID:idaho,IL:illinois,IN:indiana,IA:iowa,"
            "KS:kansas,KY:kentucky,LA:louisiana,ME:maine,MD:maryland,MA:massachusetts,MI:michigan,"
            "MN:minnesota,MS:mississippi,MO:missouri,MT:montana,NE:nebraska,NV:nevada,"
            "NH:new hampshire,NJ:new jersey,NM:new mexico,NY:new york,NC:north carolina,"
            "ND:north dakota,OH:ohio,OK:oklahoma,OR:oregon,PA:pennsylvania,RI:rhode island,"
            "SC:south carolina,SD:south dakota,TN:tennessee,TX:texas,UT:utah,VT:vermont,"
            "VA:virginia,WA:washington,WV:west virginia,WI:wisconsin,WY:wyoming,DC:district of columbia"
        ).split(",")
    )
}
_SHORT_HEADER = re.compile(r"^#{2,4}\s*Q:\s*(.+?)\s*$")
_SHORT_PLACEHOLDER = "Answer"  # unfilled template answer in config/short_form_answers.md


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
    fuzzy: bool = False  # True when the bank key matched fuzzily (not exact/alias); reported ok~bank


def normalize_key(label: str) -> str:
    """Lowercase, collapse whitespace, strip trailing punctuation (e.g. `*`, `:`, `?`)."""
    return " ".join(str(label).split()).lower().rstrip(string.punctuation + " ")


def closest_option(answer: str, options: Sequence[str]) -> Optional[str]:
    """Option label closest to ``answer`` (score >= _MIN_SCORE), else None."""
    if not options:
        return None
    if normalize_key(answer) in _DECLINE:
        for option in options:
            if normalize_key(option) in _DECLINE:
                return option
    if process is not None:
        hit = process.extractOne(answer, list(options), scorer=fuzz.WRatio)
        label, score = (hit[0], hit[1]) if hit else (None, 0)
    else:
        label = max(options, key=lambda o: difflib.SequenceMatcher(None, answer.lower(), o.lower()).ratio())
        score = 100 * difflib.SequenceMatcher(None, answer.lower(), label.lower()).ratio()
    return label if label is not None and score >= _MIN_SCORE else None


def _fuzzy_cover(question: str, bank: str) -> bool:
    """Symmetric token coverage for a fuzzy key (D-027/D-045 safety).

    token_set_ratio scores 100 when one side is a subset of the other, so a generic
    question ("are you willing to relocate") matched a long key carrying office- or
    company-specific words. Require the shared tokens to cover at least _FUZZY_COVER of
    both sides, and cap the key's length relative to the question.
    """
    q = set(re.findall(r"[a-z0-9]+", question.lower()))
    k = set(re.findall(r"[a-z0-9]+", bank.lower()))
    if not q or not k or len(k) > _FUZZY_LEN * len(q):
        return False
    shared = len(q & k)
    return shared >= _FUZZY_COVER * len(q) and shared >= _FUZZY_COVER * len(k)


def bank_key(key: str, layer: Mapping[str, str], strict: bool = False) -> Optional[str]:
    """Layer key for a normalized question label: exact, alias, else one clear fuzzy match.

    Fuzzy: token_set_ratio >= _KEY_MIN_SCORE over keys with a non-empty answer; rank by
    plain ratio. Keys within _KEY_MARGIN of the best must share its answer, else no
    match (fail closed). Labels under 3 words are never fuzzy (``State`` would match
    any longer key containing it). Fuzzy keys also need ``_fuzzy_cover``. ``strict`` uses
    plain ratio instead of token_set, so ``Why do you want to join xAI?`` does not match
    a ``... Figma?`` header. Exact and alias hits are unchanged.
    """
    if layer.get(key):
        return key
    alias = _ALIASES.get(key)
    if alias and layer.get(alias):
        return alias
    if fuzz is None or any(term in key for term in _NO_FUZZY) or len(key.split()) < 3:
        return None
    scorer = fuzz.ratio if strict else fuzz.token_set_ratio
    hits = [k for k in layer if layer[k] and scorer(key, k) >= _KEY_MIN_SCORE and _fuzzy_cover(key, k)]
    ranked = sorted(((fuzz.ratio(key, k), k) for k in hits), reverse=True)
    if not ranked:
        return None
    near = {layer[k] for score, k in ranked if ranked[0][0] - score < _KEY_MARGIN}
    return ranked[0][1] if len(near) == 1 else None


def bank_exact(key: str, layer: Mapping[str, str]) -> Optional[str]:
    """Exact or alias bank key only (no fuzzy): the layer key that answers ``key``, else None."""
    if layer.get(key):
        return key
    alias = _ALIASES.get(key)
    return alias if alias and layer.get(alias) else None


def load_bank(path: Path) -> Dict[str, str]:
    """Return key -> answer. Creates the file with only a header row when absent."""
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(HEADER, encoding="utf-8")
        return {}
    return parse_bank(path.read_text(encoding="utf-8"))


def parse_bank(text: str) -> Dict[str, str]:
    """Key -> answer from config/answers.md text (see ``load_bank``)."""
    bank: Dict[str, str] = {}
    for line in text.splitlines():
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


def load_short_form(path: Path) -> Dict[str, str]:
    """Free-response answers: normalized ``### Q:`` text -> answer (text after ``A:``).

    The answer runs to the next header. The first header for a question wins; the
    unfilled ``Answer`` template is skipped. Used only for text/textarea controls.
    """
    if not path.is_file():
        return {}
    entries: Dict[str, str] = {}
    key: Optional[str] = None
    body: List[str] = []

    def close() -> None:
        if key is None:
            return
        answer = "\n".join(body).strip()
        if answer.startswith("A:"):
            answer = answer[2:].strip()
        if answer and answer != _SHORT_PLACEHOLDER:
            entries.setdefault(key, answer)

    for line in path.read_text(encoding="utf-8").splitlines():
        header = _SHORT_HEADER.match(line)
        if header or line.startswith("#"):
            close()
            key = normalize_key(header.group(1)) if header else None
            body = []
        elif key is not None:
            body.append(line)
    close()
    return entries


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


def _yes_no_option(answer: str, question: Question) -> Optional[str]:
    """Yes/No on a sponsorship question whose options are descriptive -> the one option.

    ``No`` -> the option saying it does not require sponsorship; ``Yes`` -> the one saying
    it requires it. Any other question, or not exactly one such option, gives None.
    """
    if "sponsor" not in question.key or answer.casefold() not in ("yes", "no"):
        return None
    if answer.casefold() == "no":
        hits = [o for o in question.options if re.search(r"not require", o, re.I)]
    else:
        hits = [o for o in question.options
                if re.search(r"\brequires?\b", o, re.I) and not re.search(r"\bnot\b", o, re.I)]
    return hits[0] if len(hits) == 1 else None


_ZIP_KEYS = ("zip code", "postal code", "zip")
# Address questions answered from applicant.yaml (D-050); normalized labels, exact match only.
_STREET_LABELS = frozenset({"address", "street address", "address line 1"})
_MAILING_LABELS = frozenset({
    "mailing address", "home address", "current address", "what is your address",
    "what is your mailing address", "what is your primary mailing address",
})
_POSTAL_LABELS = frozenset({"zip", "zip code", "postal code", "zip/postal code", "zip / postal code"})


def profile_address(question: Question, profile: Mapping[str, Any]) -> Optional[str]:
    """Street, full mailing line, or ZIP from ``applicant.yaml`` (D-050); None when not an address question.

    Full mailing line is ``street, city, state zip``; it is used only when every part is set.
    """
    if question.kind != "text":
        return None
    street, city, state, postal = (str(profile.get(k) or "").strip() for k in
                                   ("street_address", "city", "state", "postal_code"))
    if question.key in _STREET_LABELS:
        return street or None
    if question.key in _MAILING_LABELS:
        return f"{street}, {city}, {state} {postal}" if all((street, city, state, postal)) else None
    if question.key in _POSTAL_LABELS:
        return postal or None
    return None


def city_state_zip(layers: Sequence[Mapping[str, str]]) -> Optional[str]:
    """"City, ST ZIP" from bank ``current city`` + ``region (state/province)`` + a zip key.

    Fails closed (None) unless city, a known US state name, and a zip are all in the
    bank layers. The zip is not PII-blocked here: it is required by the form and only
    composed when the owner has put it in the bank.
    """
    merged: Dict[str, str] = {}
    for layer in layers:  # earlier layers win, as in _plan
        for key, value in layer.items():
            if value and value.strip():
                merged.setdefault(key, value.strip())
    city = merged.get("current city", "")
    region = merged.get("region (state/province", "")
    zip_code = next((merged[k] for k in _ZIP_KEYS if k in merged), "")
    abbrev = next((ab for ab, name in _US_STATES.items() if name == region.casefold()), None)
    if city and abbrev and zip_code:
        return f"{city}, {abbrev} {zip_code}"
    return None


# Hard rule (D-049): the applicant has only ever worked at Amazon (applicant.yaml
# employment.employers_ever_worked). Employment-history questions about one named
# company are answered from this, before any bank layer.
_EMPLOYMENT_HISTORY = re.compile(
    r"^(?:have|are) you (?:ever |previously |currently |formerly )*"
    r"(?:been employed (?:at|by|with)|employed (?:at|by)|worked (?:for|with|at)"
    r"|(?:been )?an? (?:(?:current|former) (?:or (?:current|former) )?)?employee (?:of|at)) "
    r"(?P<company>[^,()?]+?)"
    r"(?:\s*[,(].*|\s+(?:before|previously|in the past|at any point)\b.*|\s+as an? .*)?$"
)
_NOT_A_COMPANY = re.compile(
    r"\b(us|we|our|your|this|any|anyone|someone|one|employer|company|organization|organisation)\b"
)
_DO_EMPLOYER = re.compile(r"\b(amazon|aws)\b")
_NO_OPTION = re.compile(r"^no\b|\bnever\b|\bnot (?:an? )?(?:current |former )?(?:employee|worked)\b")
_YES_OPTION = re.compile(r"^yes\b|^i (?:have|am)\b(?!.*\b(?:never|not|no)\b)")


def employment_history_option(question: Question) -> Optional[str]:
    """Option to pick for an employment-history question about named companies, else None.

    Single-company questions: Amazon/AWS -> Yes; any other company -> No. Several
    companies: all Amazon -> Yes; none Amazon -> No; mixed -> None. Fails closed (None)
    for pronoun/generic targets ("us", "your employer"), other question shapes, text
    fields, and any answer with no single matching option.
    """
    if question.kind not in ("select", "multi") or not question.options:
        return None
    match = _EMPLOYMENT_HISTORY.match(normalize_key(question.label))
    if match is None:
        return None
    company = match.group("company").strip()
    company = re.sub(r"^(?:the|a|an) ", "", company)
    if not re.search(r"[a-z]", company) or _NOT_A_COMPANY.search(company):
        return None
    parts = [p.strip() for p in re.split(r"\s*(?:/|&|,| or | and )\s*", company) if p.strip()]
    flags = {bool(_DO_EMPLOYER.search(p)) for p in parts}
    if len(flags) != 1:
        return None
    answer = "Yes" if flags == {True} else "No"
    if answer == "No":
        exact = [o for o in question.options if o.strip().casefold() == "no"]
        hits = exact or [o for o in question.options if _NO_OPTION.search(o.strip().casefold())]
    else:
        exact = [o for o in question.options if o.strip().casefold() == "yes"]
        hits = exact or [o for o in question.options if _YES_OPTION.search(o.strip().casefold())]
    return hits[0] if len(hits) == 1 else None


# EEO / self-ID questions (DO 2026-12-02, amends DO 2026-12-01): conditional on `required`.
# Not required -> skipped (blank, no queue row, not counted). Required -> the decline option
# (D-061 aliases, bank source) when the page offers one; else left blank and an open row is made.
_IDENTITY = re.compile(
    r"pronoun|gender|sexual orientation|\brace\b|ethnic|disabilit|veteran|transgender", re.I
)


def is_identity(*texts: str) -> bool:
    """True when any label/key is an EEO self-ID question (gender, race/ethnicity, etc.)."""
    return any(_IDENTITY.search(text or "") for text in texts)


def decline_option(options: Sequence[str]) -> Optional[str]:
    """First option worded as a decline / no-answer choice (``_DECLINE``), else None."""
    for option in options:
        if normalize_key(option).replace("\u2019", "'") in _DECLINE:
            return option
    return None


def is_education(key: str) -> bool:
    """Education control (school, degree, discipline): exact option match only, never approximate."""
    return any(word in key for word in ("school", "university", "degree", "discipline"))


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
                label = by_fold.get(part.strip().casefold()) or _yes_no_option(part.strip(), question)
                approx = approx or (label is None and not is_education(question.key))
                values.append(label or part.strip())
            if question.kind == "select" and len(values) != 1:
                unknown.append((question, "answer not in options"))
                continue
            chosen: Tuple[str, ...] = tuple(values)
        else:
            chosen = (answer,)
        answered.append(Planned(question.control, question.key, question.kind, chosen, approx))
    return answered, unknown
