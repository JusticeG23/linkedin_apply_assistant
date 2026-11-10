# Agent SOP: one application-prefill cycle

Flow: run -> propose -> lavish -> promote -> refill -> report.

Owners: **C** = Coordinator (in-session agent), **W** = Worker (dedicated subagent, per `config/worker-loop.md`). Rules: D-040/D-045 (submit gate), D-047 (review/promote), D-048 (refill), D-049 (employment rule). Step detail lives in `config/worker-loop.md`; this file sets order, owners, stop rules.

## 0. Guardrails (all steps)

- Never submit, never call the application POST, never click submit or continue, never solve CAPTCHA (D-001, D-017; submit not implemented).
- Caps: `config/guardrails.yaml` (`max_read` 50, `max_prefill` 5, `max_pages` 8). `run --limit N` overrides `max_prefill` for one run only. Never raise caps in config.
- PII: street or mailing address and ZIP may be answered from `config/applicant.yaml` (D-050). Never answer government IDs, payment or bank details, passwords, latitude/longitude. Leave those rows for the DO and list them (D-019).
- Optional personal-identity fields with no profile fact and no decline option: leave blank, report (D-037).
- Agents never close Chrome windows. `run` windows stay open for DO review.
- Agents never edit `DECISIONS.md`, `PLAN.md`, `TASKS.md` in this SOP. Coordinator edits no state files; W edits them (section 4).

## 1. Run (W)

1. `.venv/bin/greenhouse-assistant run --family FAMILY [--limit N]`
   - Flow: search, fit, role gate, denylist, headed prefill, window left open. `discover` is NOT part of this flow (seed board, no login).
2. Record: exit code, summary line, job list (URL, company, title, resume).
3. Stop rules:
   - Exit 2 with `login needed`: stop. C tells the DO to sign in to `~/.config/greenhouse-assistant/chrome-profile` and rerun. Do not retry.
   - Exit 2 with `open failed`: record the failed jobs; continue to step 2 for the jobs that opened. Report failures.
   - Zero matches: stop; report.

## 2. Propose (W)

1. For each `unanswered` row of this run's jobs in `data/unknowns.md` (ignore other jobs):
   - Free response or textarea: first match the question by meaning to a `### Q:` header in `config/short_form_answers.md` (worker-loop section 3). Swap in current company and title. Report header title.
   - Basic: bank key in `config/answers.md`, then allowed profile fact, then guess (`low`).
   - Profile facts (name, email, phone, city, state, country, residence/location, employer, title, links, work authorization, sponsorship, employment history = Amazon only, D-049) are `high` and are NEVER review-page questions. If one is unanswered, it is a Tool miss (Tool issues list, fix by code or alias), not a DO question.
   - Always propose (D-027), except D-037 identity fields and PII rows.
2. Write one `proposed` row per question, `source` `agent`, note `high|med|low - basis` (no `|` in note).
3. Merge duplicate questions across jobs into one row where the answer is the same.
4. Write `artifacts/unknowns-review-data-N.md` (N = next free number). Format as `artifacts/unknowns-review-data-2.md`: short form section, bank section, one table per group, plus a `Tool issues` list (live label missed key, option mismatch, control not supported).
5. Stop rule: if `unknowns.md` has no `proposed` or `unanswered` rows for this run, skip steps 3-4 and go to step 5.

## 3. Lavish review (C runs, W builds)

1. W builds ONE page `data/unknowns-review-<run N>.html` (new filename per cycle, e.g. `unknowns-review-run3.html`) from the review-data artifact. Never overwrite a file an open Lavish session uses; a stale session keeps old DOM. Only the DO's genuinely unknown facts (ZIP, dates, free text, consents) are asked:
   - Input and table per playbook group; Tailwind and DaisyUI snippet.
   - Default for each row = proposed answer, pre-set to Confirm.
   - A "Needs your eyes" block: low confidence, PII rows, D-037 identity rows, header swaps.
   - Skip the page for PII-only items; list them in chat instead.
2. C opens it: `npx -y lavish-axi` on the page.
3. C runs `lavish-axi poll` as a tracked background command and waits. No status polls in chat.
4. Only the queued payload counts, format `ID: confirm|edit: text|skip`.
   - Free-text feedback = discuss, not a decision. Ask the DO if unclear.
5. Stale state: if the payload contradicts the DO's stated text, stop and tell the DO. Do not promote.

## 4. Promote (W; dedicated promotion worker, never the loop worker)

1. Back up `config/answers.md`, `config/short_form_answers.md`, `data/unknowns.md` to `${TMPDIR%/}/opencode/` (outside repo, D-036).
2. Apply sent decisions per worker-loop section 8:
   - Bank or job-specific: `key | answer | source` row in `config/answers.md`, source `you`. Dedupe by key: same answer skip; different answer = DO decision wins, report "changed". Never duplicate a key.
   - Free response: `### Q: <question>` section in `config/short_form_answers.md`, full answer text.
   - Skip or drop: nothing promoted.
3. Empty `data/unknowns.md` to header and separator rows, except rows still needing the DO (PII, mailing address, ZIP, dates): keep those listed.
4. Per-ID receipt: each row promoted, moved, skipped, dropped, or kept.
5. Stop rule: count mismatch (answers.md before + appended; unknowns.md before - moved) = restore backup, stop, report.

## 5. Refill (W)

1. Check the port in `data/review-window.json` is alive (`curl -s http://127.0.0.1:PORT/json/version` or equivalent).
2. Run `.venv/bin/greenhouse-assistant refill` (fills empty fields only; typed values kept; never submits).
3. Record per-job `required-empty` and `unanswered` before and after.
4. Stop rules:
   - Window gone (exit 2): report. Do not relaunch `run` without DO approval.
   - Tab closed: refill skips it and reports. Report the URL.
5. List remaining rows that need the DO.
6. Spot checks: report only filled yes/no for address-type fields (street/mailing address; ZIP is fine); PII values never enter agent output.

## 6. Report (C, one message to the DO)

- Jobs prefilled (count, company, title).
- Counts before and after: `required-empty`, `unanswered`.
- Remaining DO-only rows (PII, dates, mailing address, ZIP).
- Tool issues list.
- Next action in the open window: review and submit by hand. Nothing is submitted by the tool.
- Send the reply into the Lavish session: `lavish-axi reply`.

## 7. Iteration rule

- Bug found (tool or label miss): W fixes it surgically with offline validation (no live submit), then goes back to step 5 (refill).
- Stop after 2 fix iterations unless the DO asks for more.
- Record each consequential decision in `DECISIONS.md` with UTC timestamp `YYYY-MM-DDTHH:MM:SSZ` (DO-approved entries only; C drafts, DO confirms).

## 8. Commit

- Commit only on explicit DO instruction. Discrete commits. No private data (`config/applicant.yaml`, `data/`, `artifacts/` with answers stay out of Git unless DO approves). Never push.
