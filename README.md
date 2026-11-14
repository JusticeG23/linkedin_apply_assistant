# Greenhouse Apply Assistant

Small CLI that finds jobs on one Greenhouse board, filters them against your
fit criteria, and opens application pages with your basic details prefilled. You
review and submit. The tool never submits.

Greenhouse hosted boards only (`boards.greenhouse.io`, `job-boards.greenhouse.io`;
`my.greenhouse.io` job links are normalized).

## Setup

```sh
.venv/bin/pip install -e .
.venv/bin/python -m playwright install chromium
```

Private, git-ignored: `config/applicant.yaml` (your profile; schema in
`config/applicant.example.yaml`), `config/answers.md`, `config/short_form_answers.md`,
`data/`. Local-only: `config/criteria.yaml`. Tracked config: `guardrails.yaml`,
`context_rules.yaml`, `role_families.md`, `denylist.md`, `seeds.md`.

## Commands

Run from the repo root as `.venv/bin/greenhouse-assistant <command>`.

```sh
# List jobs on the same board as a seed URL (read-only)
greenhouse-assistant discover 'https://boards.greenhouse.io/{board}/jobs/{id}' [--filter]

# Show one job's application questions
greenhouse-assistant inspect 'https://boards.greenhouse.io/{board}/jobs/{id}'

# Open apply page(s) headed; prefill known fields and resume PDF; Enter closes
greenhouse-assistant open 'https://boards.greenhouse.io/{board}/jobs/{id}' --resume data_platform
```

`--resume` takes a role family, a PDF name substring, or a `.pdf` path;
`--resume list` shows the prepared PDFs. `open` takes one or more URLs, one tab
each. Add `--headless` for an unattended run with no Enter wait.

Also:
- `search` (logged-in my.greenhouse.io search) and `run` (search, fit, prefill
  matches in a window left open): `greenhouse-assistant run --family data_engineer` (the scheduled daily run uses the same family).
- `refill`: fills answers saved after a run into the still-open review window.

Review the open tabs and submit by hand. Nothing is submitted by the tool.

## Documentation

- `docs/runbooks/discovery.md`: discover, search, families, gates, caps, login.
- `docs/runbooks/prefill.md`: run, open, refill, review windows, stop rules, agent loop.
- `docs/runbooks/answer-bank.md`: answer sources, unknowns queue, propose rules, review and promote.
- `docs/runbooks/validator.md`: validator quality pass, substitution marks, submit-gate pointer.
- `config/guardrails.yaml`, `config/denylist.md`, `config/role_families.md`, `config/seeds.md`: data files, documented in the runbooks.
- `AGENTS.md` (project rules), `PLAN.md`, `TASKS.md`, `DECISIONS.md` (decisions, D-xxx).

## Tests

`.venv/bin/pytest -q` (synthetic fixtures only; no live site, no submit).
