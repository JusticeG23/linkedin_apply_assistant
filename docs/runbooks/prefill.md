# Prefill runbook

Operate `run`, `open`, `refill` and the review window. Rules: `AGENTS.md`. Decisions: D-017, D-033, D-046, D-048, D-051, D-053, D-061, D-063, D-065. Commands and search: `discovery.md`. Answers, propose, sanitizer and review: `answer-bank.md`. Whole flow: `docs/flow.md`. `run` stays prefill-only with no LLM call (D-065).

Never submit, never call the application POST, never click submit or continue, never solve CAPTCHA (D-001, D-017). The tool never submits; the Decision Owner (DO) submits by hand.

## Entry points

| Path | Who | What |
| --- | --- | --- |
| `run --family FAMILY` | DO, by hand; `daily` runs it first (D-068; no scheduler, D-069) | search, fit, role gate, denylist, headed prefill, one summary line to `data/runs.md`, window left open, exit |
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
- Summary prints `required-empty: N` (required fields still blank) and `unanswered` per job (questions not answered in the form this run; written to `data/unknowns.md` as `open`).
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

Run refill after every promotion (`answer-bank.md` section 3c).

## 5. Single-job loop (one job URL; D-065)

Whole-pipeline order: `docs/flow.md`. This is the same steps for one URL, by hand. No agent writes rows; code does the proposals and the quality pass. The Coordinator or DO runs these commands and reports.

1. `open <job-url> --resume <family> --headless` (take company and title from the job line, not the URL slug).
2. `propose --family <family> --job <job-url>` (`answer-bank.md` section 2; cap `max_llm_calls`).
3. `open <job-url> --resume <family> --headless` again, so the proposals fill the form.
4. Repeat 2–3 only while rows are blank `open` or `required-empty` is non-zero, within the run budget.
5. Check confidence on the new rows (`high|med|low` in `note`). `high` answers are used; `med`, `low` and blank rows need DO review on the review page (D-071).
6. Report (one message, no answer text, no `applicant.yaml` values): job URL, title, company; resume family or PDF; filled counts; `required-empty`; runs used; answered count by confidence; low or medium-confidence key and label only; left blank (D-061 identity fields, PII) or unresolved (key, label, reason); header swaps (header title and current company); blocked (CAPTCHA, denylist, cap, login, LLM error).

Bug or label miss found: surgical fix with offline validation (no live submit), then refill. Stop after 2 fix iterations unless DO asks for more.

## 6. Known site quirks

- Phone-country control may be zero-sized; set it by hand.
- CAPTCHA needs a human.
- Location needs a selected suggestion; typed text alone may not populate it.
- Greenhouse list-jobs API documents no pagination; `meta.total` mismatch fails closed. Posting `content` is untrusted text.
- API docs: https://docs.greenhouse.io/job-board.html#list-jobs
