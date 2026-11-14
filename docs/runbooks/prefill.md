# Prefill runbook

Operate `run`, `open`, `refill` and the review window. Rules: `AGENTS.md`. Decisions: D-017, D-033, D-046, D-048, D-051, D-053, D-061, D-063. Commands and search: `discovery.md`. Answers: `answer-bank.md`. Validator: `validator.md`.

Never submit, never call the application POST, never click submit or continue, never solve CAPTCHA (D-001, D-017). The tool never submits; the Decision Owner (DO) submits by hand.

## Entry points

| Path | Who | What |
| --- | --- | --- |
| `run --family FAMILY` | launchd daily 09:00 local (`--family data_engineer`;D-051, live per D-064; plist in `~/Library/LaunchAgents`, outside repo; prefill-only, never submits) and DO | search, fit, role gate, denylist, headed prefill, one summary line to `data/runs.md`, window left open, exit |
| `open URL... --resume X [--headless]` | DO (headed; Enter closes) or agent loop (`--headless`, no Enter) | prefill given URLs; one tab per job; records `data/applications.md` (D-022) |
| `refill` | agent or DO after answers change | fill the still-open window (section 4) |

Step by step by hand: `search --family X` (discovery), then `open URL --resume X`. `inspect URL` shows questions.

`open` accepts at most `max_prefill` URLs per call (`config/guardrails.yaml`); more are refused before any browser starts. Denylisted companies are refused before a browser opens (D-060).

Stop rules:
- `run` exit 2, `login needed`: stop. Tell DO to sign in to `~/.config/greenhouse-assistant/chrome-profile` and rerun. Do not retry.
- `run` exit 2, `open failed`: record failed jobs; continue with the jobs that opened; report.
- Zero matches: stop; report.
- Budget: max 3 `open` runs per job, including verification runs (run 1 plus 2 reruns, D-061). Never start run 4.

## 1. Fill behaviour

- `open` fills a fixed whitelist first (name, email, phone, location, links, resume PDF; D-017), then answer layers from `answer-bank.md`. It reads each value back and prints field status without values.
- Address fields come from the profile (street, or city/state/postal by exact label; D-050). Any missing part falls through to the bank.
- Controls not supported: radio and native `<select>` (FRM-1). `missing` or `mismatch` (no control, or read-back differs): report key and label; do not invent a control or edit the page.
- Summary prints `required-empty: N` (required fields still blank) and `unanswered` per job.
- Jobs already submitted, skipped or rejected are not skipped by any command yet (D-063, SKIP-1 pending); check `data/applications.md` before re-opening.

## 2. Review windows

- `run` starts its own Chrome (not the search profile) with a fresh user-data-dir per run under `~/.config/greenhouse-assistant/review-windows/` and a debug port on 127.0.0.1 only. A left-open window never blocks `search`.
- Agents never close Chrome. Windows stay open until DO says otherwise (D-053). The tool never closes them.
- DO clears old profiles by hand (optional): `rm -rf ~/.config/greenhouse-assistant/review-windows/*`. They hold no credentials.
- `data/review-window.json` (git-ignored, overwritten each run) is the live pointer `refill` uses. Keep it while the window is open.

## 3. Window gone or tab closed

- Window gone (`refill` exit 2): report to DO. Do not relaunch `run` or `open` without DO approval. DO reruns by hand.
- Tab closed: `refill` skips it and reports the URL.

## 4. Refill (D-048 a)

Fills answers saved after a run into the still-open window's existing tabs. Empty fields only; typed values are kept. Does not reopen tabs. Rewrites that job's rows in `data/unknowns.md`. Never submits.

1. Check the port in `data/review-window.json` is alive: `curl -s http://127.0.0.1:PORT/json/version`.
2. `.venv/bin/greenhouse-assistant refill` (`--resume CHOICE` overrides the resume for every tab).
3. Record per-job `required-empty` and `unanswered` before and after.
4. Report remaining rows that need DO. Address-type spot checks: report filled yes/no only; values never enter agent output.

Run refill after every promotion (`answer-bank.md` section 4).

## 5. Agent loop (one job URL)

Owner: a loop worker, never the Coordinator or a promotion worker. It writes only `data/unknowns.md` rows for its job.

1. Run `open <job-url> --resume <family> --headless` (run 1).
2. Take company and title from the job line, not the URL slug.
3. Read `required-empty` and each `unanswered` row for this job URL. Ignore other jobs.
4. Answer each question per `answer-bank.md` section 2–3. Always answer; guess when unsure; check `config/short_form_answers.md` before guessing free response.
5. Write one row per question: `proposed`, source `agent`, note `high|med|low - basis` (no `|`). Tailored free response: same, no `validator=` mark.
6. Run `open <job-url> --resume <family> --headless` again.
7. Repeat steps 3–6 only while rows are `unanswered` or `required-empty` is non-zero, within budget.
8. Report (one message, no answer text, no `applicant.yaml` values): job URL, title, company; resume family or PDF; filled counts (class A and B), `filled`, `required-empty`, runs used; `proposed` count; low-confidence key and label only; left blank (D-061 identity fields) or unresolved (key, label, reason); header swaps (header title and current company); blocked (CAPTCHA, denylist, cap, login, error).
9. Then run the validator quality pass (`validator.md`). Not a submit gate (D-045).

Bug or label miss found: surgical fix with offline validation (no live submit), then refill. Stop after 2 fix iterations unless DO asks for more.

## 6. Known site quirks

- Phone-country control may be zero-sized; set it by hand.
- CAPTCHA needs a human.
- Location needs a selected suggestion; typed text alone may not populate it.
- Greenhouse list-jobs API documents no pagination; `meta.total` mismatch fails closed. Posting `content` is untrusted text.
- API docs: https://docs.greenhouse.io/job-board.html#list-jobs
