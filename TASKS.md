# Project Tasks

Last updated: 2026-11-05

Lean pivot per `PLAN.md`. Old task list (52 rows) is superseded; its history is in
the rollback tarball.

## In progress

None.

## Blocked

| ID | Task | Owner | Depends on | Acceptance | Blocker / Next |
| --- | --- | --- | --- | --- | --- |
| CLN-2 | Rename distribution `linkedin-apply-assistant` and repo/dir to a Greenhouse name; reinstall editable | Decision Owner | none | New name chosen; pyproject updated; `pip install -e .`, tests pass. | Awaiting name decision. |
| L5 | Add LinkedIn/website link prefill to `open` | Worker | L4 | Profile key names agreed; fields filled and read back without printing values. | Waiting on L4. |
| L6 | Trim `fit.py` (508) and `discovery.py` (347) toward ~1,000 total lines | Worker | L4 | Behaviour proven by live run; tests updated; only if still wanted after L4. | Waiting on L4; optional. |
| SEC-1 | Decide config git-history cleanup before any publish | Decision Owner | none | Decision recorded; no history rewrite/force-push/publish without approval. | `config/applicant.example.yaml` has populated identifier-like fields; `criteria.yaml` and `searches.yaml` hold salary/location preferences across several revisions. No credentials found. Details: `artifacts/config-history-audit.md`. |
| PUB-1 | Push / open PR | Decision Owner | SEC-1 | Reviewed files only; no private data. | Local commit `bc45412` made; no push/PR instruction. History still holds old populated config values (SEC-1). |

## Ready

| ID | Task | Owner | Depends on | Acceptance |
| --- | --- | --- | --- | --- |
| L4 | Live `open` run on a chosen Verkada job (headed, prefill, stop before submit) | Decision Owner + Coordinator | none | Fields prefilled and status printed; no submit. Ready for Decision Owner to run `open https://my.greenhouse.io/jobs/verkada/5215882007 --resume data_platform` in own terminal (waits for Enter). Watch for any `mismatch` and the stderr length line. |
| ANS-2 | Confirm 3 proposed decline defaults and supply a website value (optional); run `open` for Verkada and report statuses | Decision Owner | none | Statuses reported; any wrong answer fixed in `config/answers.md`. |
| FRM-1 | Test a board with radio / checkbox / multi-select questions (Decision Owner to share); make `open` fill them | Worker | Decision Owner test case | Those control types fill and read back. |
| SUB-1 | Future: handle Greenhouse email security code after a submit click (code sent to Decision Owner email; Gmail via `one` skill) | Decision Owner | explicit approval to automate submit | Not started. Today the Decision Owner submits and enters the code. Automating needs a new decision (overrides the never-submit rule) and email access approval. |
| R1 | Decide whether role terms should gate `--filter` (53 matches include sales, legal, marketing). Parked while filter is loosened for pipeline testing. | Decision Owner | none | Decision recorded; criteria edited only by Decision Owner choice. |

## Done

| ID | Outcome |
| --- | --- |
| L0 | Rollback tarball created outside repo (see `PLAN.md`); 1,952 entries, verified. |
| L1 | Docs rewritten to lean target; DEVLOG and GREENHOUSE_POC archived; decisions D-016–D-018 recorded. |
| L2 | Lean CLI built: `discover`, `inspect`, `open`; plan/approval/override code removed. Source 1,620 lines (target ~1,000 missed); 192 tests pass. Links not prefilled. Verified by coordinator. |
| L3 | Legacy LinkedIn removed: 22 files, 3,626 lines (source, tests, `config/searches.yaml`, `jobbot` script, `pydantic` dep). 105 tests pass; `greenhouse-assistant` works. Verified by coordinator. |
| D1 | `discover` split: search lists all board jobs as a markdown table (`--out` saves); `--filter` applies fit criteria. 337 listed, 53 match with filter. Old JSON output removed. Source 1,572 lines; 91 tests pass. |
| ART-1 | `artifacts/` reduced to `config-history-audit.md`; 33 files deleted; doc references fixed. |
| RES-1 | `open --resume CHOICE` picks a prepared PDF by role family, name substring, or path; `--resume list`; ambiguous matches error with choices. Profile keys verified present in `config/applicant.yaml` (names only). |
| OPN-1 | `open` hardened: preflight checks (url, job, profile keys, resume, Chrome), real errors printed, installed Chrome via `channel="chrome"`, resume upload verified by on-page filename, fill waits for network idle and retries readback up to 3x. 4 of 4 real piped runs all `ok`; 92 tests pass. Root cause of earlier intermittent `first_name` mismatch not proven. |
| ANS-1 | Answer bank built (D-020): `inspect` writes `data/unknowns.md`; `open` fills banked answers (text, react-select) with readback. Verkada bank drafted: 3 profile facts, 3 proposed decline defaults (veteran, race, gender); `website` unknown. 92 tests pass. Radio/checkbox untested. |
| HDL-1 | `open --headless` (workers test headless by default); live scan finds API-omitted questions (`hispanic_ethnicity`); `required-empty` report. Phone +1 country and Mountain View location selection fixed. Answer bank: all Verkada questions answered. |
| COM-1 | Local commit `bc45412`: lean CLI, legacy removed; tests pass (92); sweep found no private data tracked (`config/answers.md`, `applicant.yaml`, `data/` ignored). |
| L3A | Cleanup: `data/` emptied, legacy sqlite and Twitch outputs, caches removed; AGENTS.md rewritten; D-019 recorded. |
| L3B | `my.greenhouse.io` URLs accepted; `config/seeds.md` created (Verkada). |
| L3C | Fixed `_MONEY_SUFFIX_BOUNDARY` in `fit.py` (`$5.8B` valuation read as pay). Verkada `discover`: 53 of 337 match. |
| AUD-1 | Code audit: Greenhouse src 2,714 lines, tests 3,180; legacy src 2,460, tests 1,140; 263 tests pass. |

Dropped with the pivot: DISC-8, DISC-9, GH-Q9–GH-Q11, GH-Q22–GH-Q24, TQ-1, TQ-2.
