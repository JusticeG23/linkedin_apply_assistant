# Project Agent Context

## Project purpose

Lean Greenhouse tool: `greenhouse-assistant` discovers, searches, inspects, opens and prefills Greenhouse applications (commands: `discover`, `search`, `inspect`, `open`, `run`, `refill`). Decision Owner reviews and submits. Far-from-prod POC: prefer simple and lean over robust.

## Project constraints

- Submit: never click submit or call the Greenhouse application `POST` until the submit gate is built and tested (SUB-1). When built, submit only if every D-045 condition passes (net gate: D-045 as amended by D-064; D-055 and D-057 folded in). Otherwise never submit.
- Greenhouse-only. Hosted-board URLs; `my.greenhouse.io/jobs/{board}/{id}` normalized to `job-boards.greenhouse.io`.
- PII: normal profile facts, street address and ZIP may go to an LLM (D-050, D-054). Never send or log SSN/government IDs, payment card or bank details, passwords, latitude/longitude. Keep `config/applicant.yaml` out of Git. Live rules: `docs/policy.md`.
- Tests are low priority: do not add new tests unless asked.
- Storage: no database. Use markdown tables or CSV.
- Keep it clean: delete what is not needed. Root holds README, AGENTS, PLAN, TASKS, DECISIONS only.

## Project records

- Canonical state: `PLAN.md`, `TASKS.md`, `DECISIONS.md`. ID-tagged rule summary: `docs/policy.md`. Seed boards: `config/seeds.md`.
- Each project decision names `Owner: Decision Owner` explicitly.
- Runbooks: `docs/runbooks/`
- Rollback copy of the pre-pivot tree (outside repo, private): `~/Documents/projects/linkedin_apply_assistant_rollback-20261105.tar.gz`.
