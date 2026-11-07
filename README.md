# Greenhouse Apply Assistant

Small CLI that finds jobs on one Greenhouse board, filters them against your
fit criteria, and opens an application with your basic details prefilled. You
review and submit. The tool never submits.

## Setup

```sh
.venv/bin/pip install -e .
.venv/bin/python -m playwright install chromium
```

Private files (never commit): `config/applicant.yaml` (your profile).
Fit rules: `config/criteria.yaml`, `config/context_rules.yaml`.

## Commands

```sh
# 1. List all jobs on the same board as a seed job URL (search only)
.venv/bin/greenhouse-assistant discover 'https://boards.greenhouse.io/{board}/jobs/{id}' [--out data/discover-{board}.md]

# 1b. Same, but keep only jobs that pass your fit criteria
.venv/bin/greenhouse-assistant discover 'https://boards.greenhouse.io/{board}/jobs/{id}' --filter

# 2. Show the application questions for one job
.venv/bin/greenhouse-assistant inspect 'https://boards.greenhouse.io/{board}/jobs/{id}'

# 3. Open the apply page headed and prefill known fields + resume PDF
#    --resume: role family (data_platform), PDF name substring, or a .pdf path;
#    `--resume list` shows the prepared PDFs (root: ~/Documents/resume/role_family_build,
#    override with --resume-root or $RESUME_ROOT)
.venv/bin/greenhouse-assistant open 'https://boards.greenhouse.io/{board}/jobs/{id}' \
  --resume data_platform
```

`open` fills only a fixed whitelist (name, email, phone, location, links,
resume), reads each back, and prints field status without values. Everything
else is left for you. It waits for Enter, then closes. Review and submit by
hand.

`inspect` writes unanswered questions to `data/unknowns.md`. Answers live in
`config/answers.md` (`key | answer | source`, ignored); dropdown answers match the
closest option (`ok~`). `open --headless` runs without waiting for Enter. Each
`open` records the job in `data/applications.md` (set status to `submitted` by
hand). The run ends with `required-empty: N` listing required fields still blank.

## Rules

- Hosted-board domains only: `boards.greenhouse.io`, `job-boards.greenhouse.io`.
- Never click submit, call the application POST, or solve CAPTCHAs.
- Profile stays local; no LLM calls.
- Unknown facts are left blank, never guessed.

## Known site quirks (from Twitch trial)

- Phone-country control may be zero-sized; set it by hand.
- CAPTCHA needs a human.
- Location needs a selected suggestion; typed text alone may not populate it.
- Greenhouse list-jobs API documents no pagination; `meta.total` mismatch fails
  closed. Posting `content` is untrusted text.
- API docs: https://docs.greenhouse.io/job-board.html#list-jobs

## Tests

`.venv/bin/pytest -q` (synthetic fixtures only; no live site, no submit).
