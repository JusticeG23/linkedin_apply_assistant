# Project Tasks

Last updated: 2026-11-13

Priority: P1 do next, P2 do soon, P3 later or optional. Grouped by milestone (`PLAN.md`); within each group: In progress, Blocked, Ready. Done rows (44) are in `artifacts/archive/tasks-done.md`.

## M1 — Search, open one posting, fill whole form for review

Status: Done (2026-11-08). Open, not a task row: per-board answers pending DO (`artifacts/archive/run-1-gaps.md`, "Needs answers").

No open tasks.

## M2 — Adjust search params per role family

Status: Done (2026-11-08) for `search` families (SRCH-1b) and role gate (ROLE-1, D-032). Open, not a task row: `discover` family targeting not built; rows for other role families: DO.

No open tasks.

## M3 — Worker agent runs the tool and fills gaps

Status: In progress (2026-11-13). Loop Done 2026-11-09 (AGT-1, D-034, D-061). Milestone closes when VAL-2 is done (M3 acceptance needs a reviewer mark on each tailored row).

### In progress

None.

### Blocked

None.

### Ready

| ID | Pri | Task | Owner | Depends on | Acceptance |
| --- | --- | --- | --- | --- | --- |
| VAL-2 | P2 | Classify tailored free-response rows per job before the submit gate: reviewer writes `validator=substitution` or `validator=generated` in `note` for each `source=agent` header-matched row (D-055; `docs/runbooks/validator.md` section 2) | Coordinator (reviewer model `opencode/claude-sonnet-5-5`) | VAL-1 (Done), D-055 | Every tailored free-response row for the job has exactly one mark before submit; `config/short_form_answers.md` unchanged; `substitution` only for a name, title, team/product or role-field swap; unmarked rows treated as generated. |

## M4 — Guardrails

Status: Done (2026-11-09). Caps in `config/guardrails.yaml` (D-033): `max_read` 50, `max_prefill` 5, `max_pages` 8. Denylist D-060.

No open tasks. Non-blocking open items from GRD-4 (`artifacts/archive/grd-4-report.md`): `open` `AttributeError` seen once (2026-11-09) not reproduced in 5 later runs, root cause not found; 6-URL refusal message names `config/guardrails.yaml` even when the file is missing (cosmetic).

## M5 — Unattended cron run with one-line summary

Status: In progress. SUM-1 Done. CRON-1 In progress: launchd daily 09:00 prefill-only run is live (D-051; D-046 amended by D-064). "Applied" means prefilled and ready for review. Cron submit open question: `PLAN.md`.

### In progress

| ID | Pri | Task | Owner | Depends on | Acceptance | Blocker / Next |
| --- | --- | --- | --- | --- | --- | --- |
| CRON-1 | P3 | Scheduled run with no input: non-interactive, no Enter wait, headless, prefill only, bounded by GRD-1/GRD-3 caps and GRD-2 denylist. Schedule per D-039(D): daily 09:00 local; summary to `data/runs.md`. Launchd `com.greenhouse-assistant.run` installed (D-051): `run --family data_engineer`, log `data/run.log`. | Worker | SUM-1 (Done) | Scheduled run completes with no prompt and exit status reported. Scheduler confirmed by Decision Owner before install. | Installed and loaded (2026-11-10, 09:00 schedule). Scheduled runs in `data/runs.md`: 2026-11-10 17:02Z failed (ECONNRESET, search); 2026-11-11 17:12Z partial (1 of 5 open failed: TimeoutError on one Sony job, `fill.py:457`); 2026-11-12 17:13Z ok. Earlier 2026-11-09 17:00Z exit 2 (TimeoutError, cause not found). Next: watch next runs; investigate if the 2026-11-11 timeout or another failure recurs. |

### Blocked

None.

### Ready

None.

## Cross-cutting / parked

### In progress

None.

### Blocked

| ID | Pri | Task | Owner | Depends on | Acceptance | Blocker / Next |
| --- | --- | --- | --- | --- | --- | --- |
| CLN-2 | P3 | Rename distribution `linkedin-apply-assistant` and repo/dir to a Greenhouse name; reinstall editable | Decision Owner | none | New name chosen; pyproject updated; `pip install -e .`, tests pass. | Awaiting name decision. |
| PUB-1 | P3 | Push / open PR | Decision Owner | SEC-1 | Reviewed files only; no private data. | Local commits only; no push/PR instruction. |
| SEC-1 | P2 | Decide config git-history cleanup before any publish | Decision Owner | none | Decision recorded; no history rewrite/force-push/publish without approval. | Populated identifier-like fields and salary/location preferences in history. Details: `artifacts/config-history-audit.md`. |
| SUB-1 | P3 | Submit step behind the D-045 gate (as amended by D-064; D-055 and D-057 folded in). Rules: `docs/policy.md` and D-045. | Worker | SUB-2 (Blocked), VAL-2 (Ready), Decision Owner approval of the implementation | Offline: each D-045 condition failing in turn blocks submit, incl. one agent answer and one unmarked or `validator=generated` tailored answer; a job whose agent answers are only `validator=substitution` passes; an `ok~bank` fuzzy fill with no mark or DO exact key blocks (D-045 cond 4). Approval prompt fires for submissions 1-3; cap 5 enforced; no click when any condition fails. DO approves before first live submit. | Blocked: implementation not started; on hold per DO (D-059, 2026-11-10): no submit-code work now. DO approval needed before first live submit. DO manual submits do not count toward first-3 approval (D-059). |
| SUB-2 | P3 | Greenhouse security code via Gmail (`one` skill) for the submit step (D-062(1)): newest Greenhouse message only; sender and subject checked; code used once, never stored or logged | Worker | none (access confirmed by D-062) | Returns the code for one submit step; nothing written to disk, logs or tracker; no other Gmail content read. Tested with a stub, not a real code send. | Blocked until the first real submit trigger (or DO-approved test send). Partial (`artifacts/sub-2-email-code.md`): Gmail `operational` via `one`; sender `no-reply@us.greenhouse-mail.io`, subject `Security code for your application to <Company>`. Code-extraction regex untested. Gmail connection `full` access (D-052); read-only needs DO consent in browser; old key `<gmail connection key; see local one config>` stays until DO approves deletion. Next then: run Test steps, record length-only PASS/FAIL. |
| SUB-3 | P3 | Report and tracker after a submit: list every answer used, `bank` (answers.md / confirmed unknowns) or `agent` (generated/proposed), agent answers called out (D-045 cond 8); write `data/runs.md` and `data/applications.md` status `submitted` | Worker | SUB-1 | After a submit, run output lists every answer with bank/agent source; both files updated; no answer text written to `data/runs.md` beyond what D-045 requires (confirm). | Blocked on SUB-1. |

### Ready

| ID | Pri | Task | Owner | Depends on | Acceptance |
| --- | --- | --- | --- | --- | --- |
| L6 | P3 | Trim source (about 2,700 lines at AUD-1, 2026-11-09; target ~1,000); re-measure first | Worker | none | Behaviour unchanged on Verkada and Pure Storage runs; optional. |
| SKIP-1 | P1 | Skip jobs with tracker status `submitted`, `skipped` or `rejected` (D-063): key on job id from `data/applications.md`; apply in `discover`/`run` candidate selection and warn or refuse in `open` | Worker | DO go-ahead on key and scope (D-063) | Offline: jobs with those statuses never listed by `discover`/`run`; `prefilled` still eligible; `boards.`/`my.` URL forms match by id; pytest passes. |
| TRK-1 | P2 | Daily status tracking (D-062): read-only `one` Gmail search for Greenhouse/applied-company status emails; update `data/applications.md` status (`rejected` etc.); store nothing else. Gmail auto-update supersedes by-hand status where such an email exists (D-022 as amended by D-064). | Worker | SUB-2 Gmail setup (partial), D-062 | One run updates a known row from a real email; narrow filter; no email content stored. Daily schedule per D-062. |

## Done

Archived in `artifacts/archive/tasks-done.md` (44 rows, by milestone).
