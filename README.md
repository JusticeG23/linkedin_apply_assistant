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

## Flow and commands

The end-to-end flow (discover, prefill, propose, review, promote, refill, hand submit) is in `docs/flow.md`, with the Decision Owner's self-test and daily commands at its end.

Command reference, run from the repo root as `.venv/bin/greenhouse-assistant <command>`:

- `discover SEED_URL [--filter]`, `search --family FAMILY`: find postings (read-only).
- `inspect URL`: show one job's questions.
- `run --family FAMILY`: search, fit, prefill matches in windows left open.
- `daily [--family FAMILY]`: `run`, then `propose` only if `OPENCODE_API_KEY` is set, then `refill` only if the window is still open; prints the review URL. Stops at the first failed step. No scheduler (D-069): run by hand.
- `open URL... --resume X [--headless]`: prefill given URLs by hand.
- `refill`: fill answers saved since the run into the open windows.
- `llm-check`, `propose`: LLM steps; need `OPENCODE_API_KEY` (D-065). Model: `models: propose:` in `config/guardrails.yaml` (D-070); `--model` overrides one run.
- `review`: review page, opened in the browser (127.0.0.1:8765). `review-server [--port 8765]`: same server, headless (headless; keep the terminal open). `promote FILE`: code promotion by hand.
- `status`: one screen (queue, last runs, review server, key yes/no, daily job, next step).
- `selftest`: product self-check on a temp root (PASS/FAIL/SKIP per check; LLM checks skip without the key).

The tool never submits.

## Documentation

- `docs/flow.md`: end-to-end flow, `selftest` / `status` / `daily` / `review`.
- `docs/runbooks/discovery.md`: discover, search, families, gates, caps, login.
- `docs/runbooks/prefill.md`: run, open, refill, review windows, stop rules, agent loop.
- `docs/runbooks/answer-bank.md`: answer sources, open queue, propose rules, resume sanitizer, review and promote.
- `config/guardrails.yaml`, `config/denylist.md`, `config/role_families.md`, `config/seeds.md`: data files, documented in the runbooks.
- `AGENTS.md` (project rules), `PLAN.md`, `TASKS.md`, `DECISIONS.md` (decisions, D-xxx).

## Tests

`.venv/bin/pytest -q` (synthetic fixtures only; no live site, no submit).
