# End-to-end flow

One daily pass from job search to a hand-submitted application. The tool never submits. Rules: `AGENTS.md`, `docs/policy.md`. Step detail: runbooks linked per step.

```mermaid
flowchart LR
  A[discover / search] --> B[run: prefill]
  B --> C[(data/unknowns.md<br/>open)]
  C --> D[propose]
  D --> F[review-server<br/>DO decides rows needing review, Apply]
  F --> G[promote]
  G --> H[refill]
  H --> I[DO reviews window<br/>submits by hand]
```

Write commands (`run`, `refill`, `open`, `propose`, `daily`) share one run lock (`data/.run.lock`, non-blocking): a second one exits at once with code 3 while another is active. `daily` holds it for its whole chain.

`greenhouse-assistant daily` runs B, then D (only if `OPENCODE_API_KEY` is set), then H (only if the window from B is open), and prints the review URL. Steps A (by hand), F and G (on Apply) and I (human) are not part of `daily`.

## Steps

| # | Step | Command | Trigger | Reads | Writes |
| --- | --- | --- | --- | --- | --- |
| A | Find jobs (read-only) | `greenhouse-assistant search --family data_engineer` (logged-in) or `discover SEED_URL --filter` | by hand | `config/criteria.yaml`, `config/guardrails.yaml`, `config/denylist.md` | stdout only |
| B | Prefill matches, leave windows open | `greenhouse-assistant run --family data_engineer` | `daily` step 1; or by hand | `config/applicant.yaml`, resume PDFs, `config/answers.md`, `data/unknowns.md` | `data/applications.md`, `data/unknowns.md` (`open` rows, no answer), `data/runs.md`, `data/review-window.json` |
| C | Open questions queue | written by B | automatic | | `data/unknowns.md` |
| D | Propose answers (LLM) | `greenhouse-assistant propose --family data_engineer` | `daily` step 2 (key set); or by hand | family `resume.md`, `data/unknowns.md`, `config/answers.md`, `config/short_form_answers.md` | `data/unknowns.md` (`open` rows with an answer and `high\|med\|low` in `note`) |
| F | Decide each row needing review | `greenhouse-assistant review` (browser; or `review-server` headless) → Apply | by hand (DO) | `data/unknowns.md` | `data/review/decisions-<ts>.json` |
| G | Promote decisions | `greenhouse-assistant promote data/review/decisions-<ts>.json` | automatic on Apply; or by hand | decisions file, the three files below | `config/answers.md`, `config/short_form_answers.md`, `data/unknowns.md`, `data/backups/<ts>-promote/` |
| H | Fill new answers into open windows | `greenhouse-assistant refill` | `daily` step 3 (only if window open); or by hand | `data/review-window.json`, answer layers | open Chrome tabs (empty fields only), `data/unknowns.md` |
| I | Review and submit | Chrome window from B | human | | the application page (DO clicks submit) |

`daily` = `greenhouse-assistant daily [--family data_engineer]`: one status line per step, one line per propose answer (job id, question, answer, `high\|med\|low`, source), then an end summary (per-step status and counts, open rows needing review, next action, review URL). The first failed step stops the chain with exit 2. Sample tail (illustrative):

```text
propose: job 4482772009 | End date month | May | med | LLM fresh
propose: answered 6 (D-049 rule 0, tailored 2, fresh 4); ...
daily summary (never submits):
  run: ok - jobs prefilled 3 of 4 shown; required-empty 2; unanswered 1
  propose: ok - answered 6 (high 2, med 3, low 1); llm calls 8
  refill: skipped - no open review window from run
  open rows needing review: 9
  next: review 9 rows: `greenhouse-assistant review`, then Apply
  review: http://127.0.0.1:8765/ (up)
```

Propose lines show only questions the LLM or D-049 rule handled; PII and identity fields are never printed. Repeat D–H as needed before I. Per-run caps, denylist and budgets: `docs/runbooks/prefill.md`.

Answer confidence (D-071): a `high` answer from D is filled and kept as an audit row; `med`, `low` or blank answers are left out of the form and need DO review in F.

## Human touchpoints

- **Login:** if B exits `login needed`, sign in to `~/.config/greenhouse-assistant/chrome-profile`, then rerun B. `search` waits up to 10 min for sign-in (status lines on stderr each minute) and closes its window when done; `run`/`daily` never wait, they close the window and stop.
- **CAPTCHA:** solved by the DO in the window; the tool never solves it.
- **Review:** F, decisions on the review page only (Confirm, Change, Skip, Drop), for rows that need review (blank, medium or low).
- **Submit:** I, by hand. Nothing in the tool clicks submit.

## Runbooks (details per step)

- A: `docs/runbooks/discovery.md`
- B, H: `docs/runbooks/prefill.md`
- C–G: `docs/runbooks/answer-bank.md` (includes propose, sanitizer and review-server, started by hand)

## Self-test, status, daily (Decision Owner)

Run from the repo root with `.venv/bin/greenhouse-assistant <command>`. Keep `OPENCODE_API_KEY` in your shell only (never in a file or in Git).

```sh
.venv/bin/greenhouse-assistant selftest   # temp root only: PASS/FAIL/SKIP per check; no live site, no submit
.venv/bin/greenhouse-assistant status     # one screen: queue, last runs, review server, key yes/no, daily job, next step
.venv/bin/greenhouse-assistant review     # review page opens in the browser (127.0.0.1:8765); Confirm/Change, then Apply
.venv/bin/greenhouse-assistant daily      # the real pass: opens live Greenhouse windows (not a check; never submits)
```

`selftest` skips the LLM checks (llm-check, propose) when `OPENCODE_API_KEY` is unset; it still exercises the review page, bad-token refusal, promotion, backup and re-promote. It exits 1 on any FAIL and never touches `data/` or `config/`. `daily` skips propose without the key.

No scheduler (D-069): `daily` and `review` are started by hand. Keep the `review` terminal open while reviewing.


Then the flow in the real queue: review open rows on the review page, Apply, `refill` (or let `daily` run it), review the window, submit by hand.
