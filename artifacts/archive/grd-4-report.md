# GRD-4 independent verification of M4 (2026-11-09)

Disposition (2026-11-09): verdict in TASKS.md GRD-4 (Done); item 1 resolved by D-038; item 2 partly addressed by search.py payload guard, root cause open in TASKS.md GRD-4; item 5 aliases still pending DO review (not promoted). Archived.

Scope: verification only. No code, config, or doc edits. Synthetic harness kept
outside the repo (`$TMPDIR/opencode/grd4_synth.py`). Never submitted. CLI import
worked on first try; no retry needed.

Live side effects: three headless `open` runs on the Verkada job wrote/updated
its row in ignored `data/applications.md` (the product's normal recording). No
browser run for the Anthropic job (refused in preflight).

## Results

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | `config/guardrails.yaml` exists, 50/5/8 | PASS | sha256 `d6b6…4fc2`; `_caps()` returns 50/5/8 |
| 1 | `--max-read`, `--limit`, `--pages` override | PASS | `_caps(limit=2,max_read=10,pages=3)` → 10/2/3 |
| 1 | Code fallback when file missing | PASS | file moved aside: `_guardrails()` and `_caps()` → 50/5/8; file restored, sha256 identical |
| 2 | `search --max-read 10` stops at 10, prints summary | PASS (offline) | patched fetch/filter: `read 10/10 (max_read) … stopped: max_read` |
| 2 | `search --limit 2` stops early | PASS (offline) | `read 2/50 … matched 2, shown 2 (max_prefill 2), stopped: max_prefill` |
| 2 | Default search cap | PASS (offline) | `read 5/50 … (max_prefill 5), stopped: max_prefill` |
| 2 | `discover <verkada seed> --filter --max-read 5` honours cap | PASS (live) | `read 5/5 (max_read), matched 0 … stopped: max_read` |
| 3 | `open` with 6 URLs refused before browser/network, nonzero | PASS | `limit: fail - 6 URLs given; max_prefill is 5`; exit 2; no preflight/fetch line |
| 4 | `discover --filter` on Anthropic refused | PASS | live: `677 rejected … company_denylisted=677`, `read 0/50` |
| 4 | `discover` (plain) on Anthropic refused | FAIL vs spec wording / PASS vs D-025 | plain `discover` lists all 677 Anthropic jobs. D-025 and audit §1 say denylist applies to `discover --filter` only. Decision Owner to confirm |
| 4 | `open` on Anthropic job refused | PASS | live: `'Anthropic' is denylisted (Anthropic); not opened`, exit 2, no browser line |
| 4 | Matcher: Snap Inc., Snapchat match | PASS | matched `Snap Inc.`, `Snapchat` |
| 4 | Matcher: Snap-on, Snap Finance, Apple Bank, Snapdragon Labs, Verkada, Everpure, LinkedIn do not | PASS | all → None |
| 4 | Matcher: Google LLC, Alphabet, Uber Technologies, Meta Platforms, Anthropic PBC, AWS, YouTube match | PASS | → Google, Alphabet, Uber Technologies, Meta Platforms, Anthropic, AWS, YouTube |
| 5 | Blank/None company → `company_missing` in `filter_board` | PASS | real `filter_board` for None, "", "   " → `company_missing: 1` |
| 5 | Search row without `companyName` → `company_missing` | PASS | real `screen_posts` + `filter_board` → `company_missing: 1` |
| 5 | `open` preflight blank company refused | PASS | real `_preflight` with patched fetch, None and "" → refused, `_playwright`/Chrome check not reached |
| 6 | Mixed `open` (Anthropic + Verkada), only denylisted skipped | PASS | headless run: Anthropic `company: fail … denylisted`; only one `browser: ok`, one `form: ok`; Verkada prefilled, `required-empty: 0`, rc 0 |
| 7 | `pytest -q` passes | PASS | 92 passed |
| 7 | grep `src/` for submit click / POST | PASS | no submit selector or POST. `submit` hits are JS filter in fill.py:309 (skips submit inputs), text/comments, and `click()` on form widgets only |

## Failures and open items

1. Plain `discover` on a denylisted board is not refused (see #4 above). Spec
   wording vs D-025 scope mismatch. Needs Decision Owner call. Options: keep
   (D-025 literal), or refuse plain `discover` too (one-line change in `cli.py`
   near the no-filter branch; not done, no code change assigned).
2. Intermittent `error: AttributeError: 'list' object has no attribute 'get'`
   in the first mixed `open` run, after `page hispanic_ethnicity` line, before
   the record step. Not reproduced in three later runs (single Verkada, two
   mixed). Likely from concurrent `fill.py`/`cli.py` edits during that run.
   Unresolved; recheck after the concurrent edits settle.
3. Cosmetic: when `guardrails.yaml` is missing, the 6-URL refusal still cites
   `config/guardrails.yaml`.
4. Not re-run live: `search` cap checks used patched `fetch_search_posts` and
   `filter_board` (cap logic in `cli.py` exercised for real). Live search was
   verified 2026-11-09 per TASKS GRD-3. Not repeated to avoid opening a headed
   logged-in window.
5. Aliases in `config/denylist.md` (Google/Alphabet/YouTube, Meta family, AWS/Twitch,
   Uber family, Microsoft/GitHub) still pending Decision Owner review (audit §Changes).
   Snap-on/Snap Finance/Apple Bank false positives are fixed (D-035).

## Blockers

None. Only open items above need Decision Owner input (item 1) or recheck (item 2).
