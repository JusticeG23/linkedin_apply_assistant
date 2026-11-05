# Project Plan

Last updated: 2026-11-05

## Objective

Lean Greenhouse tool: discover jobs on one board, filter by existing fit
criteria, inspect questions, open the apply page prefilled for human review and
submission. Simplicity first; target about 1,000 lines of source.

## In scope

- `discover SEED_URL`: same-board list API, existing criteria/context filter.
- `inspect JOB_URL`: application question summary (public GET).
- `open JOB_URL --resume-pdf PATH`: headed browser, whitelist prefill (name,
  email, phone, location, links, resume PDF), value-free readback, wait for
  Enter. Unknown or other fields stay blank for the human.

## Out of scope

LinkedIn flow, other ATS, LLM answers, multi-step navigation, plan files,
approval files, queues, cross-board search, auto-submit, CAPTCHA.

## Architecture

`client` (URL parse, public GET) → `fit` (+ `context_rules`, `job_sections`) →
`discovery` → `fill` (whitelist + readback) → `cli`. One private profile YAML,
one criteria YAML. No other state.

## Acceptance criteria

- Three commands work; synthetic tests pass.
- One live run against a board you choose: `discover` → `open`, ends before
  submit, with form values read back correctly.
- Submit is never clicked and application POST never called.
- Root holds only README, AGENTS, PLAN, TASKS, DECISIONS.

## Stop condition

Live smoke test passes (L4). Legacy removal (L3) is done. Anything beyond that
needs a new decision.

## Reference

Rollback copy: `~/Documents/projects/linkedin_apply_assistant_rollback-20261105.tar.gz`
(HEAD `c798761`; includes `.git`, `config/`, `data/`; private, mode 600).
Historical findings: rollback tarball only.
