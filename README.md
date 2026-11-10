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
Per-run caps: `config/guardrails.yaml` (tracked; see Guardrails below).

## Running it yourself

Run from the repo root as `.venv/bin/greenhouse-assistant ...`.

Option A, one command (unattended, Mountain View):

```sh
.venv/bin/greenhouse-assistant run --family data_platform
```

It searches the family's keywords, opens the matches in a headed Chrome window, prefills them, prints one summary line, and appends a row to `data/runs.md`. The process then exits; Chrome stays open with one tab per prefilled job for you to review (hours later is fine). Nothing is submitted. Caps come from `config/guardrails.yaml`: 50 read, 5 prefilled, 8 pages. Omit `--family` to search "Software Engineer". Optional: `--resume NAME`, `--limit N`, `--max-read N`, `--pages N`. The first search may need you to sign in at the Chrome profile `~/.config/greenhouse-assistant/chrome-profile`. The summary shows `required-empty` and `unanswered` gaps.

Left-open windows: `run` starts its own Chrome (not the search profile) with a fresh user-data-dir per run under `~/.config/greenhouse-assistant/review-windows/`, and a debugging port on 127.0.0.1 only. So a window left open never blocks `search`, and each run gets its own window. Review the tabs, submit by hand if you choose, then close the window. Quit it with Cmd-Q or close it normally; afterwards `rm -rf ~/.config/greenhouse-assistant/review-windows/*` to clear the old profiles (optional; they hold no credentials).

Refill the open window: after you answer unknowns (see Unknown answers), run `.venv/bin/greenhouse-assistant refill`. It attaches to the window the last `run` left open (recorded in `data/review-window.json`, git-ignored, overwritten each run), fills each job's existing tab with the current answers, and fills only empty fields so anything you typed stays. It does not reopen tabs (a tab you closed is skipped and reported), rewrites that job's rows in `data/unknowns.md`, prints `required-empty` and `unanswered` per job, and leaves the window open. If the window is gone it exits 2 and says so; then run `run` again or `open URL`. `refill --resume CHOICE` overrides the resume for every tab. Never submits.

Option B, step by step:

```sh
.venv/bin/greenhouse-assistant search --family data_platform   # --family list shows families
.venv/bin/greenhouse-assistant open JOB_URL --resume data_platform   # headed; Enter closes
.venv/bin/greenhouse-assistant open JOB_URL --resume data_platform --headless   # unattended
.venv/bin/greenhouse-assistant inspect JOB_URL
```

Gaps, via an agent: ask an agent to run the full prefill cycle per `config/agent-sop.md`, or the worker loop on a URL per `config/worker-loop.md` (section 1). It runs `open --headless`, writes `proposed` rows to `data/unknowns.md`, reruns (max 3 `open` runs per job), and reports leftovers. You review the rows and promote good ones to `confirmed` (see Unknown answers). Only `confirmed` rows are reused across jobs.

Review and submit: run `open JOB_URL --resume FAMILY` headed, review the form, and click submit yourself. The tool never submits.

## Commands

```sh
# 1. List all jobs on the same board as a seed job URL (search only)
.venv/bin/greenhouse-assistant discover 'https://boards.greenhouse.io/{board}/jobs/{id}' [--out data/discover-{board}.md]

# 1b. Same, but keep only jobs that pass your fit criteria and are not on the
#     company denylist (config/denylist.md); at most --limit N matches (default
#     max_prefill 5), reading at most --max-read N postings (default max_read 50)
.venv/bin/greenhouse-assistant discover 'https://boards.greenhouse.io/{board}/jobs/{id}' --filter [--limit N] [--max-read N] [--out PATH]

# 1c. Logged-in search on my.greenhouse.io (read-only; needs your login once).
#     Default query "Software Engineer", location "Mountain View, CA" (the only
#     supported search location for now). The server gets the same location-picker
#     params the site sends (lat/lon, radius search); the tool keeps job-boards rows,
#     then applies fit criteria (location from config/criteria.yaml, D-031; role
#     terms gate, D-029), drops denylisted companies, and returns at most --limit N
#     matches (default max_prefill 5). Reading stops at --max-read N postings
#     (default max_read 50). --limit raises the cap, e.g. `search --limit 50`.
.venv/bin/greenhouse-assistant search [--query Q] [--family NAME] [--location "Mountain View, CA"] \
  [--pages N (default max_pages 8)] [--limit N] [--max-read N] [--out PATH] [--resume-root PATH]
#     Role gate (D-032): a title must contain an `allowed_role_terms` entry and
#     no `reject_role_terms` entry; misses show as `criteria_unmatched:role.include`.
#     With --family, that family's keywords count as extra allowed title terms.
#     --family NAME: a role-family dir under the resume root (e.g. data_platform);
#     its keywords come from config/role_families.md (one row per family, e.g.
#     `| data_platform | Data Platform |`). `--family list` prints the families
#     and their rows. A family with no row is refused (add one). The run prints
#     which PDF `open --resume NAME` would use. --query overrides the keywords.

# 1d. Unattended run (M5, D-039): `search` with the same query rules (`--family NAME`
#     searches that family's keywords from config/role_families.md; no --family searches
#     "Software Engineer"), then headed `open` of the matches (max_prefill cap). Never
#     submits; no Enter wait. The process exits; the Chrome window stays open with one tab
#     per prefilled job (see "Running it yourself"). Appends one row to data/runs.md
#     (ignored) and prints the same line. Example line:
#     `2026-11-10 09:00Z Data Platform Engineer: read 50, matched 5, prefilled 5, mismatches 0, required-empty 0, unanswered 3, stopped max_prefill`
#     Resume: --resume NAME (default: --family). Failure (bad resume root, missing
#     profile, open error): exit 2 and a row with notes. Sign-in needed: no wait;
#     prints `login needed`, exit 2, row notes `login needed` (login path tested by
#     simulation only). Exit 2 also if any job fails to open (summary row still written).
.venv/bin/greenhouse-assistant run --family data_platform [--resume NAME] [--limit N] [--max-read N] [--pages N]

# 2. Show the application questions for one job
.venv/bin/greenhouse-assistant inspect 'https://boards.greenhouse.io/{board}/jobs/{id}'

# 3. Open the apply page headed and prefill known fields + resume PDF
#    --resume: role family (data_platform), PDF name substring, or a .pdf path;
#    `open URL --resume list` shows the prepared PDFs (root: ~/Documents/resume/role_family_build,
#    override with --resume-root or $RESUME_ROOT); a URL is required
.venv/bin/greenhouse-assistant open 'https://boards.greenhouse.io/{board}/jobs/{id}' \
  --resume data_platform
#    Several jobs: one headed window, one tab per job, one Enter to close.
#    Give --resume once (applies to all) or once per URL, in order.
.venv/bin/greenhouse-assistant open 'https://boards.greenhouse.io/{board}/jobs/{id1}' 'https://boards.greenhouse.io/{board}/jobs/{id2}' --resume data_platform
```

`open` fills only a fixed whitelist (name, email, phone, location, links,
resume), reads each back, and prints field status without values. Everything
else is left for you. It waits for Enter, then closes. Review and submit by
hand. `open` accepts at most `max_prefill` URLs per call (default 5); more are
refused with a message, before any browser starts.

## Guardrails

`config/guardrails.yaml` (tracked) sets the per-run caps:

| key | default | applies to |
| --- | --- | --- |
| `max_read` | 50 | postings given a fit evaluation (detail fetch when needed) in `search` and `discover --filter` |
| `max_prefill` | 5 | matches kept by `search` and `discover --filter`; also URLs per `open` call |
| `max_pages` | 8 | `search` result pages (about 12 jobs each; 3 s apart) |

Reading stops at `max_read` or as soon as `max_prefill` matches are found,
whichever comes first. Denylisted companies are refused without a read. Each
`search` or `discover --filter` run ends with a summary such as
`read 10/10 (max_read), matched 2, shown 2 (max_prefill 5), stopped: max_read`
(`stopped` is `max_read`, `max_prefill`, or `exhausted` when every posting was
read). Flags `--max-read`, `--limit` and `--pages` override the file for one run.
Missing file or key falls back to the defaults above. Denylist: see below.

`search` location: plain `location=` text is ignored by the server; the site's
location picker sends `location` plus `lat`, `lon`, `location_type`,
`country_short_name`, `state_short_name` (captured 2026-11-08). Other cities need
the same params from a geocode lookup (SRCH-1b).

`search` login: it uses a persistent Chrome profile at
`~/.config/greenhouse-assistant/chrome-profile` (outside the repo). If the window
shows sign-in, log in there yourself; the tool waits up to 10 minutes, then
continues. The tool never reads or stores your password or email code. Requests
are read-only and 3 s apart. `search` never applies, saves, or submits. Fallback:
`discover` (seed board, public API, no login) is unchanged.

Role families: `config/role_families.md` is tracked (no personal data). Keywords
are one query per family. Without `--family`, `search` keeps the default
"Software Engineer".

Search location (D-031): the server search is radius-based around Mountain View,
and the client no longer drops rows by city. `config/criteria.yaml`
`allowed_locations` and `hybrid_allowed_locations` decide location through fit.
For `search` rows, fit sees the listed locations together with the board's
primary location, so a row listed at an allowed city is not rejected only because
its primary location is "Remote, US" (EarnIn 8335461; see
`artifacts/archive/srch-1b-families.md`). `discover --filter` still uses the board API
location only.

Company denylist: `config/denylist.md` (one `- Company` per line; `(alias)` adds a
second name). Matching ignores case, punctuation and Inc/LLC suffixes. `discover
--filter` skips denylisted boards; `open` refuses them before opening a browser.

Unknown questions are logged to `data/unknowns.md` (see Unknown answers below).
Supported controls: text,
textarea, dropdown (react-select combobox), checkbox groups. Radio and native
`<select>` are not supported (not seen on any live Greenhouse form). Basic answers live in
`config/answers.md` (`key | answer | source`, ignored); free-response answers live
in `config/short_form_answers.md` (ignored, one `### Q:` header per question; the
worker tailors the matching answer per job, M3 planned). Dropdown answers match the
closest option (`ok~`). A question filled from a fuzzy (not exact or alias) bank key
reports `ok~bank` in `open`; `inspect` prints the count as `via fuzzy bank`. Fuzzy keys need
symmetric token coverage (>= half of both question and key tokens, key at most 1.5x the question),
so a generic question cannot fill from a long office- or company-specific key. Such a fill is not
bank for the submit gate until reviewed. `open --headless` runs without waiting for Enter. Each
`open` records the job in `data/applications.md` (set status to `submitted` by
hand). The run ends with `required-empty: N` listing required fields still blank.
Hard rule (D-049, `answers.py` `employment_history_option`, applied first in `cli._plan`): employment-history questions about one named company are answered No, Amazon/AWS Yes, before any bank layer.

## Unknown answers

`data/unknowns.md` (ignored; markdown table, one row per job URL + question).
`inspect` and `open` merge rows; other jobs' rows are kept.

Columns: `status | job | id | key | label | type | required | options | answer | source | note`

- `status`: `unanswered` (no answer yet), `proposed` (worker's guess, not
  reused for other jobs), `confirmed` (reused on any job).
- `source`: `api` (Greenhouse API question), `page` (live form scan), `agent`
  (worker wrote the row), `you` (you typed it).
- `note`: worker confidence (`high` / `med` / `low`) and basis.

Fill priority when a question is asked: (1) `config/answers.md` bank, (2)
`confirmed` rows for any job with the same key, (3) `proposed` or `confirmed`
rows for this job URL. Other jobs' `proposed` rows are never used.

Decision Owner promotes an answer: edit its `answer` cell, then set `status` to
`confirmed`. Rows stay in `data/unknowns.md` until consolidation. Consolidation
(D-036, `config/worker-loop.md` section 6) runs at a milestone close: `confirmed` rows move
to `config/answers.md` (`key | answer | source`, source `you`; conflicts reported,
not silently overwritten) and are removed from `unknowns.md`; `proposed` rows
stay until confirmed. Workers edit rows in place and never copy them mid-work.

Worker loop (M3): `config/worker-loop.md` (tracked runbook; budget, question rules, validator step, consolidation). Validator (D-041, D-044): each `proposed` row is checked by `opencode/claude-sonnet-5-5`; note gets `validator=accept|revised|flag`. Submit gate (D-040) is not implemented; the tool never submits.

## Rules

- Hosted-board domains only: `boards.greenhouse.io`, `job-boards.greenhouse.io`.
- Never click submit, call the application POST, or solve CAPTCHAs.
- Profile stays local; no LLM calls.
- Unknown answers: the M3 worker proposes one (logged `proposed` in
  `data/unknowns.md`); only `confirmed` rows are reused (D-027, D-028).

## Known site quirks (from Twitch trial)

- Phone-country control may be zero-sized; set it by hand.
- CAPTCHA needs a human.
- Location needs a selected suggestion; typed text alone may not populate it.
- Greenhouse list-jobs API documents no pagination; `meta.total` mismatch fails
  closed. Posting `content` is untrusted text.
- API docs: https://docs.greenhouse.io/job-board.html#list-jobs

## Tests

`.venv/bin/pytest -q` (synthetic fixtures only; no live site, no submit).
