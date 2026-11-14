# Done tasks (archive)

Archived 2026-11-13 from TASKS.md during the memory audit (`artifacts/memory-audit-state.md`). Rows copied unchanged from TASKS.md Done tables; milestone status lives in `PLAN.md`. Open tasks stay in `TASKS.md`.

## M1 — Search, open one posting, fill whole form for review

| ID | Outcome |
| --- | --- |
| RUN-1 | Live `open --headless` on verkada, purestorage, newrelic. Race (EEOC, appears after Hispanic/Latino) now fills; New Relic country/state comboboxes fill via label fallback. `required-empty` before→after: verkada 1→0, purestorage 2→2 (wording, Decision Owner answers), newrelic 14→11 (no bank rows). Gaps in `artifacts/archive/run-1-gaps.md`. |
| FRM-1 | Multi-select proven live (Twilio). Radio and native-select not observed on ~150 live hosted forms; not implemented; reopen if one appears. `artifacts/archive/frm-1-findings.md`. |
| UNK-1 | `data/unknowns.md` cumulative across `inspect`/`open` runs: merged by job URL + question key; status column (`unanswered`); proposed/confirmed reading still AGT-3. |
| L0 | Rollback tarball outside repo (see `PLAN.md`); 1,952 entries, verified. |
| L1 | Docs rewritten to lean target; DEVLOG and GREENHOUSE_POC archived; D-016–D-018. |
| L2 | Lean CLI: `discover`, `inspect`, `open`. 192 tests pass at the time. |
| L3 | Legacy LinkedIn removed (22 files, 3,626 lines). 105 tests pass. |
| L3A | Cleanup: `data/` emptied, caches removed; AGENTS.md rewritten; D-019. |
| L3B | `my.greenhouse.io` URLs accepted; `config/seeds.md` created (Verkada). |
| L3C | `fit.py` `$5.8B` valuation no longer read as pay. Verkada: 53 of 337 match. |
| AUD-1 | Code audit: Greenhouse src 2,714 lines; 263 tests pass. |
| ART-1 | `artifacts/` reduced to `config-history-audit.md`. |
| COM-1 | Local commit `bc45412`: lean CLI, legacy removed; no private data tracked. |
| COM-2 | Local commit `cf24616`: checkbox fill, fuzzy options, filter noise removed. |
| D1 | `discover` lists all board jobs as markdown; `--filter` applies fit criteria. |
| OPN-1 | `open` hardened: preflight, Chrome channel, resume verified by filename, readback retries. |
| RES-1 | `open --resume CHOICE` picks a PDF by role family, name substring, or path. |
| ANS-1 | Answer bank (D-020): `inspect` writes `data/unknowns.md`; `open` fills banked answers. |
| ANS-2 | Decision Owner answers confirmed (race, Hispanic/Latino, website, decline defaults). |
| HDL-1 | `open --headless`; live scan finds API-omitted questions; `required-empty` report. |
| PS-1 | Pure Storage test form (checkbox, typed-search) fills end to end. |
| FUZ-1 | Closest-option dropdown matching (`ok~`); deferred to fill time (D-021). |
| REC-1 | `open` records each job in ignored `data/applications.md` (D-022). |
| L4 | Live runs on Verkada and Pure Storage end to end; never submitted. |

## M2 — Adjust search params per role family

| ID | Outcome |
| --- | --- |
| SRCH-1a | `search` built. D-031 (2026-11-09): client city drop removed; location decided by `criteria.yaml` via fit (list locations joined with primary for search rows; EarnIn 8335461/8348241 pass on list location); server picker params kept; `DEFAULT_SEARCH_PAGES` 8. Live `--limit 50`: 28 matched of 65 screened (93 unique, 28 not on job-boards); Verkada 5283655007 present (default cap 5 hides it). All 28 pass `discover --filter`; none denylisted. UI XHR params match ours (encoding differs only); Verkada UI position not explained, no change. `artifacts/archive/srch-1a-search.md`. `pytest -q` 92 pass; nothing submitted; browser closed. |
| SRCH-1b | `search --family NAME` (resume-root dir) takes keywords from tracked `config/role_families.md`; `--family list`; no row = error; default "Software Engineer" and `--query` unchanged. Seeded `software engineer` row (no dir yet). Live: temp row for `data_platform`, family query ran (0 MV matches), row removed. `pytest -q` 92 pass. `location.include` miss explained (EarnIn 8335461: board API location "Remote, US"). `artifacts/archive/srch-1b-families.md`. Rows for other families: DO. |
| R1 | Decision Owner chose yes (role terms gate `--filter`). Recorded D-029 (2026-11-08). `criteria.yaml` not edited. |
| ROLE-1 | Role-term gate enforced in fit (D-029 / D-032): title must contain an `allowed_role_terms` entry; `--family` keywords added as allowed terms for that run. Live `search --limit 50`: 29 to 24 matched; Vailexa "IT Engineer" now rejected with `criteria_unmatched:role.include`. `discover --filter --limit 50` on verkada: 18 engineering roles (57 without gate). `criteria.yaml` not edited. `pytest -q` 92 pass. |

## M3 — Worker agent runs the tool and fills gaps

| ID | Outcome |
| --- | --- |
| AGT-1 | Loop completed on Verkada CV (5 proposed, `required-empty` 0) and Sony (18 proposed). Sony used 4 `open` runs: budget exceeded, rule in D-037. Sony `required-empty` now 0 (bank fallthrough and `checkbox:<id>` fix verified live, 2026-11-09). Leftovers 2026-11-09: Figma languages, primary expertise, distributed-systems areas proposed (`med`/`low`); Figma pronouns left blank (D-037, identity, no decline option); Sony `gdpr_retention_consent_given` proposed `Yes` (`low`). Figma `open --headless` run: unanswered 4 → 1, `required-empty` 0 before and after; the three multi-select rows reported `missing` (fixed later: FRM-2). Sony: unanswered 1 → 0, `required-empty` 0 before and after. Runbook `config/worker-loop.md`. `artifacts/archive/m3-integration-report.md`. |
| AGT-3 | `open` and `inspect` read `confirmed` rows from `data/unknowns.md` (any job, by key) and `config/answers.md`. `data/unknowns.md` columns: `status | job | id | key | label | type | required | options | answer | source | note`. Only this job's `proposed` rows are used; other jobs' `proposed` rows are ignored. Verified: offline table test and live Verkada run; `pytest -q` 92 pass. |
| AGT-4 | Figma: matched header (other company) swapped to Figma; `required-empty` 5 → 0. Everpure: no header match, fresh low-confidence proposals; `required-empty` 5 → 0. Source file unchanged. `artifacts/archive/agt4-report.md`. |
| AGT-5 | Dropped (obsolete): `open` already prints title and company on the job line (AGT-4 run). `search` output not checked; reopen if needed. |
| FRM-2 | Figma multi-select `missing` fixed: react-select ids with `[]` handled; `_single` selector fix. Verified live on Figma (multi-select rows no longer `missing`); Twilio regression OK. |

## M4 — Guardrails

| ID | Outcome |
| --- | --- |
| GRD-1 | Prefill cap `max_prefill` (default 5) in `config/guardrails.yaml`; `search` and `discover --filter` keep at most that many matches; `--limit N` overrides for one run; `open` refuses more URLs than `max_prefill` per call. Verified 2026-11-09. |
| GRD-2 | `config/denylist.md` seeded (DO list + Meta, Apple, Amazon, Microsoft, OpenAI, Netflix, Stripe, Snap Inc./Snapchat). `discover --filter` skips denylisted boards; `open` refuses before browser. Fuzzy match in `denylist.py`. |
| GRD-3 | Jobs-read cap `max_read` (default 50, D-033): `search` and `discover --filter` stop reading (fit evaluation, detail fetch when needed) at the cap or when `max_prefill` matches are found, whichever first; `--max-read N` overrides. Run summary: `read N/cap, matched, shown, stopped: max_read/max_prefill/exhausted`. Verified 2026-11-09: `search --max-read 10` stopped at 10/10; `search --limit 2` stopped after 2 matches at 10 reads; `discover --filter --max-read 5` stopped at 5/5; `open` with 6 URLs refused before browser. Owner: Decision Owner (value to confirm). |
| GRD-4 | Independent verification of M4 (`artifacts/archive/grd-4-report.md`, 2026-11-09). Caps 50/5/8 from config, CLI overrides and fallback verified; `open` with 6 URLs refused before browser; denylist refuses on `open`, `search` and `discover --filter`; blank company refused (`company_missing`); Snap/Apple/Snapdragon matcher cases checked. Plain `discover` (no `--filter`) not refused: D-038 confirmed by DO (D-039, 2026-11-09). Denylist aliases confirmed by DO (all kept; Waymo not added; D-039). `open` `AttributeError` (one mixed run, 2026-11-09): not reproduced in 5 later `open` runs; root cause not found; open item, not blocking. Cosmetic: 6-URL refusal names `config/guardrails.yaml` even when the file is missing. `pytest -q` 92 pass. |

## M5 — Unattended cron run with one-line summary

| ID | Outcome |
| --- | --- |
| SUM-1 | `run` built (D-039): one line printed and one row appended to `data/runs.md` per run. Live run exit 0; tracker updated. Failure paths exit 2 with a summary row (login needed; any job fails to open). Login-wall path tested by simulation only. 92 tests pass. |

## Cross-cutting / parked

| ID | Outcome |
| --- | --- |
| FIX-1 | Feedback fixes (D-061, commit `ef5f2ee`): BitGo YOE header, exact-match school, EEO aliases, tracker statuses. 92 tests pass. School/EEO fixes not yet verified live. |
| ADDR-1 | Street address (D-050): `street_address` and `postal_code` in `config/applicant.yaml` (gitignored; placeholders in `applicant.example.yaml`); `open` fills address and ZIP questions via `answers.py` `profile_address`. Verified live: `open --headless` on EarnIn 8335327 ("What is your primary mailing address?") `ok`, `unanswered` 0, `required-empty` 0; `inspect` 13 of 13 answered; `pytest -q` 92 pass. No real street address in tracked files. `AGENTS.md` PII bullet stale (see D-050). |
| CFG-1 | Global opencode config (outside repo): no progress pings, one consolidated worker result, Haiku-pinned subagents. |
| CON-1 | Consolidation (D-036, `config/worker-loop.md` section 6), 2026-11-09. `confirmed` rows: 0, nothing moved. `config/answers.md` 28 rows before and after (backup outside repo). `data/unknowns.md` 41 rows before and after (36 `proposed`, 5 `unanswered`; no change). Conflicts: none. Artifacts archived (9) with dispositions. Runbook moved to `config/worker-loop.md`. Decision D-037 recorded. `PLAN.md` M3 row updated. |
| REV-1 | Lavish review (D-039, 2026-11-09). A-D recorded (denylist and caps confirmed unchanged; D-038 kept; M5 schedule chosen, nothing installed). E: 38 proposed rows confirmed and moved to `config/answers.md` (bank 28 → 65: 37 appended, 1 changed: key `gender`); 2 proposed rows skipped and 1 unanswered row kept (`data/unknowns.md` 41 → 3 rows). No conflicts. |
| VAL-1 | Validator pass (D-041, D-044; runbook `config/worker-loop.md` section 7). Run 2026-11-09 on 2 `proposed` rows with `opencode/claude-sonnet-5-5`: 1 accept, 1 revised, 0 flag. Done conditionally: both rows `low` confidence, so neither passes the submit gate. D-045 (2026-11-09): validator is no longer a submit gate; it stays a quality pass, and the `validator=` result is still recorded. Section 7 template additions made: job title and company in brief; depends-on context for conditional questions; notes use `;`, never `|`. |

| FIX-1 | Feedback fixes (D-061, commit `ef5f2ee`): BitGo YOE header, exact-match school, EEO aliases, tracker statuses. 92 tests pass. School/EEO fixes not yet verified live. |
| SKIP-1 | Skip tracked jobs (D-063, commit `80920da`, 2026-11-14): (board, id) key, any status; `discover` labels, `run` drops before caps, `open` warns. 92 tests pass; offline checks of URL forms, cap, missing file, real board. No live `run`. |
