# Worker loop runbook

> Pointer: the end-to-end cycle (run, propose, Lavish, promote, refill, report) is in `config/agent-sop.md`.

Status: canonical (M3, validator D-041). Rules: D-027, D-028, D-036, D-037, D-040, D-041, D-044, D-045, D-055. Never submit (D-001, D-017). In-session agent, no API key for the loop (D-020).

Scope: run CLI, read gaps, propose answers, edit `data/unknowns.md` rows, rerun `open`, report. No source or state-file edits.

## 1. Loop (one job URL per run)

1. Run `greenhouse-assistant open <job-url> --resume <family> --headless`. This is run 1.
2. Read the job line. Take company and title from it. Do not use the URL slug.
3. Read `required-empty` and each `unanswered` row for this job URL. Ignore other jobs.
4. Answer each question (sections 2 and 3). Always answer. Guess when unsure. Textarea or free-response: check `config/short_form_answers.md` first (section 3) before any guess.
5. Write one row per question: status `proposed`, source `agent`. Note = `high`, `med` or `low`, then ` - `, then basis. Never use `|` in a note. Tailored free-response rows: same, with no `validator=` mark (section 3, D-055).
6. Run `open <job-url> --resume <family> --headless` again. Proposed rows fill the form.
7. Repeat steps 3-6 only if rows are still `unanswered` or `required-empty` is non-zero.
8. Report (section 4). Stop. Never submit. Then section 7 (validator quality pass) runs; it is not a submit gate (D-045).

Budget: every `open` run counts, including verification runs. Maximum 3 runs per job (run 1 plus 2 reruns). Never start run 4.

Never reuse a `proposed` row for another job. The tool reuses `confirmed` rows from any job.

## 2. Basic questions (class A)

1. Match question text to a `key` in `config/answers.md`. Use its `answer`. The tool reads that file. Write no row.
2. If the bank value is not in the page options, go to step 3.
3. Else use an allowed fact from `config/applicant.yaml` (section 5).
4. Else guess. Write `proposed`, confidence `low`.
5. Never edit `config/answers.md` or `config/applicant.yaml`.

Profile facts (D-049 and profile keys in section 5): always confidence `high`, never a review-page question. Unanswered = Tool miss (Tool issues list), not a DO question.

## 3. Free response and controls

Free response (class B):
1. Before guessing any free-response question, find the `### Q:` header in `config/short_form_answers.md` that matches the question meaning (by meaning, not exact text). Read only that section. Use its answer; fall back to step 4 only when none matches.
2. A header may name another company: keep the facts, swap in the current company and title, report the header title.
3. Send only: question, job title, company, matched answer.
4. No header matches: fresh short answer from resume and normal facts. Confidence `low`, basis `no short_form match`.
5. Never overwrite `config/short_form_answers.md`. `answer` is the full text the form receives.
6. Tailored rows (steps 2 and 4): write `source=agent` with no `validator=` mark. Workers never classify a tailored answer as substitution or generated; the reviewer does (section 7b, D-055).

Controls:
- text, textarea: free text.
- dropdown (react-select): exact option text. The tool matches the closest option (`ok~`).
- checkbox (yes/no): `Yes` or `No`.
- checkbox group, multi-select: exact option texts, separated by `;`.
- unlabeled checkbox: key `checkbox:<id>`. It can take a `proposed` answer.
- numeric: digits only.
- radio or native `<select>`: not supported (FRM-1). Write `proposed` only if `options` exist. Else report as unsupported.
- `missing` or `mismatch` (no control, or read-back differs): report key and label. Do not invent a control. Do not edit the page.

Optional personal-identity fields (D-037): pronouns, gender identity, sexual orientation, and similar. If no profile fact exists and no decline option exists, leave the field blank and report it. All other unknowns get a guess, required or optional.

## 4. Report (one message)

- job: URL, title, company (from job line)
- resume: family or PDF name used
- filled: class A and B counts; `filled`, `required-empty`; runs (budget 3)
- proposed: rows written; low-confidence: key and label only
- left blank (D-037) or unresolved: key, label, reason
- header swaps: header title and current company
- blocked: CAPTCHA, denylist, cap, login, error

No answer text. No `applicant.yaml` values.

## 5. Guardrails

- Never click submit. Never call the application POST endpoint. Never solve CAPTCHA.
- Denylist (`config/denylist.md`): `open` refuses. Do not work around it.
- Caps are enforced in code. Do not raise them.
- Allowed profile keys (names only): first_name, last_name, full_name, email, phone, city, state, country, work_authorized_us, needs_sponsorship, citizenship_country, phone_country_code, employers_previously_worked, subject_to_non_compete, h1b_status_last_six_years, permanent_residency_after_citizenship, last_citizenship_or_lpr_country, linkedin_profile_url, education.*, employment.*, relocation_preferences, consider_future_opportunities.
- Street address and ZIP may be used and sent to the LLM (D-050). Never send or log: government IDs, card or bank details, passwords, latitude, longitude.
- Write only `data/unknowns.md`. Keep rows of other jobs. Never edit `config/`, source, `PLAN.md`, `TASKS.md`, or `DECISIONS.md`.

## 6. Consolidation (D-036; dedicated worker, never the loop worker)

When: milestone close, or when the coordinator asks. Scope: `data/unknowns.md`, `config/answers.md`, `TASKS.md`, `PLAN.md` (milestone row), `artifacts/` (archive moves only).

1. Back up `config/answers.md` outside the repo. Record row counts.
2. Count rows per status in `data/unknowns.md`.
3. For each `confirmed` row, write `key | answer | source` (source `you`), deduped by key: no bank row → append; same answer → skip; different answer → `confirmed` wins, replace, report "changed"; two `confirmed` rows with one key and different answers → stop that key, report, leave both.
4. Remove moved rows from `unknowns.md`. Keep `proposed` and `unanswered`. Drop `unanswered` rows for closed jobs only on DO instruction.
5. Move finished tasks to Done in ID order; update milestone status and `PLAN.md` row. Artifacts get a disposition line and move to `artifacts/archive/`; never delete.
6. Check counts: `answers.md` = before + appended; `unknowns.md` = before − moved. On mismatch, restore backup and stop.
7. Report counts, keys added, skipped, conflicts. No answer text in chat.

Open (Decision Owner): confirm lat/long exclusion. CRON-1 scheduler is out of scope here.

## 7. Validation (D-041; orchestrator, not the loop worker)

When: after the loop's last `open` run for a job. Quality pass only; not a submit gate (D-045). Coordinator default: a fuzzy bank fill (`ok~bank` in `open`) is not bank for the submit gate until reviewed by the Decision Owner. Scope: every `proposed` row for that job URL (rows with no `validator=` in note). Re-run only for new `proposed` rows.

Model: validator is `opencode/claude-sonnet-5-5`, set explicitly on the subagent call (subagents default to Haiku). One validator per job. Validator returns text only; the orchestrator writes `data/unknowns.md`. No profile facts, no `applicant.yaml`, no other jobs' rows.

Sanitized resume (resume text, contact lines dropped; street and suite/apt lines kept per D-050; prints counts only). Source: family `resume.md` (no PDF text extractor installed). Output is outside the repo; delete after the run.

```sh
python3 - ~/Documents/resume/role_family_build/<family>/resume.md "${TMPDIR%/}/opencode/resume-sanitized.md" <<'PY'
import re, sys
P = [r"[\w.+-]+@[\w-]+(\.[\w-]+)+", r"(\+\d{1,3}[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}",
     r"https?://|www\.|\b[\w-]+\.(com|io|dev|net|org|ai)\b"]
kept = []; drop = 0
for line in open(sys.argv[1], encoding="utf-8"):
    if any(re.search(p, line) for p in P): drop += 1
    else: kept.append(line)
open(sys.argv[2], "w", encoding="utf-8").writelines(kept)
print(f"kept {len(kept)} dropped {drop}", file=sys.stderr)
PY
```

Brief rules:
- Job title and company come from this job's row in `data/applications.md` (not the URL slug).
- Conditional question (answer depends on an earlier question on the same form): add `depends=<earlier question label>: <its answer>` to that row; use `none` if not conditional. Validator needs it to judge the row.

Validator brief (compact; fill `<...>`):

```
Validate proposed form answers for one job. Read the resume at <sanitized path>; it is the only background. Do not edit files. Do not ask questions.
Job: <title> at <company>, <job url>.
Per row: result accept (correct, supported by resume or basis), revise (fixable: wording, option text, or fact from resume; give full revised answer), or flag (unsupported, contradicted, or sensitive with no fact).
Rows:
- id=<id> | question=<label> | type=<type> | options=<options or none> | answer=<answer> | basis=<note> | depends=<earlier question: answer, or none>
Reply one line per row: <id> | accept|revise|flag | <reason, no pipes, max 15 words> | <revised answer, or -, no pipes>
```

Recording (orchestrator, `data/unknowns.md` rows only):
- Notes separate fields with `;`, never `|` (`|` is the table delimiter).
- Append to `note`: `; validator=accept - <reason>` or `; validator=revised - <reason>` or `; validator=flag - <reason>`. No `|` in reason.
- `revise`: replace `answer` with the revised answer; note gets `validator=revised`. `status` stays `proposed`.
- `flag`: `answer` unchanged; `status` stays `proposed`.
- Counts only in chat: accept, revised, flag per job.

Submit gate (D-040 as amended by D-045 and D-055, SUB-1): submit only if every answer filled for the job comes from `config/answers.md`, from `confirmed` rows in `data/unknowns.md`, or from a tailored free-response row marked `validator=substitution` (section 7b). Any `proposed` row used, any `source=agent` answer without that mark (including `validator=generated`), blocks submit; leave the filled form for DO review. The validator result does not decide submit. Other D-040 conditions still apply (required-empty 0, no required `missing`, fit and denylist pass, cap 5, first 3 need DO approval).

## 7b. Free-response substitution review (D-055; Coordinator or reviewer model, never the loop worker)

When: before the submit gate, for each tailored free-response row (`source=agent`, from a `### Q:` header match, no `validator=` mark). Rows with a mark are skipped.

Reviewer: the Coordinator, or a validator subagent with explicit model `opencode/claude-sonnet-5-5`. Input per row only: question, source answer (matched header, from `config/short_form_answers.md`), tailored answer, job title and company. Reviewer never edits `config/short_form_answers.md`; it returns text only, and the orchestrator writes `data/unknowns.md`.

Output per row: `substitution` or `generated`.
- `substitution`: the tailored answer differs from the source only by company name, job title or role name, team or product name, or a role field swap (e.g. "full stack" to "data engineering").
- `generated`: any other change, including added, removed or reworded claims or sentences, or no header match.
- Unsure: `generated`.

Recording: append `; validator=substitution - <swap, max 10 words>` or `; validator=generated - <reason, max 10 words>` to `note`. No `|`. A row with no mark counts as generated.

## 8. Review and promote (D-047)

When: a loop run (section 1) leaves `proposed` or `unanswered` rows in `data/unknowns.md`, or the Coordinator asks.
Note: `run` only prefills; unanswered rows from `run` need the section 1 loop before this review page.

1. Coordinator builds ONE Lavish page from the queue rows. Pre-set each default to the row's proposed answer. DO confirms, edits, or skips per row. Coordinator edits no state files.
2. DO sends the page result. DO never edits `config/answers.md`, `config/short_form_answers.md`, or `data/unknowns.md`.
3. A promotion worker (dedicated, never the loop worker) applies the sent decisions, after backing up the three files outside the repo (D-036):
   - Basic fact or job-specific question: `key | answer | source` row in `config/answers.md`, source `you`, key = the row's normalized question text or bank key. Dedupe by key (same answer: skip; different: DO decision wins, report "changed"). Never duplicate a key.
   - Free response: `### Q: <question>` section in `config/short_form_answers.md`, answer as full text. Header = question.
   - Skip or drop: not promoted.
4. Refill the open window: after promotion, run `.venv/bin/greenhouse-assistant refill` so the promoted answers fill the still-open `run` window (empty fields only; typed values kept; never submits). Report its per-job `required-empty` and `unanswered` counts.
5. Empty `data/unknowns.md` to its header and separator rows. Every row must be accounted for (promoted, moved, skipped, or dropped).
6. Report counts and the per-ID receipt. No answer text in chat.
