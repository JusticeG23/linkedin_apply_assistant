# Project Plan

Last updated: 2026-11-07

## Objective

Lean Greenhouse tool: discover jobs on one board, filter by existing fit
criteria, inspect questions, open the apply page prefilled for human review and
submission. Simplicity first; target about 1,000 lines of source.

## In scope

- `discover SEED_URL [--filter] [--out PATH]`: search the seed's board and list
  all open jobs as a markdown table; `--filter` applies existing fit criteria.
- `inspect JOB_URL`: application questions; writes unanswered ones to
  `data/unknowns.md`.
- `open JOB_URL --resume CHOICE [--headless]`: headed Chrome, prefill profile
  fields, phone country, location, resume, and bank-answered questions; scan the
  live form for API-omitted questions; print `required-empty`; record the job in
  `data/applications.md`; wait for Enter. Human submits.
- Answer bank `config/answers.md` (ignored), filled by the agent; closest-option
  matching in code; guesses allowed pre-submit (D-021).

## Out of scope

LinkedIn flow, other ATS, LLM calls from code, multi-step navigation, plan or
approval files, queues, database, cross-board search, auto-submit and email
security code (future, SUB-1), CAPTCHA.

## Architecture

`client` (URL parse, public GET) → `discovery` (search, then optional filter via
`fit` + `context_rules` + `job_sections`) → `answers` (bank, closest option) →
`fill` (profile, controls, readback, scan) → `cli`. Private state: profile YAML,
answer bank, criteria YAML. Generated: `data/unknowns.md`, `data/applications.md`.

## Status

Live smoke runs passed on Verkada and Pure Storage (headed and headless): every
field `ok` or `ok~`, `required-empty: 0`, never submitted. Source is 2,388 lines
(target ~1,000 missed; trim is L6). 92 tests pass. Untested: radio and
native-select questions (FRM-1).

## Acceptance criteria

- Three commands work on real boards; submit is never clicked and the
  application POST is never called.
- Root holds only README, AGENTS, PLAN, TASKS, DECISIONS.

## Stop condition

Met for the POC. Next work is FRM-1 (more control types), L6 (trim), and SEC-1
before any push. Automated submit needs a new decision (SUB-1).

## Reference

Rollback copy: `~/Documents/projects/linkedin_apply_assistant_rollback-20261105.tar.gz`
(HEAD `c798761`; includes `.git`, `config/`, `data/`; private, mode 600).
Historical findings: rollback tarball only.
