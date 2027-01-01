# Project Tasks

Last updated: 2026-11-25

Priority: P1 do next, P2 do soon, P3 later or optional. Grouped by milestone (`PLAN.md`); within each group: In progress, Blocked, Ready. Done rows (44) are in `artifacts/archive/tasks-done.md`.

## M1 — Search, open one posting, fill whole form for review

Status: Done (2026-11-08). Open, not a task row: per-board answers pending DO (`artifacts/archive/run-1-gaps.md`, "Needs answers").

No open tasks.

## M2 — Adjust search params per role family

Status: Done (2026-11-08) for `search` families (SRCH-1b) and role gate (ROLE-1, D-032). Open, not a task row: `discover` family targeting not built; rows for other role families: DO.

No open tasks.

## M3 — Worker agent runs the tool and fills gaps

Status: In progress (2026-11-13), only open item superseded 2026-11-25. Loop Done 2026-11-09 (AGT-1, D-034, D-061). VAL-2 (reviewer marks, D-055) is Superseded by D-071 (validator dropped); M3 has no open tasks and closes on DO confirmation.

### In progress

None.

### Blocked

None.

### Ready

None.

### Done

| ID | Pri | Task | Owner | Depends on | Acceptance | Blocker / Next |
| --- | --- | --- | --- | --- | --- | --- |
| VAL-2 | P2 | Classify tailored free-response rows per job before the submit gate: reviewer marks for tailored rows (D-055). | Coordinator | VAL-1 (Done), D-055 | Superseded (D-071): validator dropped; no reviewer marks. Tailored rows take their confidence from `propose`; the submit gate uses D-071 answer sources. | Superseded by D-071 (2026-11-25). |

## M4 — Guardrails

Status: Done (2026-11-09). Caps in `config/guardrails.yaml` (D-033): `max_read` 50, `max_prefill` 5, `max_pages` 8. Denylist D-060.

No open tasks. Non-blocking open items from GRD-4 (`artifacts/archive/grd-4-report.md`): `open` `AttributeError` seen once (2026-11-09) not reproduced in 5 later runs, root cause not found; 6-URL refusal message names `config/guardrails.yaml` even when the file is missing (cosmetic).

## M5 — Unattended cron run with one-line summary

Status: Closed by D-069 (no scheduler). SUM-1 Done. CRON-1 Superseded. "Applied" means prefilled and ready for review.

### In progress

None.

### Blocked

None.

### Ready

None.

### Done

| ID | Pri | Task | Owner | Depends on | Acceptance | Blocker / Next |
| --- | --- | --- | --- | --- | --- | --- |
| CRON-1 | P3 | Scheduled daily prefill run (installed job, D-051). | Worker | SUM-1 (Done) | Scheduled run completes with no prompt (D-039(D)). | Superseded by D-069: no scheduler; `daily` and `review` run by hand. Job removal: DO runs the `launchctl bootout` and `rm` commands in D-069. History: `data/runs.md`. |

## Pivot — code pipeline, review server, daily command (D-065 to D-068)

Status: In progress (2026-11-23). Decision Owner pivot. Consolidation (D-036 row moves, artifact row consolidation) is out of scope; D-036 untouched (D-066). No scheduler (D-069): `daily` and `review` run by hand; CRON-1 superseded.

### In progress

| ID | Pri | Task | Owner | Depends on | Acceptance | Blocker / Next |
| --- | --- | --- | --- | --- | --- | --- |
| LLM-1 | P1 | `src/greenhouse_apply_assistant/llm.py`: stdlib `urllib` call to OpenCode Zen (`https://opencode.ai/inference/anthropic/v1/messages`, Bearer auth); key from env `OPENCODE_API_KEY` only; model configurable (default `opencode/claude-sonnet-5-5`, D-044); plus one smoke test. | Worker | DO sets `OPENCODE_API_KEY` in local env (not Git) | Missing key fails with a clear message that does not print the key; smoke call returns text; key absent from logs, reports and `data/`. Only the smoke test is added (AGENTS: tests low priority). | Code in progress. Smoke test blocked on DO setting `OPENCODE_API_KEY`. |
| LLM-2 | P1 | Code-written proposals and sanitizer: `propose` (`cli.py`, `propose.py`) writes answers to `open` rows with confidence `high|med|low` in `note`; tailored free responses; resume sanitizer in code (drop email, phone, URL or handle lines; keep street and suite/apt lines, D-050). Payload = sanitized resume plus question rows only. Validator dropped (D-071). | Worker | LLM-1 | Each LLM-written row has a confidence; `config/short_form_answers.md` and `config/answers.md` unchanged; no contact line in payload; no ID, payment or password data sent (D-019, D-050); key never logged; code-written rows are `source=agent` and not bank. | Code in progress; validator and `validate` removed 2026-11-25 (D-071). Depends on LLM-1 for live check. |
| PROMO-1 | P1 | Code promotion on review submit (`promote` logic): decided rows promoted into `config/answers.md` and `config/short_form_answers.md`; matching `data/unknowns.md` rows updated or removed. Per decision only, no batch consolidation (D-066). | Worker | REV-1 (decision file format) | Backup written outside the repo before any write; count check before and after; any mismatch aborts and reports; only decided rows change; no hand edit by DO. | Code in progress. Format agreed with REV-1. |
| REV-1 | P1 | Persistent review server `greenhouse-assistant review-server`: stdlib `http.server`, 127.0.0.1 only, per-run token, Origin and Host check on POST; shows `open` rows needing review (no answer, or medium/low, D-071); DO confirms, edits or skips; on submit writes decisions file and calls PROMO-1 (D-065 item 5, D-066). Lavish and Google Form not used. | Worker | none (rows from LLM-2 for live use) | Serves on 127.0.0.1 only; POST without valid token or Origin/Host is refused; decisions file written; promotion called in code; no agent in between. Started by hand (`review` or `review-server`); no scheduler (D-069). | Code in progress. |
| DOC-1 | P2 | Runbook updates for the pivot: `docs/runbooks/answer-bank.md` (sanitizer in section 2a, review-server plus code promotion in section 4, review-server started by hand in 4a (no scheduler, D-069); consolidate step noted out of scope, D-066), `docs/runbooks/prefill.md` if affected, `docs/flow.md` (single flow incl. `daily`, self-test), and `docs/policy.md` ID-tagged rules for D-065 to D-071. | Worker | LLM-2, PROMO-1, REV-1 | Each runbook names the exact command and config; no key or PII example; policy IDs match DECISIONS.md; D-036 described as untouched; no orchestrator-DAG reference left (D-068). | 2026-11-25 partial: `docs/flow.md` (single flow, self-test) written; README and runbooks de-duplicated to point at it; answer-bank stale `confirmed` text fixed. Second orchestrator removed (D-068); `daily` built (CLI only, dry check via stub; not run live). Open: `docs/policy.md` ID-tagged rules for D-065 to D-068 not reviewed. 2026-11-25 (D-071): `docs/runbooks/validator.md` deleted; sanitizer rules moved to `answer-bank.md` 2a; `policy.md`, `flow.md`, `README.md`, `PLAN.md` updated; ID-tagged D-071 rules added. 2026-11-25 (worker): CLI `selftest` (temp root, LLM steps SKIP without key), `status`, `review` (browser) added; `docs/flow.md` and README self-test/run sections rewritten to these commands; no manual greps/rsync/PYTHONPATH left. |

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
| SUB-1 | P3 | Submit step behind the gate: D-071 answer sources (bank exact, alias or fuzzy; or LLM `high`) plus D-045 conditions 5-8 and 10. Rules: `docs/policy.md`, D-045, D-071. | Worker | SUB-2 (Blocked), Decision Owner approval of the implementation | Offline: a `medium`, `low` or blank answer blocks submit; a `high` LLM answer and a bank answer pass that check; each D-045 condition 5-8 failing in turn blocks submit. Approval prompt fires for submissions 1-3; cap 5 enforced; no click when any condition fails. DO approves before first live submit. | Blocked: implementation not started; on hold per DO (D-059, 2026-11-10): no submit-code work now. DO approval needed before first live submit. DO manual submits do not count toward first-3 approval (D-059). |
| SUB-2 | P3 | Greenhouse security code via Gmail (`one` skill) for the submit step (D-062(1)): newest Greenhouse message only; sender and subject checked; code used once, never stored or logged | Worker | none (access confirmed by D-062) | Returns the code for one submit step; nothing written to disk, logs or tracker; no other Gmail content read. Tested with a stub, not a real code send. | Blocked until the first real submit trigger (or DO-approved test send). Partial (`artifacts/sub-2-email-code.md`): Gmail `operational` via `one`; sender `no-reply@us.greenhouse-mail.io`, subject `Security code for your application to <Company>`. Code-extraction regex untested. Gmail connection `full` access (D-052); read-only needs DO consent in browser; old key `<gmail connection key; see local one config>` stays until DO approves deletion. Next then: run Test steps, record length-only PASS/FAIL. |
| SUB-3 | P3 | Report and tracker after a submit: list every answer used, `bank` (answers.md / legacy confirmed unknowns) or `agent` (LLM answer, with its confidence), agent answers called out (D-045 cond 8, D-071); write `data/runs.md` and `data/applications.md` status `submitted` | Worker | SUB-1 | After a submit, run output lists every answer with bank/agent source; both files updated; no answer text written to `data/runs.md` beyond what D-045 requires (confirm). | Blocked on SUB-1. |

### Ready

| ID | Pri | Task | Owner | Depends on | Acceptance |
| --- | --- | --- | --- | --- | --- |
| L6 | P3 | Trim source (about 2,700 lines at AUD-1, 2026-11-09; target ~1,000); re-measure first | Worker | none | Behaviour unchanged on Verkada and Pure Storage runs; optional. |
| TRK-1 | P2 | Daily status tracking (D-062): read-only `one` Gmail search for Greenhouse/applied-company status emails; update `data/applications.md` status (`rejected` etc.); store nothing else. Gmail auto-update supersedes by-hand status where such an email exists (D-022 as amended by D-064). | Worker | SUB-2 Gmail setup (partial), D-062 | One run updates a known row from a real email; narrow filter; no email content stored. Daily schedule per D-062. |

## Done

Archived in `artifacts/archive/tasks-done.md` (by milestone). Latest: SKIP-1, FIX-1.
