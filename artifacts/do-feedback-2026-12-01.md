# DO feedback 2026-12-01: findings (worker)

Status: active. Coordinator to promote verified conclusions to DECISIONS.md / docs (not done here).

## A. Review page Apply 422 `U-030: conflicting answers for one key`

- Root cause: `promote._promote` raised on the first key with two different answers in one batch (same question on two jobs, e.g. "if you select other, please provide details" rows U-007/U-008/U-009 "Not applicable." vs "N/A. ..."). Only the first row was named; page showed no highlight.
- Edits were never lost on error (page JS does not reload on non-ok); kept and verified.
- Fix:
  - `promote.py`: collect every conflicting key; identical (route, answer) dedupes; differing answers raise `PromoteError` with `ids` = all rows sharing the key. Nothing written.
  - `review.py`: 422 JSON carries `ids`; page marks those rows (`tr.conflict`), scrolls to them, shows the message; edits kept; no reload; conflict marks reset each Apply.
  - `cli.py` selftest: 3 new checks (seed two rows with one key; refused 422 naming both, files/backups unchanged; resubmit with one row skipped -> 200).
- Headless proof (Chrome channel, temp root, ephemeral 127.0.0.1 server): 422 status names U-003, U-004; both highlighted; typed edit on another row kept; `window` marker proves no reload; resubmit with one row Skip -> "Applied", promoted 2 (incl. unrelated row), bank has kept answer, not the dropped one; highlight cleared. Script: /private/var/folders/gg/6m80srtj76321mfpxhh6l8wc0000gn/T/opencode/review_conflict_proof.py (not in repo).
- Restart: pid 43395 runs pre-fix code. Restart needed for highlight and `covered` drop. Restart invalidates its token, so an open page must be reloaded (edits lost) before it can Apply again (403 "token rejected; reload the page"). Without restart the old server still accepts a resolved batch (old code has no identical-answer issue), just without highlights.

## B. EEO / demographic questions: always skipped

> SUPERSEDED by DO 2026-12-02 -> D-072: conditional. Not required = skipped; required = decline option from the bank, else blank + open row. The text below describes the 2026-12-01 state only.

- Before: `propose` skipped identity fields but rows were still created as blank `open` (in review queue); `_plan` filled them from bank decline aliases (`gender`, `sexual orientation`, `racial/ethnic background`, `do you have a disability`, etc. via `_ALIASES`, D-061).
- After (`answers.is_identity`, `_IDENTITY` regex = pronoun|gender|sexual orientation|race|ethnic|disabilit|veteran|transgender):
  - `cli._plan`: skipped before any layer -> no fill, no unknown row.
  - `store.needs_review`: never True -> not on page, not in pending count.
  - `cli._required_empty`: excluded.
  - `propose`: skipped (no LLM, no row, no count).
  - `promote`: blank identity rows removed as `EEO self-ID skipped; removed` on next Apply.
- Bank decline rows and removed `_ALIASES` for these labels: inert, left in `config/answers.md` (DO may delete).
- Required flag: API `required: "no"` for the three demographic rows seen (botauto/zocdoc). Exclusion from required-empty is therefore not hiding a form-required field, as far as API shows. Live DOM required not verified.
- Ambiguity: skip = leave blank. "disabilit" / "veteran" also treated as EEO self-ID (judgement; a non-EEO question containing these words would be skipped too).

## C. Deterministic bank answers

- Added 9 rows to `config/answers.md` (private; backup `data/backups/20261201T234133561322Z-answers-bank-sponsor-hear`), source column `you`:
  - sponsorship exact keys (normalized, from queue) -> `No`; "now or in the future, will you need an employer to sponsor your visa or work permit..." -> `No, I do not need visa sponsorship now or in the future.`
  - hear-about: `how did you hear about this position|role`, `how did you hear about the role`, `where did you hear about this job`, `how did you find out about this job` -> `LinkedIn`.
- Exact keys only, no new fuzzy surface. bank_key changes on current queue: only the 7 sponsorship rows (verified).
- Work-auth "yes" not added (already `are you legally authorized to work in the united states | Yes`). Suggestion only.
- Open rows: promote now removes open rows whose key has exact/alias bank entry (`covered`) on each Apply (`promote.py`). Dry run on temp copy: 16 removed (7 sponsorship + 9 EEO), second run no-op. `propose` does not drop; `open`/`run`/`refill` also drop on re-inspect.

## D. Houston leak (botauto 5491569008)

- Public API: `location.name = "Houston, TX"`, office "Houston Office". Current fit on that payload: rejected (`criteria_unmatched:location.include`).
- Root cause: `discovery._judge` merged LinkedIn's listed location (from the search row, i.e. the search's own location, not the employer's) into the board primary: `"Houston, TX; Mountain View, CA"`, which passes `location.include` (`Mountain View`). Verified: `_judge` with listed "Mountain View, CA" -> passed=False after fix; merged string -> passed=True before fix.
- Fix (`discovery.py`): merge listed location only when board location is missing or remote-like. Added `import re`.
- Tracking: `data/applications.md` line 2026-12-01T13:19 Bot Auto, status `prefilled`. Not in `data/review-window.json` now (window overwritten by later runs); the Chrome tab from 13:19 may still be open (not verified). Open rows in `data/unknowns.md`: U-031 (onsite Houston, open), U-032 (sponsorship, covered -> removed on next Apply), U-033 (if yes visa, open). U-031/U-033 need manual Drop on the page.

## Validation

- `pytest -q`: 92 passed.
- `greenhouse-assistant selftest`: 11 pass, 0 fail, 3 skip (LLM, no key).
- Headless proof above.
- No live Greenhouse run/open/search; only public job GET (read-only).
