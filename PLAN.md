# Project Plan

Last updated: 2026-11-13

## Objective

Lean Greenhouse tool, built in milestones. Open work: `TASKS.md`. Rules: `DECISIONS.md`; ID-tagged summary: `docs/policy.md`.

- **M1.** Search params find postings; open one posting; fill the whole form for human review.
- **M2.** Search params per role family.
- **M3.** Worker agent fills gaps. Unknown question: always proposed (guess if unsure), filled before review, logged `proposed` in `data/unknowns.md`; only DO-confirmed answers are reused (D-027). Free response tailored from `config/short_form_answers.md` by header lookup, logged `proposed` (D-028).
- **M4.** Guardrails: per-run caps on jobs read and prefilled; company denylist.
- **M5.** Unattended daily prefill run with one-line summary in `data/runs.md`.

"Applied" means prefilled and ready for review. Submit is not built. Future submit is gated (D-045 as amended by D-064): every answer from the bank, DO-confirmed unknowns, or a tailored free response marked `validator=substitution`; no other agent-generated answer; the rest of the gate must pass; otherwise the human submits.

Simplicity first; target about 1,000 lines of source (L6 open).

## In scope

- Commands: `discover SEED_URL [--filter]` (board list; fit with `--filter`); `search` (logged-in search, `--family`); `inspect JOB_URL` (questions; unanswered to `data/unknowns.md`); `open JOB_URL` (headed or headless prefill; `required-empty`; record in `data/applications.md`; wait for Enter; human submits); `run` (prefill in detached headed review windows; exit without Enter; D-046); `refill` (fill empty fields in open review windows from newly saved answers; D-048a).
- Answer sources, classes and rules: `docs/policy.md`. Answer bank `config/answers.md`, free response `config/short_form_answers.md` (both ignored).
- Open M3–M5 work: `TASKS.md`.

## Out of scope

LinkedIn flow, other ATS, LLM calls from code, multi-step navigation, plan or approval files, queues, database, cross-board search, CAPTCHA or bot-block circumvention. Submit is not built (SUB-1 to SUB-3). Never click submit or call the application POST until the gate is built and passes (D-017, D-045).

## Architecture

`client` (URL parse, public GET) → `discovery` (search, then optional filter via `fit` + `context_rules` + `job_sections`) → `answers` (bank, closest option) → `fill` (profile, controls, readback, scan) → `cli`. Private state: profile YAML, answer bank, criteria YAML. Generated: `data/unknowns.md`, `data/applications.md`, `data/runs.md`.

## Milestone status

| Milestone | Status | Open tasks |
| --- | --- | --- |
| M1 | Done (2026-11-08) | none; per-board answers pending DO (`artifacts/archive/run-1-gaps.md`) |
| M2 | Done (2026-11-08) | none in TASKS; `discover` family targeting not built |
| M3 | In progress (2026-11-13) | VAL-2 Ready (reviewer marks on tailored rows, D-055). Loop itself Done 2026-11-09 (D-034) |
| M4 | Done (2026-11-09) | none; GRD-4 non-blocking open items in TASKS |
| M5 | In progress | SUM-1 Done. CRON-1 In progress: launchd daily 09:00 prefill-only live (D-051, D-064) |

## Acceptance criteria

- M1: `discover` lists postings; `open` fills a chosen posting's whole form, `required-empty` reported; submit never clicked.
- M2: a role-family preset returns a family-specific list on a real board (`search --family`, SRCH-1b, done).
- M3: loop on one board: every unknown has a logged `proposed` row and is filled before review; only `confirmed` rows reused; unresolved items reported (D-027). Each tailored free-response row carries one reviewer mark, `substitution` or `generated` (D-055).
- M4: per-run caps and denylist enforced in code, values from config; independently verified (GRD-4, done).
- M5: scheduled run completes without input and writes one summary line to `data/runs.md` (D-039, D-051).
- Always: submit never clicked; application POST never called; root holds only README, AGENTS, PLAN, TASKS, DECISIONS.

## Stop condition

Stop when M5 acceptance is met (unattended prefill-only run with summary), or when a milestone is blocked on a Decision Owner decision. A cron run that submits is out of scope unless the open question below is decided.

## Open questions (Owner: Decision Owner)

- **Does the cron run ever submit?** Status: not decided; default no (prefill only). Interactive submit policy: D-045 as amended by D-064. Email security code via `one`: D-062.
- **Validator model** `opencode/claude-sonnet-5-5` (D-044, Coordinator default). DO may revisit.
- **SKIP-1 go-ahead:** approve job-id key and scope (`discover`, `run`, `open`) so SKIP-1 can start (D-063).

## Reference

Rollback copy: `~/Documents/projects/linkedin_apply_assistant_rollback-20261105.tar.gz` (HEAD `c798761`; includes `.git`, `config/`, `data/`; private, mode 600). Historical findings: rollback tarball and `artifacts/archive/`. Condensed decision history: `artifacts/archive/decisions-history.md`.
