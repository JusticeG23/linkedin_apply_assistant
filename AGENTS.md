# Project Agent Context

## Project purpose

Lean Greenhouse tool: `greenhouse-assistant` has three commands. `discover`
lists same-board jobs that pass local fit criteria. `inspect` shows one job's
questions. `open` opens the apply page headed and prefills known profile
fields. Decision Owner reviews and submits. Project is a far-from-prod POC:
prefer simple and lean over robust.

## Project constraints

- Never click submit or call the Greenhouse application `POST` endpoint.
- Greenhouse-only. Hosted-board URLs; `my.greenhouse.io/jobs/{board}/{id}` is
  normalized to `job-boards.greenhouse.io`.
- Unknown facts are never guessed; leave them blank for the human.
- PII: sharing normal profile facts with an LLM is fine (name, email, city,
  employer, etc.). Never send street address, SSN/government IDs, payment card
  or bank details, passwords, or similar. Keep `config/applicant.yaml` out of Git.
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
