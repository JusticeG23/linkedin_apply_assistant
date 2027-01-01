# Project Plan

Last updated: 2026-11-25

## Objective

Lean Greenhouse tool, built in milestones. Open work: `TASKS.md`. Rules: `DECISIONS.md`; ID-tagged summary: `docs/policy.md`.

- **M1.** Search params find postings; open one posting; fill the whole form for human review.
- **M2.** Search params per role family.
- **M3.** Worker agent fills gaps. Unknown question: always answered (guess if unsure), logged in `data/unknowns.md` with confidence `high|med|low` (D-027, D-071). Free response tailored from `config/short_form_answers.md` by header lookup (D-028). Pivot (D-065): proposals and tailoring are written by code via `llm.py`, not by the in-session agent. Validator dropped (D-071).
- **M4.** Guardrails: per-run caps on jobs read and prefilled; company denylist.
- **M5.** Unattended daily prefill run with one-line summary in `data/runs.md`.
- **Pivot (D-065 to D-068, D-071).** Deterministic code pipeline: code-invoked LLM (OpenCode Zen, `OPENCODE_API_KEY`), persistent local review server (`greenhouse-assistant review-server`), per-decision promotion by code, one daily chain `greenhouse-assistant daily` (D-068; the earlier DAG orchestrator is dropped, D-067 superseded). Row consolidation is out of scope; D-036 untouched (D-066). Validator and separate `proposed`/`unanswered` statuses dropped (D-071).

"Applied" means prefilled and ready for review. Submit is not built. Future submit is gated (D-045 as amended by D-064 and D-071): every answer from the bank (exact, alias or fuzzy key) or an LLM answer with `high` confidence; medium, low or blank answers need DO review first; the rest of the gate must pass; otherwise the human submits.

Simplicity first; target about 1,000 lines of source (L6 open).

## In scope

- Commands: `discover SEED_URL [--filter]` (board list; fit with `--filter`); `search` (logged-in search, `--family`); `inspect JOB_URL` (questions; unanswered to `data/unknowns.md`); `open JOB_URL` (headed or headless prefill; `required-empty`; record in `data/applications.md`; wait for Enter; human submits); `run` (prefill in detached headed review windows; exit without Enter; D-046); `refill` (fill empty fields in open review windows from newly saved answers; D-048a); `review-server` (persistent local review page; on submit code promotes decided rows; D-065, D-066).
- Pivot in scope (D-065 to D-068, D-071): `src/greenhouse_apply_assistant/llm.py` (code-invoked LLM via OpenCode Zen, stdlib `urllib`, key from `OPENCODE_API_KEY` only); code writes `open` rows with confidence (`_write_unknowns`, `propose`); resume sanitizer in code; code promotion with backup and count check; `daily` command (D-068): `run`, then LLM propose only if `OPENCODE_API_KEY` is set, then `refill` only if the review window is open; no scheduler (D-069): `daily` and `review` run by hand.
- Answer sources, classes and rules: `docs/policy.md`. Answer bank `config/answers.md`, free response `config/short_form_answers.md` (both ignored).
- Open M3–M5 and pivot work: `TASKS.md`.

## Out of scope

LinkedIn flow, scheduling (D-069), other ATS, multi-step navigation, plan or approval files, queues, database, cross-board search, CAPTCHA or bot-block circumvention, hosted review medium (Lavish, Google Form), row consolidation (D-036 row moves and artifact consolidation; D-036 untouched, D-066). Submit is not built (SUB-1 to SUB-3). Never click submit or call the application POST until the gate is built and passes (D-017, D-045). LLM calls are allowed only from code paths in `llm.py`; agent in-session judgement is not in the loop for pipeline steps (D-065).

## Architecture

`client` (URL parse, public GET) → `discovery` (search, then optional filter via `fit` + `context_rules` + `job_sections`) → `answers` (bank, closest option) → `fill` (profile, controls, readback, scan) → `cli`. Private state: profile YAML, answer bank, criteria YAML. Generated: `data/unknowns.md`, `data/applications.md`, `data/runs.md`.

## Milestone status

| Milestone | Status | Open tasks |
| --- | --- | --- |
| M1 | Done (2026-11-08) | none; per-board answers pending DO (`artifacts/archive/run-1-gaps.md`) |
| M2 | Done (2026-11-08) | none in TASKS; `discover` family targeting not built |
| M3 | In progress (2026-11-13); VAL-2 Superseded 2026-11-25 (D-071); close on DO confirmation | none open. Loop itself Done 2026-11-09 (D-034) |
| M4 | Done (2026-11-09) | none; GRD-4 non-blocking open items in TASKS |
| M5 | Closed (D-069) | SUM-1 Done. CRON-1 superseded: no scheduler; runs are manual `daily` |
| Pivot (D-065 to D-068, D-071) | In progress (2026-11-25) | LLM-1, LLM-2, PROMO-1, REV-1 In progress; DOC-1 In progress; `daily` built (D-068), not run live |

## Acceptance criteria

- M1: `discover` lists postings; `open` fills a chosen posting's whole form, `required-empty` reported; submit never clicked.
- M2: a role-family preset returns a family-specific list on a real board (`search --family`, SRCH-1b, done).
- M3: loop on one board: every unknown has a logged `open` row with confidence; `high` answers are filled before review; medium, low and blank rows are reported for DO review (D-027, D-071). The reviewer-mark acceptance of D-055 is superseded (D-071).
- M4: per-run caps and denylist enforced in code, values from config; independently verified (GRD-4, done).
- M5: superseded by D-069 (no scheduler). Manual `daily` or `run` writes one summary line to `data/runs.md`.
- Pivot: `llm.py` smoke call succeeds with key set and key never logged (LLM-1); every LLM-written row carries a confidence and no contact lines reach the payload (LLM-2); promotion backs up and count-checks (PROMO-1); `review-server` serves on 127.0.0.1 with token and Origin/Host checks (REV-1); `greenhouse-assistant daily` chain: `--help` works; step order and skips per D-068; stops at the first failed step; no submit path; no scheduler (D-069); runbooks match (DOC-1).
- Always: submit never clicked; application POST never called; root holds only README, AGENTS, PLAN, TASKS, DECISIONS.

## Stop condition

Stop when M5 acceptance and pivot acceptance are met, or when a milestone is blocked on a Decision Owner decision (e.g. `OPENCODE_API_KEY` not set; `daily` live verification). A cron run that submits is out of scope unless the open question below is decided. Consolidation work is out of scope (D-066).

## Open questions (Owner: Decision Owner)

- **Does the cron run ever submit?** Status: not decided; default no (prefill only). Interactive submit policy: D-045 as amended by D-064. Email security code via `one`: D-062.
- **Scheduler** (D-069): none. No scheduler; runs are manual; the review server is started by hand. Closed.
- **`OPENCODE_API_KEY`** set in DO's local env (not Git) before LLM-1 smoke test and any LLM step (D-065 item 2).

## Reference

Rollback copy: `~/Documents/projects/linkedin_apply_assistant_rollback-20261105.tar.gz` (HEAD `c798761`; includes `.git`, `config/`, `data/`; private, mode 600). Historical findings: rollback tarball and `artifacts/archive/`. Condensed decision history: `artifacts/archive/decisions-history.md`.
