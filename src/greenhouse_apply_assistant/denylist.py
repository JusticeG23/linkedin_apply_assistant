"""Company denylist: never discover-filter or open jobs from these companies.

Entries come from ``config/denylist.md`` (one ``- Company`` per line; an
optional ``(alias)`` in parentheses adds a second name). A company matches
when its normalized name equals an entry, is at least 85 similar (rapidfuzz
ratio), or contains every word of the entry (``Google Cloud`` matches
``Google``). Single-word entries of 5 characters or fewer (``Snap``, ``Apple``)
match by equality or similarity only, so ``Snap-on`` and ``Apple Bank`` pass.
Legal suffixes such as Inc/LLC/Corp are ignored.
"""

import re
from pathlib import Path
from typing import List, Optional, Sequence

from rapidfuzz import fuzz

_MIN_RATIO = 85
_SHORT_WORD = 5  # single-word entries this short are exact/similar only, no word-subset
_SUFFIXES = frozenset(
    {"inc", "llc", "corp", "corporation", "co", "company", "ltd", "limited", "plc", "pbc", "lp", "llp", "gmbh", "the"}
)


def normalize(name: str) -> str:
    """Lowercase, punctuation to spaces, legal suffixes dropped."""
    words = re.sub(r"[^a-z0-9]+", " ", name.lower()).split()
    return " ".join(word for word in words if word not in _SUFFIXES)


def load_denylist(path: Path) -> List[str]:
    """Every name (entries and their aliases) from the denylist markdown file."""
    names: List[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.lstrip().startswith("- "):
            continue
        entry = line.strip()[2:]
        aliases = re.findall(r"\(([^)]*)\)", entry)
        base = re.sub(r"\([^)]*\)", "", entry).strip()
        names += [name.strip() for name in [base, *aliases] if normalize(name)]
    return names


def denied_by(company: Optional[str], names: Sequence[str]) -> Optional[str]:
    """The denylist name ``company`` matches, else None."""
    target = normalize(company or "")
    if not target:
        return None
    target_words = set(target.split())
    for name in names:
        entry = normalize(name)
        if not entry:
            continue
        short = len(entry.split()) == 1 and len(entry) <= _SHORT_WORD
        if (
            target == entry
            or fuzz.ratio(target, entry) >= _MIN_RATIO
            or (not short and set(entry.split()) <= target_words)
        ):
            return name
    return None
