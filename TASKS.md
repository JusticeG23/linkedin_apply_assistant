# Project Tasks

Last updated: 2026-11-10

Priority: P1 do next, P2 do soon, P3 later or optional. Work is grouped by
milestone (see `PLAN.md`). Within each milestone: In progress, Blocked, Ready,
Done. Old task list (52 rows) is superseded; its history is in the rollback
tarball.

## M1 — Search, open one posting, fill whole form for review

Status: Done (2026-11-08). Live gap run (RUN-1) and FRM-1 closed. Remaining
`required-empty` items need Decision Owner answers (`artifacts/archive/run-1-gaps.md`,
"Needs answers").

### Done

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

Status: Done (2026-11-08) for `search` families (SRCH-1b) and role gate (ROLE-1, D-032, 2026-11-09). Open: `discover` family targeting not built.

### In progress

None.

### Ready

None.

### Done

| ID | Outcome |
| --- | --- |
| SRCH-1a | `search` built. D-031 (2026-11-09): client city drop removed; location decided by `criteria.yaml` via fit (list locations joined with primary for search rows; EarnIn 8335461/8348241 pass on list location); server picker params kept; `DEFAULT_SEARCH_PAGES` 8. Live `--limit 50`: 28 matched of 65 screened (93 unique, 28 not on job-boards); Verkada 5283655007 present (default cap 5 hides it). All 28 pass `discover --filter`; none denylisted. UI XHR params match ours (encoding differs only); Verkada UI position not explained, no change. `artifacts/archive/srch-1a-search.md`. `pytest -q` 92 pass; nothing submitted; browser closed. |
| SRCH-1b | `search --family NAME` (resume-root dir) takes keywords from tracked `config/role_families.md`; `--family list`; no row = error; default "Software Engineer" and `--query` unchanged. Seeded `software engineer` row (no dir yet). Live: temp row for `data_platform`, family query ran (0 MV matches), row removed. `pytest -q` 92 pass. `location.include` miss explained (EarnIn 8335461: board API location "Remote, US"). `artifacts/archive/srch-1b-families.md`. Rows for other families: DO. |
| R1 | Decision Owner chose yes (role terms gate `--filter`). Recorded D-029 (2026-11-08). `criteria.yaml` not edited. |
| ROLE-1 | Role-term gate enforced in fit (D-029 / D-032): title must contain an `allowed_role_terms` entry; `--family` keywords added as allowed terms for that run. Live `search --limit 50`: 29 to 24 matched; Vailexa "IT Engineer" now rejected with `criteria_unmatched:role.include`. `discover --filter --limit 50` on verkada: 18 engineering roles (57 without gate). `criteria.yaml` not edited. `pytest -q` 92 pass. |

## M3 — Worker agent runs the tool and fills gaps

Status: Done (2026-11-09). Loop run on Verkada CV and Sony; free response run on
Figma and Everpure. Leftovers closed 2026-11-09 (AGT-1 outcome). AGT-2 folded into
AGT-1 (D-034).

### In progress

None.

### Blocked

None.

### Ready

None.

### Done

| ID | Outcome |
| --- | --- |
| AGT-1 | Loop completed on Verkada CV (5 proposed, `required-empty` 0) and Sony (18 proposed). Sony used 4 `open` runs: budget exceeded, rule in D-037. Sony `required-empty` now 0 (bank fallthrough and `checkbox:<id>` fix verified live, 2026-11-09). Leftovers 2026-11-09: Figma languages, primary expertise, distributed-systems areas proposed (`med`/`low`); Figma pronouns left blank (D-037, identity, no decline option); Sony `gdpr_retention_consent_given` proposed `Yes` (`low`). Figma `open --headless` run: unanswered 4 → 1, `required-empty` 0 before and after; the three multi-select rows reported `missing` (fixed later: FRM-2). Sony: unanswered 1 → 0, `required-empty` 0 before and after. Runbook `config/worker-loop.md`. `artifacts/archive/m3-integration-report.md`. |
| AGT-3 | `open` and `inspect` read `confirmed` rows from `data/unknowns.md` (any job, by key) and `config/answers.md`. `data/unknowns.md` columns: `status | job | id | key | label | type | required | options | answer | source | note`. Only this job's `proposed` rows are used; other jobs' `proposed` rows are ignored. Verified: offline table test and live Verkada run; `pytest -q` 92 pass. |
| AGT-4 | Figma: matched header (other company) swapped to Figma; `required-empty` 5 → 0. Everpure: no header match, fresh low-confidence proposals; `required-empty` 5 → 0. Source file unchanged. `artifacts/archive/agt4-report.md`. |
| AGT-5 | Dropped (obsolete): `open` already prints title and company on the job line (AGT-4 run). `search` output not checked; reopen if needed. |
| FRM-2 | Figma multi-select `missing` fixed: react-select ids with `[]` handled; `_single` selector fix. Verified live on Figma (multi-select rows no longer `missing`); Twilio regression OK. |

## M4 — Guardrails

Status: Done (2026-11-09). Caps are read from `config/guardrails.yaml` (D-033):
`max_read` 50, `max_prefill` 5, `max_pages` 8. Denylist (GRD-2) unchanged. GRD-4
verified; open items listed in its row below.

### Ready

None.

### Done

| ID | Outcome |
| --- | --- |
| GRD-1 | Prefill cap `max_prefill` (default 5) in `config/guardrails.yaml`; `search` and `discover --filter` keep at most that many matches; `--limit N` overrides for one run; `open` refuses more URLs than `max_prefill` per call. Verified 2026-11-09. |
| GRD-2 | `config/denylist.md` seeded (DO list + Meta, Apple, Amazon, Microsoft, OpenAI, Netflix, Stripe, Snap Inc./Snapchat). `discover --filter` skips denylisted boards; `open` refuses before browser. Fuzzy match in `denylist.py`. |
| GRD-3 | Jobs-read cap `max_read` (default 50, D-033): `search` and `discover --filter` stop reading (fit evaluation, detail fetch when needed) at the cap or when `max_prefill` matches are found, whichever first; `--max-read N` overrides. Run summary: `read N/cap, matched, shown, stopped: max_read/max_prefill/exhausted`. Verified 2026-11-09: `search --max-read 10` stopped at 10/10; `search --limit 2` stopped after 2 matches at 10 reads; `discover --filter --max-read 5` stopped at 5/5; `open` with 6 URLs refused before browser. Owner: Decision Owner (value to confirm). |
| GRD-4 | Independent verification of M4 (`artifacts/archive/grd-4-report.md`, 2026-11-09). Caps 50/5/8 from config, CLI overrides and fallback verified; `open` with 6 URLs refused before browser; denylist refuses on `open`, `search` and `discover --filter`; blank company refused (`company_missing`); Snap/Apple/Snapdragon matcher cases checked. Plain `discover` (no `--filter`) not refused: D-038 confirmed by DO (D-039, 2026-11-09). Denylist aliases confirmed by DO (all kept; Waymo not added; D-039). `open` `AttributeError` (one mixed run, 2026-11-09): not reproduced in 5 later `open` runs; root cause not found; open item, not blocking. Cosmetic: 6-URL refusal names `config/guardrails.yaml` even when the file is missing. `pytest -q` 92 pass. |

## M5 — Unattended cron run with one-line summary

Status: In progress. SUM-1 Done (2026-11-09: live `run` exit 0, row in `data/runs.md`). CRON-1 In progress: launchd job installed (D-051). "Applied" means prefilled and ready for review. Open question on cron submit: `PLAN.md`.

### In progress

| ID | Pri | Task | Owner | Depends on | Acceptance | Blocker / Next |
| --- | --- | --- | --- | --- | --- | --- |
| CRON-1 | P3 | Scheduled run with no input: non-interactive, no Enter wait, headless, prefill only, bounded by GRD-1/GRD-3 caps and GRD-2 denylist. Schedule per D-039 D: daily 09:00 local; summary to `data/runs.md`. Launchd `com.greenhouse-assistant.run` installed (D-051): `run --family data_engineer`, log `data/run.log`. | Worker | SUM-1 (Done) | Scheduled run completes with no prompt and exit status reported. Scheduler confirmed by Decision Owner before install. | Verified 2026-11-10: job loaded, 09:00 schedule, args correct, `data/runs.md` kickstart row 2026-11-09 09:10Z. Not Done: scheduled run 2026-11-09 17:00Z exit 2, `TimeoutError: Locator.click`, prefilled 0 (`data/run.log`); cause not found. Next: read the 2026-11-10 17:00Z run result; if it fails again, investigate. |

### Blocked

None.

### Ready

None.

### Done

| ID | Outcome |
| --- | --- |
| SUM-1 | `run` built (D-039): one line printed and one row appended to `data/runs.md` per run. Live run exit 0; tracker updated. Failure paths exit 2 with a summary row (login needed; any job fails to open). Login-wall path tested by simulation only. 92 tests pass. |

## Cross-cutting / parked

### In progress

| ID | Pri | Task | Owner | Depends on | Acceptance | Blocker / Next |
| --- | --- | --- | --- | --- | --- | --- |
| SUB-2 | P3 | Greenhouse security code via Gmail (`one` skill) for the submit step (D-042): newest Greenhouse message only; sender and subject checked; code used once and never stored or logged | Worker | none (access confirmed by D-042; `one` setup per skill) | Returns the code for one submit step; nothing written to disk, logs, or tracker; no other Gmail content read. Tested with a stub, not a real code send. | Partial (`artifacts/sub-2-email-code.md`): Gmail `operational` via `one` (Node v26.13.0); sender `no-reply@us.greenhouse-mail.io`, subject `Security code for your application to <Company>`. Code-extraction regex untested (no recent email). Gmail connection has `full` access; D-042 read-only limit is procedural only. D-052: stays `full` for now; read-only needs a new consent the DO completes in the browser; old key `live::gmail::default::eaff0c42e9464af3a8bb52de3784192d` stays until the DO approves deletion. Next: at first real submit trigger (or DO-approved test send), run Test steps, record length-only PASS/FAIL. |

### Blocked

| ID | Pri | Task | Owner | Depends on | Acceptance | Blocker / Next |
| --- | --- | --- | --- | --- | --- | --- |
| CLN-2 | P3 | Rename distribution `linkedin-apply-assistant` and repo/dir to a Greenhouse name; reinstall editable | Decision Owner | none | New name chosen; pyproject updated; `pip install -e .`, tests pass. | Awaiting name decision. |
| PUB-1 | P3 | Push / open PR | Decision Owner | SEC-1 | Reviewed files only; no private data. | Local commits only; no push/PR instruction. |
| SEC-1 | P2 | Decide config git-history cleanup before any publish | Decision Owner | none | Decision recorded; no history rewrite/force-push/publish without approval. | Populated identifier-like fields and salary/location preferences in history. Details: `artifacts/config-history-audit.md`. |
| SUB-1 | P3 | Submit step behind the D-040 gate as amended by D-045 and D-055: every answer filled comes from `config/answers.md` (exact or alias key; a fuzzy `ok~bank` fill needs a reviewer mark or DO exact key, D-057), `confirmed` rows in `data/unknowns.md`, or a tailored free-response row marked `validator=substitution` (VAL-2); any `proposed` row, or `source=agent` answer without that mark (incl. `validator=generated`), blocks submit (form left for DO review); required-empty 0, no required `missing`, fit and denylist pass; cap 5 per run; first 3 submissions need Decision Owner approval before the click. Fail closed on any miss. Validator is not a gate. | Worker | SUB-2 (In progress), VAL-2 (Ready), Decision Owner approval of the implementation | Gate tested offline with every condition failing in turn, including one agent answer and one unmarked or `validator=generated` tailored answer: no click. Gate passes a job whose only agent-sourced answers are `validator=substitution`. Gate blocks a job with an `ok~bank` fuzzy fill that has no reviewer mark or DO exact key (D-057). Approval prompt fires for submissions 1-3. Cap enforced. Never called when any condition fails. Decision Owner approves before first live submit. | Blocked: SUB-2 code extraction unverified; implementation not started; Decision Owner approval needed before first live submit. On hold per DO (D-059, 2026-11-10): no submit-code work now. DO's manual submits of 5 jobs (D-059) do not count toward the first-3 approval rule (coordinator default, D-059). |
| SUB-3 | P3 | Report and tracker after a submit: list every answer used, marked `bank` (answers.md / confirmed unknowns) or `agent` (generated/proposed), with the agent answers called out (D-045); write `data/runs.md` and `data/applications.md` status `submitted` (D-040) | Worker | SUB-1 | After a submit, the run output lists every answer used with its bank/agent source (agent answers called out); both files updated; no answer text written to `data/runs.md` beyond what D-040 requires (confirm). | Blocked on SUB-1. |

### Ready

| ID | Pri | Task | Owner | Depends on | Acceptance |
| --- | --- | --- | --- | --- | --- |
| L6 | P3 | Trim source (2,388 lines; target ~1,000): `fit.py` 505, `fill.py` 477, `cli.py` ~470, `discovery.py` 256 | Worker | none | Behaviour unchanged on Verkada and Pure Storage runs; optional. |
| VAL-2 | P2 | Classify tailored free-response rows per job before the submit gate: reviewer writes `validator=substitution` or `validator=generated` in `note` for each `source=agent` header-matched row (D-055; `config/worker-loop.md` section 7b) | Coordinator (reviewer model `opencode/claude-sonnet-5-5`) | VAL-1 (Done), D-055 | Every tailored free-response row for the job has exactly one mark before submit; `config/short_form_answers.md` unchanged; `substitution` only for a name, title, team/product or role-field swap; unmarked rows treated as generated. |

### Done

| ID | Outcome |
| --- | --- |
| ADDR-1 | Street address (D-050): `street_address` and `postal_code` in `config/applicant.yaml` (gitignored; placeholders in `applicant.example.yaml`); `open` fills address and ZIP questions via `answers.py` `profile_address`. Verified live: `open --headless` on EarnIn 8335327 ("What is your primary mailing address?") `ok`, `unanswered` 0, `required-empty` 0; `inspect` 13 of 13 answered; `pytest -q` 92 pass. No real street address in tracked files. `AGENTS.md` PII bullet stale (see D-050). |
| CFG-1 | Global opencode config (outside repo): no progress pings, one consolidated worker result, Haiku-pinned subagents. |
| CON-1 | Consolidation (D-036, `config/worker-loop.md` section 6), 2026-11-09. `confirmed` rows: 0, nothing moved. `config/answers.md` 28 rows before and after (backup outside repo). `data/unknowns.md` 41 rows before and after (36 `proposed`, 5 `unanswered`; no change). Conflicts: none. Artifacts archived (9) with dispositions. Runbook moved to `config/worker-loop.md`. Decision D-037 recorded. `PLAN.md` M3 row updated. |
| REV-1 | Lavish review (D-039, 2026-11-09). A-D recorded (denylist and caps confirmed unchanged; D-038 kept; M5 schedule chosen, nothing installed). E: 38 proposed rows confirmed and moved to `config/answers.md` (bank 28 → 65: 37 appended, 1 changed: key `gender`); 2 proposed rows skipped and 1 unanswered row kept (`data/unknowns.md` 41 → 3 rows). No conflicts. |
| VAL-1 | Validator pass (D-041, D-044; runbook `config/worker-loop.md` section 7). Run 2026-11-09 on 2 `proposed` rows with `opencode/claude-sonnet-5-5`: 1 accept, 1 revised, 0 flag. Done conditionally: both rows `low` confidence, so neither passes the submit gate. D-045 (2026-11-09): validator is no longer a submit gate; it stays a quality pass, and the `validator=` result is still recorded. Section 7 template additions made: job title and company in brief; depends-on context for conditional questions; notes use `;`, never `|`. |

Dropped with the pivot: DISC-8, DISC-9, GH-Q9–GH-Q11, GH-Q22–GH-Q24, TQ-1, TQ-2.
