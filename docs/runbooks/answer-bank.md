# Answer bank runbook

Sources, fill order, unknowns queue, propose rules, review and promote. Decisions: D-027, D-028, D-036, D-047 (as amended by D-064), D-048, D-049, D-050, D-056, D-061. Submit eligibility: `validator.md` and D-045.

Hard rules: workers never edit `config/answers.md`, `config/short_form_answers.md` or `config/applicant.yaml`. The Decision Owner (DO) never edits `data/unknowns.md` or other state files; DO answers through the Lavish page (section 3). PII limits are in `AGENTS.md`.

## 1. Fill order (when a question is asked)

1. Employment-history hard rule (D-049): a question about one named company is answered No, or Yes for Amazon/AWS; applied first, before any bank layer.
2. Profile address (D-050): street, or city/state/postal, by exact label.
3. `config/answers.md` bank (`key | answer | source`): exact key or alias first. Fuzzy key fills (`ok~bank`) need symmetric token coverage (`answers.py` `_fuzzy_cover`); a generic question cannot fill from a long office- or company-specific key.
4. Decline rows (D-061): optional identity fields (pronouns, gender identity, sexual orientation, racial/ethnic, disability, similar) with no profile fact fill the "I don't wish to answer" row when the label is aliased to it. Otherwise blank and report.
5. Free-response layer (D-048 d): `config/short_form_answers.md`, text and textarea only, strict key match.
6. `confirmed` rows in `data/unknowns.md` for any job with the same key.
7. `proposed` or `confirmed` rows for this job URL only. Never reuse another job's `proposed` row.

Dropdown: exact option text, else closest real option (`ok~`, minimum score 60). Education controls (school, university, degree, discipline) take exact matches only; unmatched is left unanswered (`mismatch`; D-061). A bank value not among the page options falls through to the next step.

## 2. Propose rules (loop worker; `prefill.md` section 5)

Class A, basic (bank → profile fact → guess):
1. Match the question to a bank `key`; the tool reads it. Write no row.
2. Value not in page options: use an allowed profile fact (keys: `config/applicant.example.yaml`; names only in the worker's report).
3. Else guess: `proposed`, `low`.
- Profile facts (name, email, phone, city, state, country, location, employer, title, links, work authorization, sponsorship, Amazon-only employment history) are `high` and never review-page questions. Unanswered = Tool miss (Tool issues list; fix by code or alias), not a DO question.

Class B, free response and textarea:
1. Match the question by meaning (not exact text) to a `### Q:` header in `config/short_form_answers.md`. Read only that section.
2. A header may name another company: keep the facts, swap in the current company and title, report the header title. Send only question, job title, company and matched answer.
3. No header matches: fresh short answer from resume and normal facts; `low`, basis `no short_form match`.
4. Tailored rows: `source=agent`, no `validator=` mark. The reviewer marks them (`validator.md`). Workers never classify a tailored answer as substitution or generated.
5. Never overwrite `config/short_form_answers.md`. `answer` is the full text the form receives.

Always propose (D-027), except: PII rows (D-050(d) list: government IDs, payment or bank details, passwords, latitude, longitude) stay blank and are listed for DO; D-061 identity fields as in section 1 step 4.

Controls:
- text, textarea: free text. Numeric: digits only.
- dropdown (react-select): exact option text.
- checkbox (yes/no): `Yes` or `No`. Checkbox group, multi-select: exact option texts separated by `;`.
- Unlabeled checkbox: key `checkbox:<id>`; can take a `proposed` answer.
- Radio and native `<select>`: not supported (FRM-1). Write `proposed` only if `options` exist; otherwise report as unsupported.
- `missing` or `mismatch`: report key and label; do not invent a control; do not edit the page.

Writing rows:
- One row per question, source `agent`, note `high|med|low - basis`. No `|` in notes; use `;` between note fields.
- Merge duplicate questions across jobs into one row when the answer is the same.
- Workers edit rows in place; never copy rows mid-work.

## 3. Unknowns queue (`data/unknowns.md`)

Git-ignored markdown table, one row per job URL and question. `inspect` and `open` merge rows; other jobs' rows are kept.

Columns: `status | job | id | key | label | type | required | options | answer | source | note`

- `status`: `unanswered` (no answer yet), `proposed` (agent guess; reused for this job only), `confirmed` (DO-confirmed; reused on any job).
- `source`: `api`, `page`, `agent` (worker wrote it), `you` (DO typed or confirmed it), `impersonated` (historical, unreviewed; never counts as DO-confirmed).
- `note`: confidence and basis, then `validator=` marks (`validator.md`).

## 4. Review and promote (D-047, D-056)

Promote and consolidate use one move. Promote runs right after a Lavish review. Consolidate (D-036) sweeps `confirmed` rows left at a milestone close or on Coordinator request.

1. Generate the page (stdlib only, no browser): `.venv/bin/python scripts/unknowns_review.py data/unknowns-review.html` (or `data/unknowns-review-runN.html` for a new cycle while an older session is open; never overwrite a file an open Lavish session uses). It reads `data/unknowns.md` (pending = `proposed` or `unanswered`), grouped by job with tracker title and status; per row: proposed answer and Confirm (default for proposals), Change to (text), or Skip (default for unanswered). Row ID = `U-<file line>`. Pure PII rows: skip the page, list them in chat.
2. Open it: `npx -y lavish-axi data/unknowns-review.html` (tracked background `lavish-axi poll`, then wait). DO clicks per row, then "Queue decisions" once. The queued payload `data.items` holds `{id, key, landing, decision: confirm|change|skip, answer}`. Only the queued payload counts; free-text feedback is discussion, not a decision. If the payload contradicts DO's stated text, stop and tell DO.
2a. Repeat steps 1-2 for each cycle; the page is never edited by hand. `run` prints `N unknowns pending review` as a reminder.
3. A promotion worker (dedicated; never the loop worker) backs up `config/answers.md`, `config/short_form_answers.md` and `data/unknowns.md` to `${TMPDIR%/}/opencode/` (outside repo), then applies:
   - Basic fact or job-specific question: `key | answer | source` row in `config/answers.md`, source `you`, key = normalized question text or bank key. Dedupe by key: same answer, skip; different answer, DO decision wins and reports "changed". Never duplicate a key.
   - Free response: `### Q: <question>` section in `config/short_form_answers.md`, full answer text; header = question.
   - Skip or drop: not promoted.
4. Empty the promoted rows from `data/unknowns.md`. Rows still needing DO (PII, dates, address items with no fact) stay listed.
5. Count check: `answers.md` = before + appended; `unknowns.md` = before − moved. On mismatch, restore backup and stop.
6. Refill the open window (`prefill.md` section 4) and report per-job `required-empty` and `unanswered`.
7. Report per-ID receipt (promoted, moved, skipped, dropped, kept) and counts. No answer text in chat.

Consolidation at milestone close: same steps 3 and 5 for `confirmed` rows only. Drop `unanswered` rows for closed jobs only on DO instruction. The Coordinator updates `TASKS.md` and `PLAN.md` (state files are Coordinator-owned; workers do not edit them). Finished tasks move to Done; artifacts get a disposition line and move to `artifacts/archive/`; never delete without asking.

Conflicts between two `confirmed` rows with one key and different answers: stop that key, report, leave both.
