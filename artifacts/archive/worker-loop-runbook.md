Disposition: superseded by `config/worker-loop.md` (canonical runbook, corrections applied, D-037). Restored after accidental deletion during CON-1; text reconstructed from the pre-move read, so whitespace may differ.

# Worker loop runbook (M3: AGT-1, AGT-2 folded in, AGT-4)

Status: draft for coordinator review. Covers AGT-1 (loop), AGT-2 (unsupported
controls, folded in here), AGT-4 (free response). Governing rules: D-027,
D-028 (form answers); D-001, D-017 (never submit); D-020 (agent is in-session,
no API key).

Scope: the worker is an OpenCode agent (LLM). It runs the CLI, reads gaps,
proposes answers, writes `data/unknowns.md`, reruns `open`, reports. It does
not edit source or state files.

## 1. Loop (one job URL per run)

1. Run `greenhouse-assistant open <job-url> --resume <family> --headless`.
2. Read `required-empty` and every `unanswered` row for that job URL in
   `data/unknowns.md`. Ignore rows for other jobs.
3. For each question, propose an answer. Always propose. Guess when unsure
   (D-027). Guessing applies to legal, EEO, and attestation questions too.
4. Write one row per question, status `proposed`, source `agent`, note =
   confidence (`high` / `med` / `low`) plus basis (for example
   `fact: answers.md <key>`, `short_form: Q <header>`, `guess`).
5. Rerun `open <job-url> --resume <family> --headless`. Proposed rows fill the
   form before review.
6. Repeat steps 2-5 only if rows are still `unanswered` or `required-empty` is
   non-zero. Maximum 2 reruns (3 runs total per job).
7. Report (section 4). Stop. Never submit.

Never reuse a `proposed` row for another job. `confirmed` rows from any job
may be reused (the tool reads them).

## 2. Question classes

Class A, basic info (name, contact, work authorization, EEO, legal, employers,
education):
- First: `config/answers.md` key match (match question text to `key`). Use the
  `answer` column. The tool already reads this file; the worker writes no row
  for it.
- Else: facts from `config/applicant.yaml` through the allowed keys (section 5).
- Else: guess; log `proposed`, confidence `low`.
- Never edit `config/answers.md` or `config/applicant.yaml`.

Class B, free response (AGT-4):
- Find the `### Q:` header in `config/short_form_answers.md` whose question
  matches semantically. Read only that section.
- Tailor the matched answer to the job title and company (swap role and
  company names; keep facts unchanged). Send only: question, job title,
  company, matched answer. No other profile data.
- No header matches: write a fresh short answer from resume and profile facts
  (normal facts only). Log `proposed`, confidence `low`, basis `no short_form
  match`.
- Never overwrite `config/short_form_answers.md`.
- Free-response rows: `answer` holds the full text the form will receive.

## 3. Control mapping (AGT-2)

- text / textarea: free text. Textarea: short answer per class B.
- dropdown (react-select combobox): `answer` = exact text from `options`.
  Tool matches closest option (`ok~`). Pick the option, not a paraphrase.
- checkbox (single yes/no): `answer` = `Yes` or `No` as the question needs.
- checkbox group / multi-select: `answer` = `;`-separated exact option texts.
- numeric fields: digits only, no units or commas.
- radio or native `<select>`: not supported by the tool (D-028 / README). Log
  the row as `proposed` only if `options` is present; otherwise report as
  unsupported.
- `missing` or `mismatch` fields (no control, value differs on read-back):
  report key and label. Never invent a control or edit the page.

## 4. Report (one consolidated message)

Fields, in order:
- job: URL and title/company
- resume: family/PDF name used
- filled: counts by class (A, B), and counts `filled` vs `required-empty`
- proposed: count of rows written this run
- low-confidence: key + label only (no answer text)
- unresolved: key + label, with reason (unsupported control, no option match,
  missing/mismatch)
- blocked: anything that stopped the run (CAPTCHA, denylist, cap, login)

No private answer text in the report. No values from `applicant.yaml`.

## 5. Guardrails

- Never click submit. Never call the application POST endpoint. Never solve
  CAPTCHAs.
- Respect the company denylist (`config/denylist.md`); `open` refuses it. Do
  not work around the refusal.
- Respect caps enforced by code. Do not raise them.
- Allowed profile keys (names only; values never leave the machine except as
  the answer text itself): first_name, last_name, full_name, email, phone,
  city, state, country, work_authorized_us, needs_sponsorship,
  citizenship_country, phone_country_code, employers_previously_worked,
  subject_to_non_compete, h1b_status_last_six_years,
  permanent_residency_after_citizenship, last_citizenship_or_lpr_country,
  linkedin_profile_url, education.* (institution, degree, field_of_study,
  graduation_month, graduation_year), employment.* (current_employer,
  employers_ever_worked, employers_previously_applied), relocation_preferences,
  consider_future_opportunities.
- Never send or log: street address, SSN or government IDs, payment card or
  bank details, passwords, `location_latitude` / `location_longitude` (not
  needed for any answer; coordinator to confirm).
- Never edit `config/answers.md`, `config/short_form_answers.md`,
  `config/applicant.yaml`, source, or `DECISIONS.md` / `TASKS.md` / `PLAN.md`.
- `data/unknowns.md` is the only file the worker writes (plus the CLI's own
  output). Keep existing rows; add or update only rows for the current job.

## 6. Open questions for coordinator

1. Facts the agent lacks. D-027 says always guess. Do we allow a guess on
   facts (for example past employer, relocation, clearance) with `low`
   confidence, or should the worker stop and report `unresolved` for profile
   facts that are not in the allowed keys? Current runbook: guess, `low`.
2. Rerun budget. Brief says max 2 reruns (3 runs per job). PLAN has no cap
   value for reruns. Confirm or change.
3. Job title and company source. Tailoring needs them. Does `open` or
   `inspect` print title/company, or does the worker read the URL? Not
   specified by the tool yet.
4. `data/unknowns.md` format. Runbook assumes `status | job | id | key | label
   | type | required | options | answer | source | note`, status values
   `unanswered` / `proposed` / `confirmed`, source `api` / `agent` / `you`.
   Confirm once the cli.py format lands.
5. Are location lat/lon allowed keys? Runbook excludes them. Confirm.
6. Radio/select support. Runbook logs `proposed` only when `options` exists;
   the tool does not fill radio or native select. Confirm whether unsupported
   controls should still be proposed (AGT-2 says log them) or only reported.
7. `answers.md` rows with `proposed default` or `you` source (EEO, veteran,
   discipline, etc.) are read as bank answers, not proposals. Confirm the
   worker should treat them as confirmed facts.
8. Scheduler (CRON-1) uses this same loop. Not in scope here; flag only.

## 7. Blockers

None for the runbook text. Facts in section 6 need coordinator decision before
the loop can be run end to end. Dependency AGT-3 (row format and `confirmed`
reading) not yet confirmed in code.

## 8. Consolidation (D-036; dedicated worker, not the loop worker)

When: at a milestone close (first run: CON-1 at M3 close) or when the
coordinator asks. Loop workers never run this. Loop workers edit rows in place
and never move rows between files mid-work.

Scope: `data/unknowns.md`, `config/answers.md`, `TASKS.md`, `PLAN.md` (milestone
row only), `artifacts/` (archive moves only). Never touch `config/applicant.yaml`
or `config/short_form_answers.md`. No source edits.

Steps:
1. Back up `config/answers.md` first (copy to a path outside the repo, e.g.
   `$TMPDIR/answers.md.bak-<UTC timestamp>`). Record its row count.
2. Record before counts: rows per status in `data/unknowns.md`.
3. Move `confirmed` rows: for each, convert to `key | answer | source` with
   source `you`. Dedupe by `key`:
   - No existing bank row with that key: append.
   - Existing row, same answer: skip (already banked).
   - Existing row, different answer: DO's `confirmed` answer wins. Replace the
     bank answer, and list the key, old answer and new answer in the report
     (answers may be private; report keys and say "changed", or report values
     only in the local artifact, never in chat).
   - Conflicting `confirmed` rows for the same key within `unknowns.md`: stop
     that key, report it, leave both rows.
4. Remove moved `confirmed` rows from `data/unknowns.md`. Keep `proposed` rows
   (job-specific). `unanswered` rows for jobs already closed in
   `data/applications.md`: report them; drop only on explicit DO instruction.
5. Check `data/applications.md`: no rows changed by this run.
6. Tasks: move each finished task in `TASKS.md` from its status group to the
   Done table (ID, compact outcome line), in task-ID order. Update milestone
   status lines. Update the matching `PLAN.md` milestone row. Keep status-group
   order: In progress, Blocked, Ready, Done.
7. Artifacts: each processed artifact gets a one-line disposition (destination
   doc or "no promotion needed"), then moves to `artifacts/archive/`. Do not
   delete. Ask before any deletion.
8. Safety check: `config/answers.md` row count after = before + appended
   (updated rows do not change the count). `unknowns.md` row counts after =
   before minus moved `confirmed` rows. Any mismatch: restore from the backup
   and report; do not continue.
9. Report: before/after counts (per table), keys added, keys skipped, conflicts
   listed, `unanswered` rows reported, tasks moved, artifacts moved. No answer
   text in chat.
