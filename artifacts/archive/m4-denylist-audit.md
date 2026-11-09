Disposition: open items (fail-open fix, alias review) carried to GRD-4 in TASKS.md; decision in D-035. No further promotion.

# M4 denylist audit (GRD-2) — 2026-11-08

Scope: `denylist.py` (unchanged), `config/denylist.md` (additive aliases), read-only call-site review. No live apply/submit. Browser not used.

## 1. Entry-point enforcement

| Entry point | Path | Denylist check | Status |
|---|---|---|---|
| `discover --filter` | cli.py:286 → discovery.py:236-254 (`filter_board`, check at :247) | yes, whole board refused before detail fetch | covered |
| `discover` (no filter) | cli.py:277-278 | none; lists all candidates | by design per D-025 ("discover --filter" only). Note only |
| `search` | cli.py:364, 375 → discovery.py:247 | yes, per row | covered; `--limit` break (cli.py:370) cannot bypass |
| `open` single URL | cli.py:520-527 (`_preflight`) | yes, before profile/resume/browser | covered |
| `open` multi-URL | cli.py:469-473 (per-URL `_preflight`), only `ready` jobs reach browser (cli.py:489) | yes, per URL | covered |
| `inspect` | cli.py:150-166 | none | read-only, no apply path; D-025 scope is discover/open. Not a gap |

Fail-open gaps (company name missing → denylist silently skipped):
- cli.py:521 — `denied_by(job.payload.get("company_name"), …)`; `denied_by(None)` returns None → `open` proceeds. Greenhouse payloads normally carry `company_name`; unverified live.
- discovery.py:95, 137, 247 — `seed_company` None → `search.company` None → `denied_by` skipped; whole board is then listed/judged.
- search.py:183 — `companyName` missing → `company=None` → row passes denylist (discovery.py:247 path). Also discovery.py:266 `seed_company_unavailable` only fires when company exclusions configured, so denylist-off-by-None is not caught.
- Suggested fix (coordinator decision): when denylist non-empty and company missing, refuse (`company_unknown`) at cli.py:521, discovery.py:247, or search.py:183 as the single cheapest point (filter_board covers search + discover).

## 2. Company-name sources

- `search`: `companyName` from the search payload (search.py:183). Brand-level names, e.g. `Everpure`, `PlayStation Global`.
- `discover` / `open`: board seed job `company_name` (discovery.py:95, 137; cli.py:521). Legal-ish names from job API.
- Same matcher for both; string variance handled only by normalize + alias list.

## 3. Match table (denylist.py matcher, names incl. new aliases)

| Input | Result | Note |
|---|---|---|
| Alphabet | Alphabet (alias, added) | |
| Google LLC / Google Cloud / Google Fiber | Google | word-subset |
| YouTube | YouTube (alias, added) | |
| Waymo | None | not added (DO) |
| Uber Technologies | Uber | |
| Anthropic PBC | Anthropic | suffix dropped |
| Snap Inc. / Snapchat / Snap | Snap Inc. / Snapchat | |
| Meta Platforms | Meta | |
| Facebook / Instagram / WhatsApp | alias (added) | |
| Amazon Web Services | Amazon | word-subset |
| AWS / Twitch | alias (added) | |
| Microsoft Corporation | Microsoft | |
| LinkedIn / GitHub | alias (added) | |
| Instacart | None | not in list; not a peer of listed cos |
| Apple Inc. | Apple | |
| OpenAI, Inc. | OpenAI | |
| Stripes | Stripe | fuzzy, accepted per D-025 |
| Snowflake / Metabase / Applied Intuition / Snapfish / Snapdragon Labs | None | D-025 negatives hold |
| Apple Hospitality | Apple | accepted per D-025 |

Live `search --limit 50`: CLI could not run (cli.py:696 `NameError: DEFAULT_LIMIT`, concurrent edit in progress). Substituted direct `fetch_search_posts` (Software Engineer, Mountain View, 8 pages) + `screen_posts`: 94 posts, 66 hosted kept, 28 not-hosted. Denylist hits among 66 kept rows: **0**. Company names seen: 1 Arc Power, ALTEN Technology USA, Aechelon Technology, Arc Institute, Atomic Machines, BetterHelp, Box, CARIAD Inc., EarnIn, Everpure (6), Glean, Graphcore, IDMe, Juul Labs, Life360, Limiting Factor Group, Micas Networks, Mill, Moloco, Muon Space, Nex, Outset Medical, PlayStation Global, Samsung Semiconductor, SiTime Corporation, SirenOpt, Sitreps, Skild AI, SpaceXSI, Swift Solar, Tapestry, Tensordyne, Vailexa, Verkada (9). None matched.

Seed boards (config/seeds.md): verkada → Verkada (no match); purestorage → Everpure (no match); newrelic → not in live run, name not verified; newrelic not matched by any entry.

`data/search-test-run.md` names (Everpure, PlayStation Global, Verkada): no match.

## 4. False positives (word-subset rule)

- `Snap-on`, `Snap Finance` → match `Snap Inc.` (word `snap` is subset). Likely wrong. Cause: entry base "Snap" is one word.
- `Apple Bank` → match `Apple`. Likely wrong (accepted-style risk, same as Apple Hospitality).
- `Stripe Press` → Stripe (imprint; arguably right).
- `Meta Hospitality`, `Amazon Robotics`, `Uber Freight` → accepted-by-design brands/subsidiaries.
- No match among live-run or seed names.

Fix options (DO decision, not made): make the `Snap` base exact-only, or list `Snap Inc.` without subset, or accept.

## 5. Stripe-style boards (`invalid_listing_job`)

- discovery.py:109-112 parses each listing `absolute_url`; non-hosted domain → `DiscoveryError("invalid_listing_job")` before filter_board, so the whole board is refused before the denylist step.
- Safe: fail-closed, no candidate reaches fit/denylist/open. `open` on such a job URL fails earlier at cli.py:508-511 (`parse_job_url`). Denylist never needs to apply.
- Cheapest fix if wanted: none needed for denylist. Message-only change at discovery.py:112.

## Changes made

- `config/denylist.md`: added subsidiary/brand aliases with M4 audit marker comment (line 8 comment; entries Google (Alphabet) (YouTube); Meta (Facebook) (Instagram) (WhatsApp); Amazon (AWS) (Twitch); Microsoft (LinkedIn) (GitHub)). Multiple parenthesized aliases confirmed working via `load_denylist`. Waymo not added. Pending DO review.
- `src/greenhouse_apply_assistant/denylist.py`: no change.
- No other files touched.

## Validation

- `.venv/bin/python` matcher checks above (output verified).
- `pytest -q` on denylist-related test files: 92 passed (after md edit).
- Live search: direct fetch via `search.py` functions (read-only); CLI blocked (see above).

## Blockers / open

- cli.py:696 `DEFAULT_LIMIT` NameError from concurrent edit; `search` CLI and `--help` broken until fixed.
- Fail-open on missing company (section 1) needs coordinator decision.
- `Snap-on` / `Snap Finance` false positives need DO decision.
- Waymo: DO decision (not added).
- newrelic live company name not checked.
