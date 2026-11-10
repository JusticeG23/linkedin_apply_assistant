# Project Agent Context

## Project purpose

Lean Greenhouse tool: `greenhouse-assistant` has three commands. `discover`
lists same-board jobs that pass local fit criteria. `inspect` shows one job's
questions. `open` opens the apply page headed and prefills known profile
fields. Decision Owner reviews and submits. Project is a far-from-prod POC:
prefer simple and lean over robust.

## Project constraints

- Submit policy (D-040, Owner: Decision Owner): never click submit or call the Greenhouse application `POST` endpoint unless ALL submit-gate conditions in D-040 pass (every answer from the answer bank or DO-confirmed rows, no agent-generated answers; required-empty 0, fit and denylist pass, per-run cap, first 3 submissions approved by Decision Owner). Submit is not implemented yet; until it is, never submit.
- Greenhouse-only. Hosted-board URLs; `my.greenhouse.io/jobs/{board}/{id}` is
  normalized to `job-boards.greenhouse.io`.
- PII: sharing normal profile facts with an LLM is fine (name, email, city,
  employer, street address, ZIP, etc.; D-050). Never send SSN/government IDs,
  payment card or bank details, passwords, latitude/longitude, or similar.
  Keep `config/applicant.yaml` out of Git.
- Tests are low priority: do not add new tests unless asked.
- Storage: no database. Use markdown tables or CSV when something must be saved.
- Keep it clean: delete what is not needed; avoid new abstractions and root clutter.
  Root holds README, AGENTS, PLAN, TASKS, DECISIONS only.

## Project records

- Canonical state: `PLAN.md`, `TASKS.md`, `DECISIONS.md`. Reusable seed boards:
  `config/seeds.md`.
- Each project decision names `Owner: Decision Owner` explicitly.
- Rollback copy of the pre-pivot tree (outside repo, private):
  `~/Documents/projects/linkedin_apply_assistant_rollback-20261105.tar.gz`.
