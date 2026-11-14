# Policy: live essentials

Summary of live rules, tagged by decision ID. `DECISIONS.md` is canonical; if this file disagrees, DECISIONS wins and this file gets fixed. Amendments: D-064.

## Submit gate

- Never click submit or call the application POST until submit is built and tested (SUB-1). D-017, D-045 cond 10.
- Submit only if ALL D-045 conditions pass; any miss means no submit and the form stays for DO. D-045.
- Every answer filled must be bank (`config/answers.md` exact or alias key) or a DO-confirmed `unknowns` row. No agent-generated answer. D-045 cond 1-2.
- Tailored free response counts as bank only with reviewer mark `validator=substitution` (name, title, team or role swap). Unmarked means generated. D-045 cond 3, D-055, VAL-2.
- Fuzzy `ok~bank` fill counts as bank only with a `validator=substitution` mark (D-064) or a DO exact key. D-045 cond 4, D-057.
- Also required: required-empty 0, no required `missing`, fit and denylist pass. D-045 cond 5-6.
- Cap 5 tool submits per run; first 3 need DO approval before the click. DO manual submits do not count. D-045 cond 7, D-059.
- After each submit: report bank vs agent answers; record `data/runs.md` and `data/applications.md` `submitted`. D-045 cond 8, SUB-3.
- Validator (`opencode/claude-sonnet-5-5`) is a quality pass (`accept|revise|flag` in note), not a gate. D-044, D-045 cond 9.
- Cron or scheduled run never submits until DO decides (open question; default no). D-046, D-064.

## Answer bank and sources

- Basic facts: `config/answers.md` (`key | answer | source`) and `config/applicant.yaml` (ignored). D-007, D-012, D-027.
- Free response: match `### Q:` header in `config/short_form_answers.md` (ignored), tailor to job, never overwrite source. D-028, D-047.
- Unknown questions: agent always proposes (guess allowed), fills, logs `proposed` in `data/unknowns.md`; reused only once `confirmed`. D-027.
- Promotion: DO confirms on the D-047 review page; promotion worker writes files. DO does not edit unknowns or bank rows by hand. D-036, D-047, D-064.
- Employment history about a named company: Amazon or AWS = Yes; other company = No; mixed falls to bank. D-049.
- Education controls: "Software Engineering" first; "Computer Science" only if no exact option; exact match only. D-008, D-061.
- Optional identity fields: fill decline row if bank has one, else leave blank and report. D-061.

## Fit, discovery, denylist

- Greenhouse-only; hosted boards `/{board}/jobs/{id}`; `my.greenhouse.io` URLs normalized. D-002, D-005, D-019.
- Fit: `config/criteria.yaml` and `context_rules.yaml`; fail closed on unknown active filters. D-009.
- Role gate: title contains an `allowed_role_terms` entry and no `reject_role_terms`. D-029, D-032.
- Location decided by fit (`allowed_locations`, `hybrid_allowed_locations`); search keeps server radius. D-031.
- Denylist `config/denylist.md`: normalized fuzzy >= 85; short names exact or similar only; aliases explicit; missing company refused. D-060.
- Plain `discover` lists denylisted boards; `discover --filter` and `open` refuse. D-038.
- Skip tracker `submitted`, `skipped`, `rejected` jobs in `discover` and `run`: SKIP-1, pending DO go-ahead. D-063.

## Caps and fill (browser)

- Caps in `config/guardrails.yaml`: `max_read` 50, `max_prefill` 5, `max_pages` 8; CLI overrides per run; `open` refuses more than `max_prefill` URLs per call. D-033.
- `open` prefills a fixed whitelist only (name, email, phone, location, links, resume PDF), reads back, never submits. D-017.
- `run` opens headed detached review windows and exits without Enter; the tool never closes them; DO decides when to close. D-046, D-053.
- `refill` fills empty fields only in open review windows; typed values kept; never submits. D-048(a).
- Resume text sent to validator: drop email, phone and URL lines; keep street lines. D-044, D-050(c).

## PII

- Ordinary profile facts (name, email, city, employer) may go to an LLM. D-019(3).
- Street address and ZIP may be used and sent to an LLM; filled from profile on exact labels. D-050, D-054.
- Never send or log SSN or government IDs, payment card or bank details, passwords, latitude or longitude. D-019(3), D-050(d).
- `config/applicant.yaml` and per-job `data/` stay out of Git. D-007.

## Scheduling and tracking

- Daily 09:00 local launchd run (`run --family data_engineer`): prefill only; one summary line to `data/runs.md`. D-039(D), D-046, D-051, D-064.
- Tracker `data/applications.md`: one row per URL; statuses `prefilled`, `submitted`, `skipped`, `rejected`. Set by hand or by Gmail status read. D-022, D-061, D-062, D-064.
- Gmail via `one`: security code read only for the submit step (Greenhouse sender and subject, newest message, never stored). D-062(1).
- Status emails: read-only, narrow filter; tracker status and date only. D-062(2).

## Process

- Tests low priority; no new tests unless asked. D-019(1).
- No database; markdown tables or CSV. D-019(2).
- Delete only DO-approved file lists; keep rollback copy. D-018, D-019(5).
- Milestones organise `PLAN.md` and `TASKS.md`. D-023.
- Commit or push only on DO instruction.
