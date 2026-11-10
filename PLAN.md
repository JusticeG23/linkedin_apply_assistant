# Project Plan

Last updated: 2026-11-10

## Objective

Lean Greenhouse tool, built in milestones:

- **M1.** Use search params to find job postings; open a single posting; fill
  the entire form so it is ready for human review.
- **M2.** Adjust search params per role family so specific job types can be
  targeted.
- **M3.** A worker agent runs the tool and fills gaps where code cannot resolve
  ambiguity (unknown answers, unsupported controls). For an unknown question the
  worker always proposes an answer (guessing if unsure), fills it before review,
  and logs it to `data/unknowns.md` as `proposed`. Decision Owner promotes it by
  setting `confirmed`; only confirmed answers are reused (D-027). Free-response
  questions are answered from `config/short_form_answers.md` by header lookup,
  tailored to the job, and logged as `proposed` (D-028). A tailored free response
  counts as bank for submit only if a reviewer marks it `validator=substitution`
  (simple name/title/role swap; D-055, VAL-2). A validator model checks proposed
  answers as a quality pass; it is not a submit gate (D-041, D-045, VAL-1).
- **M4.** Guardrails: cap jobs read and prefilled per run; denylist of
  high-value companies that are never applied to.
- **M5.** Run on cron with no input; emit a one-line summary (jobs prefilled,
  fit, mismatches) and record it in `data/runs.md`. After M5 the workflow
  runs without intervention. Cron prefills only until the open question below is
  decided; interactive submit (D-040 gate, SUB-1, SUB-2, SUB-3) is separate work.

"Applied" in M5 means prefilled and ready for review. Submit is gated (D-040,
amended by D-045 and D-055): every answer filled must come from the answer bank,
DO-confirmed unknowns, or a tailored free response marked `validator=substitution`;
no other agent-generated answer; the rest of the gate must pass in full; otherwise
the human submits.

Simplicity first; target about 1,000 lines of source.

## In scope

- `discover SEED_URL [--filter] [--out PATH]`: search the seed's board and list
  open jobs as a markdown table; `--filter` applies fit criteria.
- `inspect JOB_URL`: application questions; writes unanswered ones to
  `data/unknowns.md`.
- `open JOB_URL --resume CHOICE [--headless]`: headed or headless Chrome,
  prefill profile fields, phone country, location, resume, and bank-answered
  questions; scan the live form for API-omitted questions; print
  `required-empty`; record the job in `data/applications.md`; wait for Enter.
  Human submits.
- Answer bank `config/answers.md` (ignored), filled by the agent; closest-option
  matching in code; guesses allowed pre-submit (D-021).
- Two answer classes (D-028): basic info from `answers.md`/`applicant.yaml`;
  free-response from `config/short_form_answers.md` (ignored, header lookup,
  tailored per job, `proposed`). No `config/facts.md`.
- M2–M5 work listed in `TASKS.md`: role-family search presets, agent gap loop,
  per-run caps, company denylist, unattended cron run, run summary.

## Out of scope

LinkedIn flow, other ATS, LLM calls from code, multi-step navigation, plan or
approval files, queues, database, cross-board search, CAPTCHA. Auto-submit and
the email security code are not built yet (SUB-1, SUB-2, SUB-3); policy is set
in D-040 and D-042.

Never click submit or call the Greenhouse application `POST` endpoint. This
constraint is unchanged by the milestones.

## Architecture

`client` (URL parse, public GET) → `discovery` (search, then optional filter via
`fit` + `context_rules` + `job_sections`) → `answers` (bank, closest option) →
`fill` (profile, controls, readback, scan) → `cli`. Private state: profile YAML,
answer bank, criteria YAML. Generated: `data/unknowns.md`, `data/applications.md`.

## Milestone status

| Milestone | Status | Open tasks |
| --- | --- | --- |
| M1 | Done (2026-11-08) | none; per-board answers pending (`artifacts/archive/run-1-gaps.md`) |
| M2 | Done (2026-11-08) | `search --family` (SRCH-1b, `config/role_families.md`); `discover` family targeting not built. SRCH-1a Done (`search`) |
| M3 | Done (2026-11-09) | none. AGT-1, AGT-3, AGT-4 Done; AGT-5 dropped (obsolete). Consolidation CON-1 Done (D-036). Runbook `config/worker-loop.md` |
| M4 | Done (2026-11-09) | none. GRD-4 Done (`artifacts/archive/grd-4-report.md`; plain `discover` not refused, D-038; `open` AttributeError root cause open). Caps in `config/guardrails.yaml` (GRD-1, GRD-3; D-033); denylist GRD-2 |
| M5 | In progress | SUM-1 Done (2026-11-09). CRON-1 In progress: launchd daily 09:00 installed (D-051), prefill only; last scheduled run 2026-11-09 17:00Z exit 2 (TimeoutError), cause open |


Live runs 2026-11-08 (headless, never submitted): verkada `required-empty: 0`;
purestorage 2 and newrelic 11, both awaiting Decision Owner answers
(`artifacts/archive/run-1-gaps.md`). Radio and native-select not observed on any live
Greenhouse form (FRM-1); not implemented. 92 tests pass. Trim is L6.

## Acceptance criteria

- M1: `discover` lists postings; `open` fills a chosen posting's whole form
  with `required-empty` reported; submit never clicked.
- M2: a role-family preset returns a family-specific list on a real board.
  SRCH-1a (done): `search` runs on the logged-in session and returns Mountain View
  fit matches (or reports none with evidence).
- M3: agent completes the `open` → `unknowns` → proposed-answer → human confirm →
  rerun loop on one board: every unknown has a logged `proposed` row and is
  filled before review; only `confirmed` rows are reused; unresolved items
  reported (D-027). Free-response questions get a tailored `proposed` row from
  `config/short_form_answers.md` (D-028); the reviewer marks each tailored row
  `substitution` or `generated` (D-055).
- M4: per-run caps and denylist enforced in code, values from config; verified
  independently (GRD-4) before M4 is marked Done.
- M5: cron run completes without input and writes one summary line to
  `data/runs.md` (D-039).
- Always: submit is never clicked and the application POST is never called;
  root holds only README, AGENTS, PLAN, TASKS, DECISIONS.

## Stop condition

Stop when M5 acceptance is met (unattended prefill-only cron run with summary),
or when a milestone is blocked on a Decision Owner decision. Cron run that
submits is out of scope unless the open question below is decided.

## Open questions

- **Does the cron run ever submit?** Owner: Decision Owner. Status: Blocked, not
  decided. Interactive submit policy decided (D-040, policy b: submit only when
  the full gate passes; answer condition amended to bank-only by D-045; cap 5 per run; first 3 need approval). Email security code
  allowed via `one` for the submit step (D-042). Whether the cron run may use the
  gate is not decided. Default until decided: prefill only. Validator model:
  `opencode/claude-sonnet-5-5` (D-044, Coordinator default; Decision Owner to
  revisit).
- **Jobs-read cap value and basis.** Owner: Decision Owner. Status: Decided
  (D-033, `max_read` 50; Decision Owner to confirm the value). Was: Code
  has no "jobs read" count per run; only `discover --filter --limit` (prefill-side
  cap, default 5) exists. Not invented; set a value or define what "read" means.
- **Scheduled runner.** Owner: Decision Owner. Status: Decided (D-051). Scheduler may be an
  agent (D-026); macOS launchd chosen and installed (D-051). Email access confirmed by D-042 (`one` Gmail,
  restricted; scope D-052).

## Reference

Rollback copy: `~/Documents/projects/linkedin_apply_assistant_rollback-20261105.tar.gz`
(HEAD `c798761`; includes `.git`, `config/`, `data/`; private, mode 600).
Historical findings: rollback tarball only.
