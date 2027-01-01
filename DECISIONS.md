# Decisions and Product Constraints

Last updated: 2026-12-02

Index first (one row per decision, all 72 IDs). Detail blocks below for the 47 non-archived decisions (folded decisions are `archived; folded into D-xxx` in the index; their text is condensed in the history file). Archived decisions (condensed, IDs kept): `artifacts/archive/decisions-history.md`. Owner for all: Decision Owner. Dates: date-only UTC `YYYY-MM-DD` is the project convention (D-064; the global second-precision rule does not apply here); `n/a` = timestamp not recorded. Where a block and the index disagree, the latest amendment (D-064 and later) wins.

## Index

| ID | Date | Decision | Status | Detail |
|---|---|---|---|---|
| D-001 | n/a | Human controls final submit; required unsupported fields block the run | archived; folded into D-017 | [history](artifacts/archive/decisions-history.md) |
| D-002 | n/a | Greenhouse-only, one supplied-URL POC; no LinkedIn discovery or other ATS | active | [↓](#d-002) |
| D-003 | n/a | Private profile stays local; PDF upload-only; no Markdown resume or LLM in minimal CLI | archived; folded into D-019 | [history](artifacts/archive/decisions-history.md) |
| D-004 | n/a | Preserve legacy work before destructive cleanup | archived | [history](artifacts/archive/decisions-history.md) |
| D-005 | n/a | Accept only boards.greenhouse.io or job-boards.greenhouse.io `/{board}/jobs/{id}` URLs | active | [↓](#d-005) |
| D-006 | n/a | Twitch trial resume sources (data-platform family) | archived | [history](artifacts/archive/decisions-history.md) |
| D-007 | n/a | Reusable facts in ignored `config/applicant.yaml`; per-job answers under ignored `data/` | active | [↓](#d-007) |
| D-008 | n/a | Education: "Software Engineering" first; "Computer Science" only if no exact option | active | [↓](#d-008) |
| D-009 | n/a | One-URL fit reuses criteria and context rules; fail closed on unknown active filters | active | [↓](#d-009) |
| D-010 | n/a | Required blockers stop all automated browser mutation | archived | [history](artifacts/archive/decisions-history.md) |
| D-011 | n/a | Omit unused Markdown resume input from CLI (PDF only) | archived | [history](artifacts/archive/decisions-history.md) |
| D-012 | 2026-09-29 | Persist only explicitly reusable Lavish answers to ignored `applicant.yaml` | active | [↓](#d-012) |
| D-013 | 2026-09-29 | Preserve existing plans with numbered revisions | archived | [history](artifacts/archive/decisions-history.md) |
| D-014 | 2026-09-29 | One-run fit exception for Twitch review plan | archived | [history](artifacts/archive/decisions-history.md) |
| D-015 | 2026-09-30 | Discover and filter within one Greenhouse board | archived | [history](artifacts/archive/decisions-history.md) |
| D-016 | 2026-11-05 | Pivot to lean tool (first three commands `discover`, `inspect`, `open`), about 1,000 lines | active (command set per D-064) | [↓](#d-016) |
| D-017 | 2026-11-05 | Fixed-whitelist prefill replaces plan/approval gating; never submit | active (replaces D-001) | [↓](#d-017) |
| D-018 | 2026-11-05 | Delete confirmed legacy-only files after rollback copy and DO approval of list | active | [↓](#d-018) |
| D-019 | 2026-11-05 | Tests low priority; no database; ordinary profile facts may go to LLM; my.greenhouse URLs normalized | active (replaces D-003; street address per D-050) | [↓](#d-019) |
| D-020 | 2026-11-05 | Answer bank with agent-in-the-loop; unbanked questions left blank and logged | archived; folded into D-027 | [history](artifacts/archive/decisions-history.md) |
| D-021 | 2026-11-05 (approx.) | Pre-submit guesses allowed (`guess: review`); closest-option fuzzy match (`ok~`) | archived; folded into D-027 | [history](artifacts/archive/decisions-history.md) |
| D-022 | 2026-11-07 | `open` appends jobs to ignored `data/applications.md`; status set by hand or by Gmail auto-update | active (status clause amended by D-062, D-064) | [↓](#d-022) |
| D-023 | 2026-11-08 | Work organised into milestones M1-M5; never-submit unchanged | active | [↓](#d-023) |
| D-024 | 2026-11-08 | Per-run prefill cap of 5 on `discover --filter` | archived; folded into D-033 | [history](artifacts/archive/decisions-history.md) |
| D-025 | 2026-11-08 | Company denylist in `config/denylist.md` with fuzzy matching | archived; folded into D-060 | [history](artifacts/archive/decisions-history.md) |
| D-026 | 2026-11-08 | Scheduled runner, email security code, submit boundary (open questions) | archived | [history](artifacts/archive/decisions-history.md) |
| D-027 | 2026-11-08 | Worker always proposes answers to unknown questions; human confirms later | active (replaces D-020, D-021; row moves per D-036; amended by D-065; status merge per D-071) | [↓](#d-027) |
| D-028 | 2026-11-08 | Two answer classes; free response tailored from `config/short_form_answers.md` | active (submit clause set by D-045; tailoring by code-invoked LLM per D-065) | [↓](#d-028) |
| D-029 | 2026-11-08 | Role terms gate `discover --filter` (R1 = yes) | active | [↓](#d-029) |
| D-030 | 2026-11-09 | Logged-in `my.greenhouse.io` search with DO's own account, read-only | archived; folded into D-031 | [history](artifacts/archive/decisions-history.md) |
| D-031 | 2026-11-09 | Search location decided by fit config, not client city screen | active (replaces D-030) | [↓](#d-031) |
| D-032 | 2026-11-09 | Role-term gate enforced in fit (ROLE-1) | active | [↓](#d-032) |
| D-033 | 2026-11-09 | Per-run caps in `config/guardrails.yaml` (`max_read` 50, `max_prefill` 5, `max_pages` 8) | active (replaces D-024) | [↓](#d-033) |
| D-034 | 2026-11-09 | AGT-2 folded into AGT-1; M3 In progress; M4 Done pending verification | active | [↓](#d-034) |
| D-035 | 2026-11-09 | Short denylist names exact-only; missing company name refused | archived; folded into D-060 | [history](artifacts/archive/decisions-history.md) |
| D-036 | 2026-11-09 | Workers edit rows in place; rows move only at consolidation | active | [↓](#d-036) |
| D-037 | 2026-11-09 | Optional identity fields may stay blank; max 3 runs per job; runbook in `docs/runbooks/answer-bank.md` | archived; folded into D-061 | [history](artifacts/archive/decisions-history.md) |
| D-038 | 2026-11-09 | Plain `discover` lists denylisted boards; `--filter` and `open` refuse | active | [↓](#d-038) |
| D-039 | 2026-11-09 | Lavish batch review A-E (denylist, caps, D-038, daily prefill schedule, 38 unknowns confirmed) | amended by D-060 | [↓](#d-039) |
| D-040 | 2026-11-09 | Submit policy (b): submit only when full gate passes (not implemented) | archived; folded into D-045 | [history](artifacts/archive/decisions-history.md) |
| D-041 | 2026-11-09 | Validator (stronger model) checks proposals; no longer a submit gate | archived; folded into D-044 | [history](artifacts/archive/decisions-history.md) |
| D-042 | 2026-11-09 | Agent reads Greenhouse security code via `one` Gmail, restricted | archived; folded into D-062 | [history](artifacts/archive/decisions-history.md) |
| D-043 | 2026-11-09 | AGENTS.md never-submit bullet updated to D-040 | archived | [history](artifacts/archive/decisions-history.md) |
| D-044 | 2026-11-09 | Validator defaults: model, sanitized input, `accept`/`revise`/`flag` recording | superseded in part by D-071 (validator dropped; replaces D-041; submit-gate line per D-045; amended by D-065; amended by D-070: validator model Haiku) | [↓](#d-044) |
| D-045 | 2026-11-09 | Submit gate uses bank-only answers; validator is a quality pass | active (replaces D-040, D-055, D-057; amended by D-064, D-065; answer-source conditions 1-4 and 9 superseded in part by D-071) | [↓](#d-045) |
| D-046 | 2026-11-09 | `run` opens headed detached review window and exits; daily 09:00 prefill-only launchd run (D-051) is live per D-064; never submits | active (amended by D-064; scheduled run no longer live per D-069) | [↓](#d-046) |
| D-047 | 2026-11-09 | Review and promote flow for unknowns queue (Lavish page; promotion worker); DO no longer edits unknowns rows by hand | active (amended by D-064, D-065, D-071) | [↓](#d-047) |
| D-048 | 2026-11-09 | `refill`; `max_prefill` 5; fuzzy bank keys; free-response layer; impersonated rows flagged | active | [↓](#d-048) |
| D-049 | 2026-11-10 | Employment-history hard rule (Amazon only); 10 impersonated rows promoted | active | [↓](#d-049) |
| D-050 | 2026-11-10 | Street address and ZIP may be used by agents and sent to LLM | active | [↓](#d-050) |
| D-051 | 2026-11-10 | Launchd daily prefill run installed (status point-in-time) | archived; amended by D-069 (launchd dropped) | [history](artifacts/archive/decisions-history.md) |
| D-052 | 2026-11-10 | AGENTS never-submit bullet matches D-045; Gmail stays `full` for now | active | [↓](#d-052) |
| D-053 | 2026-11-10 | Review browsers stay open until DO approves closing | active | [↓](#d-053) |
| D-054 | 2026-11-10 | AGENTS.md PII bullet amended to match D-050 | active | [↓](#d-054) |
| D-055 | 2026-11-10 | Tailored free response counts as bank only for simple substitution | archived; folded into D-045 | [history](artifacts/archive/decisions-history.md) |
| D-056 | 2026-11-10 | Bank review via Lavish: 3 agent guesses and 4 derived rows confirmed | active | [↓](#d-056) |
| D-057 | 2026-11-10 | Fuzzy bank fills (`ok~bank`) do not count as bank until reviewed or made exact | archived; folded into D-045 | [history](artifacts/archive/decisions-history.md) |
| D-058 | 2026-11-10 | Bank keys confirmed for fuzzy fills on 5 jobs | archived; folded into D-059 | [history](artifacts/archive/decisions-history.md) |
| D-059 | 2026-11-10 | DO submitted 5 jobs manually; tracker and bank corrected; submit code on hold | active (replaces D-058) | [↓](#d-059) |
| D-060 | 2026-11-10 | Denylist hand-edited by DO: high-value peers removed, Figma added | active (replaces D-025, D-035) | [↓](#d-060) |
| D-061 | 2026-11-12 | YOE header fix; school exact-match only; EEO decline aliases; tracker statuses | active (replaces D-037; optional-identity clause and alias use amended by D-072) | [↓](#d-061) |
| D-062 | 2026-11-12 | Status tracking via daily Gmail read; D-042 widened to status emails | active (replaces D-042) | [↓](#d-062) |
| D-063 | 2026-11-12 | Skip jobs already in `data/applications.md`: key (board, id), any status; implemented 2026-11-14 (SKIP-1) | active | [↓](#d-063) |
| D-064 | 2026-11-13 | Audit resolutions: condensed archive; D-046 daily prefill live; D-045 substitution mark clears fuzzy fills; D-050 governs address/ZIP; D-047 no hand edits; D-022 Gmail status; cron submit "no"; date-only timestamps; `docs/policy.md` | active (amends D-022, D-045, D-046, D-047; item 2 amended by D-069) | [↓](#d-064) |
| D-065 | 2026-11-23 | Pivot to deterministic code pipeline; code-invoked LLM via OpenCode Zen; persistent local review server replaces Lavish; promotion by code | active (amends D-027, D-028, D-044, D-045, D-047; amended by D-066; D-067 superseded by D-068; item 5 KeepAlive amended by D-069) | [↓](#d-065) |
| D-066 | 2026-11-23 | Consolidation (D-036 row movement, artifact row consolidation) out of scope for now; D-036 untouched; review command `greenhouse-assistant review-server`; per-decision promotion by code with backup and count check | active (amends D-065 items 4-5; D-036 untouched; review server started by hand per D-069) | [↓](#d-066) |
| D-067 | 2026-11-23 | Airflow orchestration (local standalone, optional extra, `dags/`); DAG `greenhouse_daily` ships paused; launchd 09:00 prefill-only job untouched until DO verifies | superseded by D-068 (was: amends D-065 item 7) | [↓](#d-067) |
| D-068 | 2026-11-25 | Airflow dropped (too heavy for a linear single-user pipeline); interface is `greenhouse-assistant daily` plus `review-server`; launchd remains the scheduler | active (supersedes D-067; items 3-4 amended by D-069) | [↓](#d-068) |
| D-069 | 2026-11-25 | Launchd dropped: no scheduler; `daily` and `review` run by hand; installed job `com.greenhouse-assistant.run` removed by DO; `docs/launchd/` deleted | active (amends D-046, D-051, D-064 item 2, D-065 item 5, D-066, D-068 items 3-4) | [↓](#d-069) |
| D-070 | 2026-11-25 | Validator default model Haiku (`claude-haiku-5-5`); propose stays Sonnet; both set in `config/guardrails.yaml` `models:` and overridable per run with `--model` | superseded in part by D-071 (validator model removed; propose model unchanged) | [↓](#d-070) |
| D-071 | 2026-11-25 | Submit gate answer sources: bank (exact or fuzzy) or LLM answer with high confidence; validator dropped; statuses merged to one `open` status | active (amends D-045 answer-source conditions 1-4, 9; supersedes D-044 and D-070 in part; amends D-027, D-047 status wording) | [↓](#d-071) |
| D-072 | 2026-12-02 | Conditional EEO self-ID: optional (not required) skipped; required gets the decline option from the bank (D-061 aliases), else blank + open row; supersedes the 2026-12-01 always-skip instruction | active (amends D-061 optional-identity clause and alias use; amends D-047 promote covered-drop for EEO rows) | [↓](#d-072) |

## Detail

## D-002
**Owner:** Decision Owner.
- Context: Scope is one supplied Greenhouse URL; LinkedIn and other ATS excluded (`PLAN.md:7-24,43-57`).
- Decision: Target one supplied Greenhouse job URL. No LinkedIn discovery; no other ATS in this POC.
- Rationale: Narrower, measurable end-to-end target. Current LinkedIn code is legacy.
- Revisit when: Decision Owner approves another ATS or multi-job discovery scope.

## D-005
**Owner:** Decision Owner.
- Context: Approved contract lists two hosted-board domains and one URL shape.
- Decision: Accept only HTTPS `boards.greenhouse.io` or `job-boards.greenhouse.io` with `/{board_token}/jobs/{numeric_job_id}`. Reject custom domains and other shapes. D-019 adds normalization of `my.greenhouse.io/jobs/{board}/{id}` to `job-boards.greenhouse.io`.
- Rationale: Strict host validation; the Twitch posting uses `job-boards.greenhouse.io`.
- Revisit when: Verified Greenhouse documentation or approved scope requires another host or path shape.

## D-007
**Owner:** Decision Owner.
- Context: Approved contract assigns reusable private facts to the ignored local profile; unknowns stay null.
- Decision: Reusable facts (citizenship, phone country code, employer history, prior applications, professional links, education, work authorization, sponsorship, non-compete, H-1B history, residency history) live in ignored `config/applicant.yaml`. Listing-specific answers go to a per-job worksheet under ignored `data/`.
- Rationale: Facts apply across applications and should not be re-requested. Unknown values stay null. Resume employment inference is allowed; no other legal or sensitive inference.
- Revisit when: Decision Owner changes profile storage, corrects a fact, or approves a new reusable fact category.

## D-008
**Owner:** Decision Owner.
- Context: DO specified an education preference and fallback; profile schema has an education field.
- Decision: Use `Software Engineering` from the education source when available; use `Computer Science` only if Greenhouse offers no exact `Software Engineering` option. Keep source and per-value review status.
- Rationale: Preserve the resume fact while honouring the DO fallback.
- Revisit when: Decision Owner changes the preference or the target form offers materially different choices.

## D-009
**Owner:** Decision Owner.
- Context: One-URL fit workflow reuses existing criteria against public Greenhouse metadata (`PLAN.md:7-24,43-57`).
- Decision: Start from one supplied hosted-board URL. Reuse deterministic rules from `config/criteria.yaml` and `config/context_rules.yaml` against public title, company, location and posting content. Ignore LinkedIn-only Easy Apply and score-only signals for pass/fail; fail closed on unknown active filters. Do not use `config/searches.yaml` LinkedIn presets, crawl boards, add multi-job queues, or expand ATS support.
- Rationale: Keeps the one-URL boundary while covering inspect, filter, prepare without duplicate criteria files.
- Revisit when: Decision Owner changes fit scope, or verified source semantics require adapter changes.

## D-012
**Owner:** Decision Owner.
- Context: DO answered first Twitch questions in a Lavish questionnaire and designated a subset as reusable.
- Decision: Persist only explicitly reusable facts in ignored `config/applicant.yaml`; other answers stay job-specific. Keep per-value approval before any browser fill. Store no answers in tracked docs or artifacts. Answer collection does not prepare, fill or submit.
- Rationale: Avoid repeated questions while keeping sensitive values local.
- Revisit when: Decision Owner corrects reusable facts, asks for removal, or changes approval or submission policy.

## D-016
**Owner:** Decision Owner.
- Context: Mocked-only POC grew to about 2,700 source lines and 6 root docs with plan, approval and override machinery, and still had no working live run. Nothing set `approval: approved`.
- Decision: Target about 1,000 lines: `discover`, `inspect`, `open`. Drop plan JSON, answers worksheet, override flags, numbered revisions, approval and blocker logic. Root docs: README, AGENTS, PLAN, TASKS, DECISIONS.
- Rationale: Prove the live loop first; add machinery only when a real run needs it.
- Revisit when: A live smoke test shows a concrete need for more structure.
- Later: the command set grew to `discover`, `search`, `inspect`, `open`, `run`, `refill` (D-064). This block is history for the pivot.

## D-017
**Owner:** Decision Owner (absorbs D-001 submit boundary; supersedes D-010, D-013, D-014 and per-value approval).
- Context: D-010 blocked all fills on any required manual field; D-013 and D-014 added plan revisions and a fit override. Together they prevented a working run.
- Decision: `open` prefills only a fixed whitelist (name, email, phone, location, links, resume PDF) from the local profile, reads back each value, and reports field status without values. Unknown or other required fields are left blank for the human and do not block (D-001 blocker wording is overturned here). The human controls final submit. Never click submit or continue, call the application POST, or solve CAPTCHA. Submit is allowed only when the D-045 gate passes and submit is built and tested (SUB-1); until then the tool never submits. Form-answer guessing is per D-027. Profile stays local.
- Rationale: The fixed whitelist plus readback bounds risk; the human reviews and submits everything.
- Revisit when: Whitelist prefill writes a wrong value, scope expands past the whitelist, or submit is built.

## D-018
**Owner:** Decision Owner.
- Context: Legacy LinkedIn code is out of scope. Rollback tarball exists (`PLAN.md` Reference). `fit.py` depended on `context_rules.py` and `job_sections.py`, which are copied into the Greenhouse package.
- Decision: Delete only files confirmed legacy-only (LinkedIn source, tests, config, docs, `jobbot` script) in task L3, after L2 and L4, and only after Decision Owner approves the exact file list. Supersedes D-004.
- Rationale: Legacy code is dead weight, but a wrong deletion is costly.
- Revisit when: The file list is disputed or the rollback copy is lost.

## D-019
**Owner:** Decision Owner (absorbs D-003).
- Context: Project is far from production; process and tests were slowing progress. Legacy SQLite queue is gone.
- Decision:
  1. No new tests unless asked; keep existing ones while cheap.
  2. No database; markdown tables or CSV for saved data.
  3. Ordinary profile facts (name, email, city, employer) may go to an LLM. Never share SSN or government IDs, payment card or bank details, or similar. Street address and ZIP are allowed per D-050. Private profile stays local (ignored `config/applicant.yaml`); PDF resume is upload-only. This relaxes the earlier D-003 rule that no LLM is called in the minimal CLI.
  4. `my.greenhouse.io/jobs/{board}/{id}` URLs are accepted and normalized to `job-boards.greenhouse.io` (extends D-005).
  5. Delete anything not needed, including stale `data/` outputs and generated egg-info.
- Rationale: Speed and simplicity over assurance at POC stage.
- Revisit when: Moving toward production, or sensitive data enters the flow.

## D-022
**Owner:** Decision Owner.
- Context: Owner wants a durable list of jobs worked on, including the job link. D-019 rules out a database.
- Decision: `open` appends one row per job to ignored `data/applications.md` (`date | company | title | url | resume | required-empty | status`). Status starts `prefilled`. Status is set by hand, or by the daily Gmail status read where a status email exists (D-062, TRK-1; D-064). Manual submits stay DO-set (D-059). Repeat runs on the same URL update that row in place. File stays out of Git.
- Rationale: Simple, reviewable, no new dependencies.
- Revisit when: Records need search or sharing, or submit becomes automated (SUB-1).

## D-023
**Owner:** Decision Owner.
- Context: Work had been tracked as flat task IDs. DO set an ordered goal: M1 search, open one posting, fill whole form for review; M2 role-family search params; M3 worker agent fills gaps; M4 guardrails (per-run caps, company denylist); M5 unattended cron run with one-line summary.
- Decision: `PLAN.md` and `TASKS.md` are organised by milestone; task IDs kept. "Applied" in M5 means prefilled and ready for review. Never-submit (D-001, D-017) unchanged. Whether the cron run may submit is an open question, not decided. (Later: cap values set by D-033 and denylist contents by D-060.)
- Rationale: Milestones give a clear order and stop condition without changing tool boundaries.
- Revisit when: DO reorders milestones, sets cap or denylist values, or decides the cron submit question.

## D-027
**Owner:** Decision Owner (absorbs D-020 and D-021; the earlier no-guess rule of D-020 is overturned here).
- Context: M3 worker loop (AGT-1, AGT-2). Questions with no banked answer were left blank and listed in `data/unknowns.md`, so every run needed manual gap filling. DO wants the worker to fill without waiting, with human review as the safeguard.
- Decision:
  1. Code stays deterministic: fetch questions from the Greenhouse API, look up the local answer bank, fill by control type, read back, never submit. No LLM call in code. The agent (in-session LLM, no API key) is used only for judgement: map a question to profile facts, pick the exact option label, draft free text.
  2. Answers live in `config/answers.md` (markdown table, git-ignored; `key | answer | source`). Select answers: exact option match first; otherwise the closest real option by fuzzy matching (rapidfuzz/difflib, minimum score about 60), reported `ok~`. Education controls (school, university, degree, discipline) take exact matches only (D-061). Fuzzy bank-key fills are not submit-eligible until cleared (D-045).
  3. An unknown question (not in `config/answers.md` or confirmed rows in `data/unknowns.md`): the worker always proposes an answer, guessing if unsure, and fills it immediately. Best-effort guesses are marked `guess: review` in the bank. Each proposal is logged to `data/unknowns.md` with status `proposed`, source/confidence and job URL. Legal, attestation, sensitive and self-identification questions are guessed like any other, except optional personal-identity fields (D-061). Free-response and textarea questions: first match the question by meaning against `### Q:` headers in `config/short_form_answers.md` (D-028); fall back to a `low` proposal only when none matches.
  4. DO promotes a proposal by editing the answer and setting status `confirmed`. DO does not move rows between files; row moves are per D-036. The tool reads `confirmed` rows and `config/answers.md`; `proposed` rows are not reused until confirmed.
  5. Human review and never-submit (D-017, D-045) unchanged.
- Amended by D-065: item 1 "No LLM call in code" no longer holds; code may call the LLM (`llm.py`). Item 3 writer is code (`_write_unknowns`), not only the agent.
- Amended by D-071: `proposed` and `unanswered` are merged into one status `open`; confidence is in `note`. The fill uses only `high` answers from this job (item 4's "`proposed` rows are not reused" now covers medium and low).
- Rationale: Wrong guesses are caught at mandatory human review and never reach submit. Confirmed-only reuse keeps unverified guesses from spreading. Deterministic code and free fuzzy matching keep the loop cheap.
- Revisit when: A wrong proposal is submitted or nearly submitted, real submission is enabled (SUB-1), volume makes the manual loop slow (direct LLM API), or DO restores the no-guess rule.

## D-028
**Owner:** Decision Owner.
- Context: DO pasted personal free-response answers into `config/short_form_answers.md` (ignored; `### Q:` headers). Basic facts are in `config/answers.md` and `config/applicant.yaml`.
- Decision: Two question classes.
  1. Basic info (name, contact, work authorization, EEO): answered from `config/answers.md` and `config/applicant.yaml`.
  2. Free response: the worker finds the matching `### Q:` header and tailors that answer to the job title and company. No header match: propose a fresh answer and log it. Tailored output is `proposed` in `data/unknowns.md`. Source file never overwritten.
  No separate `config/facts.md`. Legal, attestation and EEO questions are guessed like all others (proposed, human review). Submit eligibility of tailored responses is set by D-045 (D-055 folded there).
- Amended by D-065: tailoring is done by a code-invoked LLM (`llm.py`). Code-generated answers are agent-generated for D-045 and never count as bank until promoted or confirmed.
- Rationale: Two sources keep facts and prose separate; header lookup avoids sending the whole file per question.
- Revisit when: A wrong proposal is submitted or nearly so, SUB-1 is built, the short-form file outgrows header lookup, or DO changes the policy.

## D-029
**Owner:** Decision Owner.
- Context: R1 (TASKS.md). Filter was loosened for pipeline testing; 53 Verkada matches included sales, legal and marketing. `config/criteria.yaml` holds `allowed_role_terms` and `reject_role_terms`. SRCH-1 was blocked on this.
- Decision: Yes. Role terms gate `discover --filter`. Chosen via Lavish form (`artifacts/archive/answers-form.html`, R1 = yes). Code and `criteria.yaml` edits left to SRCH-1 and DO. DO's starting search noted: role "Software Engineer", location "Mountain View, CA" (not applied here).
- Rationale: DO choice.
- Revisit when: SRCH-1 lands and `discover` returns family-specific lists, or DO reverses the gate or moves to named-family-only gating.

## D-031
**Owner:** Decision Owner (absorbs D-030).
- Context: SRCH-1 needs keyword and location search across boards. Logged-out `my.greenhouse.io/jobs/search` redirects to sign-in. Logged-in search returns JSON-backed results (`artifacts/archive/srch-1-search-test.md`). `search` kept only rows whose listed locations named "Mountain View" (client `at_city`), dropping neighbour postings (Verkada San Mateo, job 5283655007) although `config/criteria.yaml` `allowed_locations` lists San Mateo. EarnIn 8335461 and 8348241 list "Mountain View, CA" while the board API primary location is "Remote, US", so `location.include` rejected them.
- Decision:
  0. Login-based search on `my.greenhouse.io` approved with DO's own account, read-only. DO types credentials and any email code; the agent never handles them. Persistent Playwright Chrome profile at `~/.config/greenhouse-assistant/chrome-profile`, outside the repo, never DO's normal profile. No CAPTCHA or bot-block circumvention; stop and report. Seed board-API route (`config/seeds.md`, `boards-api.greenhouse.io`) kept as fallback. Never-submit unchanged.
  1. `search` keeps the server-side Mountain View picker params (radius) but drops the client city check.
  2. Location is decided only by the existing fit path: `location.include` (`allowed_locations`) and `hybrid_allowed_locations`.
  3. For search rows, fit sees the listed locations alongside the board's primary location (joined in one string). `discover --filter` unchanged (board API location only).
  4. `DEFAULT_SEARCH_PAGES` 8 (was 5); 3 s spacing unchanged.
  Denylist, fit rules, hosted-URL filter, dedupe and `--limit` (default 5) unchanged. Reverses the earlier "exclude neighbours" rule. Supersedes the location part of D-030.
- Rationale: DO approved; `criteria.yaml` is the single location source; server radius keeps results near Mountain View; persistent profile keeps the login out of the repo.
- Revisit when: Greenhouse ToS or account policy changes or blocks the session; DO withdraws approval; session expiry makes search unreliable; the seed fallback replaces it; DO trims `allowed_locations`, `--location` gets a geocode step (SRCH-1b), or search rows should be judged on list locations only.

## D-032
**Owner:** Decision Owner.
- Context: D-029 made role terms gate `discover --filter`, but `allowed_role_terms` stayed score-only in fit, so "IT Engineer" (Vailexa) passed `search` and `discover --filter`. `search --family` keywords (e.g. "Applied AI Engineer") would also be rejected unless handled.
- Decision: A job passes only if its title contains at least one `allowed_role_terms` entry (casefold; punctuation and `_` normalized to spaces; substring match) and no `reject_role_terms` entry. A miss adds `criteria_unmatched:role.include`; missing title adds `metadata_missing:role.include`. Applies to `search` and `discover --filter`. `search --family NAME` adds that family's keyword phrase as an extra allowed title term for that run only. `criteria.yaml` not edited.
- Rationale: Adding the family phrase as a term keeps family queries working without widening the global allowlist (bare "engineer" would re-admit IT Engineer).
- Revisit when: DO wants plural or word-boundary matching, `allowed_role_terms` changes, or family-specific role lists replace the phrase approach.

## D-033
**Owner:** Decision Owner (absorbs D-024).
- Context: M4 asks for per-run caps with values from config (PLAN M4). Only a prefill cap existed (D-024, code constant). The jobs-read cap had no basis because "read" was undefined.
- Decision: Tracked `config/guardrails.yaml` holds `max_read` 50, `max_prefill` 5, `max_pages` 8. Code constants are fallback only.
  - `--limit N` (prefill cap, default `max_prefill`) keeps at most N matches in `discover --filter`, applied after fit filtering and the denylist; the summary line states the cap when it trims. No jobs-read cap was set by D-024 (folded here). "Jobs read" = a posting given a per-job detail fetch (when listing content is missing) and fit evaluation, in `search` and `discover --filter`. Reading stops at `max_read` or when `max_prefill` matches are found, whichever first; denylisted postings are refused without a read. `max_prefill` also caps `open` URLs per call (refused above the cap, no override). CLI `--max-read`, `--limit` (prefill cap), `--pages` override the file for one run. Run summary states `read N/cap`, `matched`, `shown`, `stopped`. Supersedes the "no jobs-read cap" part of D-024.
- Rationale: Fit evaluation is the expensive step, so counting it bounds requests directly. Early stop saves requests. Config makes values reviewable without code edits.
- Revisit when: DO sets different values or wants a different read definition, or the 50 read cap is hit routinely.

## D-034
**Owner:** Decision Owner (recorded by the coordinator's worker on coordinator instruction; DO to confirm).
- Context: AGT-2 was blocked on FRM-1. FRM-1 closed: radio and native `<select>` never observed on live forms, not implemented. AGT-3 Done (offline table test plus live Verkada run, 92 tests). M4 caps and denylist implemented (GRD-1/2/3); verification not yet done.
- Decision:
  1. AGT-2 folded into AGT-1: the worker proposes for all unsupported and missing controls, reporting unsupported items when no answer is possible. AGT-2 row dropped.
  2. M3 In progress: AGT-1 and AGT-4 Ready; integration run in progress (`artifacts/archive/m3-integration-report.md`); AGT-5 added (job title and company in `open`/`search` output).
  3. M4 Done pending verification; GRD-4 added (independent check of caps, denylist, fail-closed).
  DO owns scope and acceptance.
- Later (point-in-time items above are history): M3 Done 2026-11-09; M3 In progress again 2026-11-13 until VAL-2 is done (D-064 item 9; TASKS.md).
- Rationale: Blocked row had no path to unblock; the worker loop covers unsupported controls; tailoring needs title and company; independent check before M4 Done.
- Revisit when: Radio or native select appears on a live form (reopen FRM-1), or GRD-4 finds a fail-open gap.

## D-036
**Owner:** Decision Owner.
- Context: D-027 said DO edits rows but does not move them between files. Workers were at risk of copying rows mid-work (duplicates, lost status).
- Decision: Workers edit rows in place, in the table where each row lives (`data/unknowns.md`, `TASKS.md`, `data/applications.md`). No new files and no copying rows mid-work. At a milestone or stopping point, a consolidation worker moves rows: `confirmed` unknowns to `config/answers.md` (`key | answer | source`, source `you`; DO's answer wins on conflict, reported, never silently overwritten), then removed from `unknowns.md`; `proposed` rows stay until DO confirms; `unanswered` rows for closed jobs dropped only if DO says so. Finished tasks move to the Done table; artifacts get a disposition line and move to `artifacts/archive/` (no deletion without asking). Procedure: `docs/runbooks/answer-bank.md` section 4 (consolidate). DO edits no unknowns or bank row by hand (amended by D-064; DO decisions go through the D-047 review page).
- Rationale: Keeps in-flight work in one place; batch moves at stopping points are reviewable and reversible (backup of `config/answers.md` first).
- Revisit when: Consolidation causes lost or duplicated rows, DO wants per-edit moves, or `config/answers.md` gains a different schema.

## D-038
**Owner:** Decision Owner (Coordinator default, GRD-4 item 1; revisit on DO feedback). Status line: confirmed by DO 2026-11-09 (D-039 option C: keep).
- Context: GRD-4 (`artifacts/archive/grd-4-report.md`, check 4). Plain `discover` (no `--filter`) lists all jobs of a denylisted board (Anthropic: 677 jobs). D-025 and the denylist audit say the denylist applies to `discover --filter` and `open`.
- Decision: Plain `discover` stays unrefused for denylisted boards; listing is read-only and applies nothing. `discover --filter` (`company_denylisted`) and `open` (refused before browser) still refuse.
- Rationale: Matches D-025 scope literally; the denylist guards applications, not reading job lists. CLI unchanged.
- Revisit when: DO wants plain `discover` refused too (one-line change in `cli.py` no-filter branch), or a denylisted board's listing is shared or saved.

## D-039
**Owner:** Decision Owner (coordinator rule recorded by worker on coordinator instruction; DO to confirm).
- Context: Open M4/M5 questions (denylist aliases, caps, D-038, M5 schedule) and 40 proposed unknowns were pending. DO answered in one Lavish page (`data/answers-review.html`, ignored).
- Decision:
  - Coordinator rule: use Lavish for any batch of 2+ DO questions; one page, one queued feedback prompt.
  - A (denylist): seven pending aliases kept (YouTube, Facebook, Instagram, WhatsApp, AWS, Twitch, GitHub). Waymo not added. No other names. Later changed for removed names by D-060.
  - B (guardrails): `max_read` 50, `max_prefill` 5, `max_pages` 8 kept (confirms D-033).
  - C (D-038): plain `discover` stays unrefused. No code change.
  - D (M5 schedule, prefill only): daily at 09:00 local; search "Software Engineer" only; summary line to `data/runs.md`. Scheduler: launchd recommended, confirmed before install (installed per D-051, archived). Submit stays disabled.
  - E (unknowns): 38 proposed rows confirmed and moved to `config/answers.md` (source `you`); bank 28 to 65 (37 appended, 1 changed: key `gender`); 2 proposed rows skipped; 1 unanswered kept; `data/unknowns.md` 41 to 3 rows.
- Rationale: One review surface cuts round trips; defaults confirmed; consolidation follows D-036 with backups and count checks.
- Revisit when: DO picks a different scheduler or search scope, or changes a confirmed answer; a wrong proposal is submitted (D-027); or submission is enabled (SUB-1).

## D-044
**Owner:** Decision Owner (default; coordinator defaults set while DO did not answer the open items; recorded by VAL-1 worker). Absorbs D-041: validator yes, scope all proposed rows, quality pass only (not a submit gate, D-045).
- Context: Haiku-proposed answers can be wrong; DO asked for a stronger second model to validate guesses (D-041, folded here). The model and the resume PII question were left open. VAL-1 was blocked on both.
- Decision:
  - Model: `opencode/claude-sonnet-5-5`, set explicitly on the validator subagent call (subagents default to Haiku). Model default amended by D-070 (validator now Haiku).
  - Input: question, options, answer, basis note, job title and company, and resume text. Resume text is the family `resume.md` with contact lines dropped (email, phone, URL or handle site). Street address and suite/apt lines are no longer dropped (D-050). No profile facts. Never send IDs, payment details or passwords.
  - Scope: all `proposed` rows for the job URL.
  - Result per row: `accept`, `revise` (validator's text replaces `answer`), or `flag` (row left for DO; blocks submit only through D-045 condition 2, since the validator is not a gate; D-064). Recorded in `note` as `validator=accept|revised|flag - reason`. Only the orchestrator writes `data/unknowns.md`.
  - Procedure: `docs/runbooks/validator.md` section 1. Submit-gate line superseded by D-045.
  - Amended by D-065: the validator may be invoked by code (`llm.py`) with the same default model and sanitized input; a code-invoked reviewer writes the `accept`/`revise`/`flag` marks. The resume sanitizer moves into code (currently inline in `docs/runbooks/validator.md` section 1). Validator payload stays sanitized resume plus question rows only.
- Rationale: Sonnet is the coordinator's stronger model without a new provider. Dropping contact lines resolves the resume PII concern; note-field recording avoids a schema change.
- Revisit when: DO picks another model or input; a flagged or revised row is wrong; the sanitizer misses or over-drops lines; or a PDF text extractor is added.
- Superseded in part by D-071 (2026-11-25): the validator (`validate` command, marks, `docs/runbooks/validator.md`) is dropped. The resume sanitizer stays in code (`sanitize.py`); its rules move to `docs/runbooks/answer-bank.md` section 2.

## D-045
**Owner:** Decision Owner (absorbs D-040, D-055, D-057; supersedes D-040 condition 1 and the D-044 submit-gate line).
- Context: DO set submit policy (b) (D-040): the tool may submit only when the full gate passes. D-040 required every proposed answer to be `high` confidence and validated; VAL-1 showed all validated rows were `low`, so that gate could not pass. DO changed the eligibility rule to bank-only answers. Submit is not implemented.
- Decision: The tool may submit only when ALL conditions pass (fail closed; any failure blocks submit and leaves the form for DO):
  1. Bank-only answers. Every answer filled came from the answer bank (`config/answers.md`) or from `confirmed` rows in `data/unknowns.md` (DO-confirmed). Exact-key and alias bank fills count as bank.
  2. No agent-generated answer. If any answer for the job is agent-generated (any `proposed` row used, any `source=agent`, any tailored free response not cleared under 3, or any fuzzy `ok~bank` fill not cleared under 4), do NOT submit.
  3. Tailored free response (D-028) counts as bank only for a simple substitution of company name, job title or role name, team or product name, or role field swap (e.g. "full stack" to "data engineering"). Any other change (new, removed or reworded claims or sentences, or an answer written fresh with no header match) is agent-generated. Workers cannot classify or promote. A reviewer (Coordinator, or validator run with explicit model `opencode/claude-sonnet-5-5`) compares tailored text with its source and writes the mark in the `note` of the `data/unknowns.md` row: `validator=substitution` (counts as bank) or `validator=generated` (blocks submit); note fields are `;`-separated. Unmarked tailored rows count as agent-generated until reviewed. The reviewer never edits `config/short_form_answers.md`. The same `validator=substitution` mark also clears a fuzzy `ok~bank` fill under condition 4(i) (D-064). Procedure: `docs/runbooks/validator.md` section 2.
  4. Fuzzy bank fill (`ok~bank`): the fuzzy rule (`answers.py` `_FUZZY_COVER` 0.5, `_FUZZY_LEN` 1.5) is unchanged, but a fuzzy fill does NOT count as bank until either (i) a reviewer marks it `validator=substitution`, or (ii) DO makes the question text an exact `key` or alias in `config/answers.md`. Until then it blocks submit like a `proposed` row.
  5. Required-empty is 0 and no required control is `missing`.
  6. The job passes fit criteria and the company denylist.
  7. Submit cap per run: 5. The first 3 tool submissions need DO approval before the click. DO's manual submits do not count toward this (D-059).
  8. After each submit, report generated and used answers, split bank vs agent; record in `data/runs.md` and `data/applications.md` (status `submitted`).
  9. The validator (D-044) stays a quality pass on proposals, not a submit gate.
  10. Never-submit (D-001, D-017) stays in force until submit is implemented and tested (SUB-1).
- Rationale: Bank and confirmed answers are human-reviewed; agent-generated answers never reach submit without a human reviewing the filled form. Gated submit chosen over never-submit; caps and first-3 approval keep first runs human-checked. Unmarked and unverified text stays blocked, so the default is safe.
- Tradeoffs: Many dropdown and basic fills block submit until their keys are exact (`answers.md` rows have no note field, so a fuzzy fill is cleared by a `substitution` mark on its `data/unknowns.md` row (i) or by a DO exact key (ii)). A wrong `substitution` mark would let generated text count as bank; the substitution call is a model judgement.
- Revisit when: Submit is implemented and tested (SUB-1); a wrong answer is submitted or nearly so; cap or first-N approval changes; DO changes the bank-only rule or the substitution list; the cron run is considered for submit (PLAN open question); or the validator is needed as a gate again.
- Amended by D-064: condition 3 mark also clears fuzzy fills under 4(i). Other conditions unchanged.
- Superseded in part by D-071 (2026-11-25): conditions 1-4 and 9 are replaced by the answer-source rule in D-071; conditions 5-8 and 10 are unchanged.
- Amended by D-065: condition 3 reviewer may be code-invoked and writes the `validator=substitution` or `validator=generated` mark. Code-generated answers (`proposed` rows, tailored responses, validator output) are agent-generated for this gate. Other conditions unchanged; submit remains unbuilt (SUB-1).

## D-046
**Owner:** Decision Owner.
- Context: DO wants to start runs manually, not on a schedule. `run` previously prefilled headless and closed the browser on exit. DO may be away for hours, so the tool must not wait. (Schedule added later: see amendment below.)
- Amended by D-064: a daily 09:00 local launchd run (D-051, installed) is live. It is prefill-only, never submits, and writes its summary line to `data/runs.md`. Manual `run` remains allowed.
- Amended by D-069: launchd dropped; no scheduled run. Manual `run` and `daily` remain allowed.
- Decision:
  - `run` prefills in a headed Chrome window, exits immediately with no Enter wait, and leaves one tab per prefilled job open for later review.
  - Chrome launched detached (own process group) with a local-only remote-debugging port (127.0.0.1), driven via Playwright `connect_over_cdp`. The tool never closes it.
  - Each run uses a fresh user-data-dir under `~/.config/greenhouse-assistant/review-windows/`, never the `search` profile.
  - `open` (Enter wait, closes) and `--headless` unchanged. Never submits. Summary line, `data/runs.md` row, exit codes, caps, denylist and login-needed behaviour unchanged.
  - Implemented in `cli.py` (`_launch_detached`, `_chrome_binary`, `_run` with detach).
  - Tradeoffs: window does not share the search login (public pages); old profile dirs accumulate; any local process can attach to the debug port while a window is open; login-needed path untested live.
- Rationale: Browser survives process exit without a long wait; a separate profile avoids singleton-lock conflicts.
- Revisit when: Any tradeoff bites; or the scheduled run's window or headless behaviour changes.

## D-047
**Owner:** Decision Owner (amendment 2026-11-09T20:50:33Z, Owner: Decision Owner).
- Context: The loop leaves `proposed` and `unanswered` rows in `data/unknowns.md`. DO reviewed the 2026-11-09 queue (55 rows, 34 entries) in `artifacts/unknowns-review-data.md` and set per-entry decisions.
- Amended by D-064: DO no longer edits `data/unknowns.md` or `config/answers.md` rows by hand. DO decisions reach the files only through the review page and the promotion worker (supersedes the hand-edit wording in D-027 item 4 and D-036).
- Amended by D-071: the `proposed` and `unanswered` statuses are merged into `open`. The review page lists rows needing review (no answer, or medium/low confidence); Apply is unchanged.
- Amended by D-065: review moves from Lavish to a persistent local review server (stdlib `http.server`, 127.0.0.1 only, per-run token, Origin and Host check on POST). On submit the handler writes the decisions file and promotes or moves rows in code (backup and count check kept); no agent in between. DO still never hand-edits unknowns or bank rows.
- Decision:
  - Flow: `docs/runbooks/answer-bank.md` section 4. Coordinator builds one Lavish page; DO confirms, edits or skips; a promotion worker writes the files. DO never edits state files.
  - Bank facts and job-specific questions go to `config/answers.md` by key. Free response goes to `config/short_form_answers.md` with header = question.
  - Applied 2026-11-09: queue 55 to 0; bank 65 to 82; short-form 13 to 15 sections. Changed: `gender` to "I don't wish to answer"; `how did you hear about this opportunity` to "LinkedIn"; `personal information policy` to "Acknowledge". Skipped: pronouns (figma), Figma Additional Information, itD start/end dates. Keys for "how did you hear about twilio/us" mapped to the existing key (not added).
  - Amendment: before guessing any textarea or free-response question, match it by meaning against `### Q:` headers in `config/short_form_answers.md`; use a match (company and title swapped); fall back to a `low` proposal only when none matches. `run` only prefills, so its unanswered rows need the loop before review.
- Rationale: One review page keeps DO's time short; the worker keeps banks clean and the queue empty.
- Revisit when: The queue grows past one review page; a promoted key misses a live form; or DO changes the skip rules.

## D-048
**Owner:** Decision Owner (iteration 2 is a worker note on the same decision).
- Context: Loop iteration 1 test run (2026-11-09). Review windows were not refilled after answers were banked. `max_prefill` had drifted to 10 in config. Live labels missed bank keys. The Coordinator answered Lavish review questions in DO's place for loop iterations 1..N.
- Decision:
  - (a) `refill` command and `data/review-window.json`: answers saved after a run are filled into the still-open window's tabs (README and `docs/runbooks/prefill.md` section 4). Implemented.
  - (b) `max_prefill` restored to 5 (D-033). `run --limit N` overrides the cap for one run.
  - (c) Fuzzy bank-key matching (`answers.py` `bank_key`) and decline synonyms (`answers.py` `_DECLINE`) approved by DO.
  - (d) `config/short_form_answers.md` is a code answer layer for free-response questions (`cli._plan` free layer, text/textarea only, strict key match).
  - (e) Test-mode impersonation: rows the Coordinator banked in DO's place have source `impersonated`. These rows are unreviewed and MUST NOT count as DO-confirmed for the D-045 gate. Promoted for 10 rows by D-049.
  - Iteration 2 added aliases (`linkedin url` to `linkedin profile url`; EarnIn immigration label); refill drops unknown rows the live form already holds.
- Rationale: Refill lets a later `run` finish open tabs; fuzzy matching and decline synonyms cut required-field misses; impersonation kept the loop testable.
- Tradeoffs: Impersonated bank rows can carry wrong answers.
- Revisit when: DO reviews the `impersonated` rows and purges or confirms them; or submit is built (the gate must then exclude `impersonated` rows).

## D-049
**Owner:** Decision Owner.
- Context: The applicant has only ever worked at Amazon. Employment-history questions about other companies were answered from scattered bank rows, and `impersonated` rows (D-048 (e)) were unreviewed.
- Decision:
  - (a) Hard rule: an employment-history question about a named company ("have you ever been employed at X", "have you previously worked for X", "are you a current or former employee of X", "have you worked with X before (employment history)") is answered No when X is not Amazon and Yes when X is Amazon or AWS. Several companies: all Amazon gives Yes; none Amazon gives No; mixed falls through. Applied in `cli._plan` before any bank layer via `answers.py` `employment_history_option` (select and multi only; employer fact mirrors `config/applicant.yaml` `employment.employers_ever_worked: [Amazon]`). Not triggered by previously applied, referral, relatives, non-compete or restrictions, current-employer questions (bank), work authorization, or "with us". Ambiguous goes to the bank.
  - (b) The 10 `impersonated` rows in `config/answers.md` are promoted to source `you` (DO-confirmed). Backup taken outside the repo. Supersedes the D-048 (e) caveat for those rows only.
- Rationale: A deterministic rule removes a class of wrong answers the bank could not cover for every company name; promotion clears the review backlog DO already approved.
- Tradeoffs: Pattern-based; a new phrasing falls through to the bank (fail closed), so coverage can lag. Promoted rows are not re-reviewed.
- Revisit when: DO's employment history changes (update the rule and `applicant.yaml`); a false positive appears in an `open` run; or the wording of employment questions changes.

## D-050
**Owner:** Decision Owner (gives the address decision explicitly; supersedes the street-address parts of the PII rules in `AGENTS.md`, D-044 and `docs/runbooks/answer-bank.md` section 1).
- Context: Live Greenhouse forms ask for a mailing address (EarnIn 8335327, required). Previous rules left it for DO, which blocked submit. DO instructed that agents may handle the street address. Any DO-only address or ZIP rule is superseded (D-064).
- Decision:
  - (a) Agents may use the street address and send it to the LLM. Value lives only in `config/applicant.yaml` (gitignored) as `street_address` and `postal_code`; `config/applicant.example.yaml` holds placeholders only.
  - (b) `open` fills address questions from profile (`answers.py` `profile_address`, before bank layers): label `address`, `street address`, `address line 1` gives street; `mailing address`, `home address`, `current address`, `what is your (primary) (mailing) address` gives `street, city, state postal`; `zip`, `zip code`, `postal code`, `zip/postal code` gives postal. Exact normalized label only; any missing part falls through to the bank.
  - (c) The resume sanitizer in `docs/runbooks/validator.md` section 1 no longer drops street or suite/apt lines. Email, phone and URL lines are still dropped.
  - (d) Still prohibited: SSN and government IDs, payment card or bank details, passwords, latitude and longitude.
- Rationale: Matches DO instruction; the real mailing address is needed for required fields. Value stays out of Git and out of examples.
- Revisit when: DO changes the address policy; a wrong address reaches a form.

## D-052
**Owner:** Decision Owner (consent given on the Lavish review page).
- Context: D-043 set the never-submit bullet to D-040. D-045 then changed the eligibility wording to bank-only answers. The `AGENTS.md` bullet still cites D-040.
- Decision:
  - (a) The never-submit bullet in project `AGENTS.md` follows D-045 wording: submit only when every answer comes from the bank or DO-confirmed rows, with no agent-generated answers, and the rest of the D-040 gate passes. Until SUB-1 is built, never submit.
  - (b) Gmail (`one`): the connection keeps `full` access for now. A read-only connection needs DO to complete new consent in the browser. Old key `<gmail connection key; see local one config>` stays until DO approves deletion. No Gmail change made by the agent.
- Rationale: DO confirmed the submit rule; the Gmail scope change needs browser consent only DO can give; the old key may still be in use.
- Revisit when: SUB-1 is built or tested; DO completes read-only consent; or DO approves deleting the old Gmail key.

## D-053
**Owner:** Decision Owner (decision: leave the windows open until DO says otherwise).
- Context: The Coordinator's batch asked to close the review browsers. The check at 2026-11-10 found Chrome processes still running with remote debugging: `data/review-window.json` names live pid 97953 (saved 2026-11-10, EarnIn and other job tabs). The earlier check that they were already gone was wrong.
- Decision: Review windows stay open. The agent did not kill them. `data/review-window.json` is kept: it is the live pointer `refill` uses (D-048 (a)).
- Rationale: Killing a window would drop unreviewed tabs and unlanded work; DO decides when to close.
- Revisit when: DO approves closing; or DO closes the windows (then `review-window.json` can be removed).

## D-054
**Owner:** Decision Owner (explicit DO instruction to amend the PII bullet in `AGENTS.md`; also `docs/runbooks/answer-bank.md`, and the D-044 status line).
- Context: D-050 allowed agents to use and send the street address and ZIP, but the `AGENTS.md` PII bullet still said never send street address.
- Decision: The `AGENTS.md` PII bullet now allows street address and ZIP (D-050). SSN and government IDs, payment card or bank details, passwords, latitude and longitude, and similar stay prohibited. `docs/runbooks/answer-bank.md` and the D-044 status line follow D-050.
- Rationale: DO instruction; removes the stale rule that blocked address fields.
- Revisit when: DO changes the address policy again.

## D-056
**Owner:** Decision Owner.
- Context: Three Verkada and Atomic Machines form questions had agent-proposed answers only (`proposed`, source `agent`). Four `config/answers.md` rows had source `derived`, `guess`, or "Decision Owner to confirm". Review ran as one Lavish page (`data/bank-review.html`, gitignored, deleted after apply).
- Decision: DO confirmed all 7 rows as shown (no edits, no removals).
  - Moved to `config/answers.md` (source `you`) and removed from `data/unknowns.md`: 3 rows (Linux experience: Yes; 3 years systems software: Yes; onsite five days Mon-Fri: Yes).
  - Kept in `config/answers.md` with source changed to `you`: 4 rows (veteran status; everpure previously worked; everpure deemed export; discipline).
  - Counts: `config/answers.md` 91 to 94 rows; `data/unknowns.md` 12 to 9 rows; conflicts 0. Backups taken outside the repo.
- Rationale: DO review of agent guesses and derived bank rows per D-027, D-036, D-047, D-045.
- Revisit when: A confirmed answer proves wrong on a real form, or a new derived or guess bank row appears.

## D-059
**Owner:** Decision Owner (absorbs D-058; amends D-058 for the Verkada master's row).
- Context: D-058 (folded here) settled the fuzzy-bank review for five jobs (Verkada 5283637007, PlayStation Global 6237581004, SpaceXSI Kernels 5286869007, SpaceXSI Training 5286879007, Atomic Machines 4478735009). DO submitted all five jobs himself on 2026-11-10. The tool did not submit any of them. Tracker still showed `prefilled`.
- Decision:
  - Exact bank keys confirmed (source `you`, in `config/answers.md`): Verkada master's OR bachelor's: Yes (changed from No by DO; D-058 had No); Verkada onsite five days per week at San Mateo: Yes; SpaceXSI "If working in the US, will you now ... sponsorship": No (both jobs); SpaceXSI "How did you hear about us?": LinkedIn (both jobs); Atomic "Are you legally allowed to work in the United States?": Yes.
  - SpaceXSI "Full Legal Name in Native Language" added as an exact key, answer = applicant's full legal name (value kept in gitignored `config/answers.md`), source `you`. Its two `unanswered` rows removed from `data/unknowns.md`.
  - Stale proposed rows left as they are: Atomic current location (bank alias covers it); SpaceXSI Kernels preferred coding language (still proposed).
  - `data/applications.md`: the 5 rows set to `submitted` (one row per URL; date column holds the prefill timestamp only).
  - Submit code not started. No `open`, `refill` or live-browser work for these jobs.
  - DO manual submits do not count toward the first-3 approval rule in D-045 (the rule counts tool submissions only).
- Rationale: Tracker and bank must match what was actually submitted, so later runs do not treat submitted jobs as open and the native-name answer is bank-only.
- Revisit when: The submit gate is built (SUB-1), or DO wants manual submits counted toward the first-3 approval rule; the Verkada master's answer proves wrong on a real form; the preferred coding language row is needed for submit.

## D-060
**Owner:** Decision Owner (absorbs D-025 and D-035; denylist rules restated here).
- Context: DO hand-edited `config/denylist.md` on 2026-11-10. Removed: Uber (Uber Technologies) (Uber Freight), Anthropic, Apple, Microsoft (GitHub), Netflix, Stripe, Snap Inc. (Snapchat). Added: Figma. Unchanged: Google (Alphabet) (YouTube), OpenAI, Amazon (AWS) (Twitch), Meta (Facebook) (Instagram) (WhatsApp) (Meta Platforms). Original high-value seed (GRD-2) and D-039 "keep aliases, no other names" are superseded for the removed names only.
- Decision:
  - Denylist file `config/denylist.md`, one `- Company` per line, optional `(alias)`. Current list: Google (Alphabet) (YouTube), Figma, OpenAI, Amazon (AWS) (Twitch), Meta (Facebook) (Instagram) (WhatsApp) (Meta Platforms).
  - Match on normalized names (lowercase, punctuation removed, Inc/LLC/Corp/Ltd dropped): equal, or rapidfuzz ratio >= 85, or every entry word present in the company name (`Google Cloud` matches `Google`). Single-word entries of 5 characters or fewer (`Snap`, `Apple`, `Uber`, `Meta`) match by equality or similarity only, not word-subset. Legal and subsidiary names are listed as explicit aliases.
  - `discover --filter` rejects a denylisted board (`company_denylisted`); `open` refuses before any browser action. Plain `discover` is not refused (D-038).
  - A missing or blank company name is refused, not skipped: `company_missing` in `filter_board` (discover and search rows) and in `open` preflight.
  - The file header comment still says "all kept" (stale; left as is).
- Rationale: DO's own list choice. Errs toward refusing; threshold 85 avoids short-name false positives; exact-only for short names avoids false refusals; a missing name must not disable the check. Trade-off: unlisted subsidiaries of short names (e.g. `Meta Hospitality`) do not match.
- Revisit when: DO edits the list or wants the removed high-value peers (Uber, Anthropic, Apple, Microsoft, Netflix, Stripe, Snap) back; a wrong refusal or miss is seen; a short-name subsidiary needs refusal (list it as an alias).

## D-061
**Owner:** Decision Owner (absorbs D-037; the identity-field rule is amended here).
- Context: DO feedback after applying manually. BitGo 8880855002 (6+ YOE) passed fit; itD 4482772009 school filled wrong; itD sexual orientation and other demographic questions were left unfilled.
- Decision:
  - Optional personal-identity fields (pronouns, gender identity, sexual orientation, similar) with no profile fact: if a bank decline row ("I don't wish to answer") covers the label, fill decline (see EEO below). Otherwise leave blank and report key and label. Every other unknown gets a guess per D-027, required or optional.
  - Budget: every `open` run counts toward the budget, including verification runs. Maximum 3 runs per job (run 1 plus 2 reruns).
  - Runbook is `docs/runbooks/prefill.md` (tracked; moved from `artifacts/`). Corrections: title and company from the `open` job line; a header naming another company is swapped and its title reported; no `|` in notes; unlabeled checkbox key `checkbox:<id>` (can take `proposed`); bank value not in page options falls through to proposals.
  - YOE: `"required": "required"` added to `HEADER_KINDS` (`job_sections.py`) so bold "Required" sections feed `max_required_yoe`. BitGo now fails; no other tracked job flipped (31 checked).
  - School: education controls (school, university, degree, discipline) take exact option matches only; no closest-option pick, no fuzzy `ok~` readback; unmatched is left unanswered (`mismatch`). Untested live.
  - EEO: 4 `_ALIASES` map itD's gender identity, racial/ethnic, sexual orientation and disability labels to existing "I don't wish to answer" bank rows (amends D-037: decline rows are filled). No new bank values.
  - xAI 5286971007: skipped by DO's choice; no fit-rule change (5+ YOE stays allowed).
  - Tracker (`data/applications.md`): 4482772009 and 8187581003 `rejected` (company rejections); 6233298004 `submitted`; 5286971007 and 8880855002 `skipped`. Statuses are free text; `rejected` is now in use.
- Rationale: Narrowest fixes for observed misses.
- Revisit when: School or EEO fill misfires live, or another header variant hides a YOE requirement.

## D-062
**Owner:** Decision Owner (absorbs D-042).
- Context: The submit step needs the emailed Greenhouse security code (D-042, folded here). DO wants application status updates. Options: (1) agent logs into DO's Gmail in a browser profile; (2) daily read of status emails via `one` Gmail, updating `data/applications.md`.
- Decision: Option 2. The agent may read Gmail via the `one` skill for two things only:
  1. Security code, for the submit step only: sender must be Greenhouse; subject must be the Greenhouse security code; newest matching message only; the code is never stored (used once, then discarded).
  2. Status emails: Greenhouse and applied-company application-status emails, with a narrow sender and subject filter, read-only use, and tracker status updates only; no email content stored beyond the status and date.
  The Gmail connection is `full` access (D-052); the read-only limit is procedural.
- Rationale: Reuses the working `one` connection; no browser login session on the agent side.
- Revisit when: Gmail scope changes, emails prove unparseable, or DO withdraws access.

## D-063
**Owner:** Decision Owner.
- Context: Worker check (2026-11-12): nothing reads `data/applications.md` in `discover`, `run` or `open`. `_record_application` (`cli.py:423-441`) only upserts by exact URL. Submitted, skipped and rejected jobs can be re-surfaced and re-prefilled.
- Decision: Any row in `data/applications.md` counts as tracked, whatever its status (status is free text). Key is (board token, job id) from the url via `parse_job_url`, so `boards.`, `job-boards.` and `my.` forms match. `discover` lists tracked jobs labelled `tracked` and does not evaluate them; `run`/`search` drop them before caps and report `N already tracked`; `open` on an explicit URL warns and proceeds. Fit-rejected jobs are not cached; they are re-scored each run so rule fixes apply. Implemented 2026-11-14 (commit `80920da`, SKIP-1); checked offline (URL forms, cap not consumed, missing file, real board), no live `run`.
- Rationale: Stops re-surfacing and re-prefilling handled jobs; daily run's cap of 5 is not spent on them. `prefilled` rows are skipped too, so retry a job with `open <url>` or by deleting its row.
- Revisit when: Reposts under new ids slip through, or DO wants fit rejects cached.

## D-064
**Owner:** Decision Owner.
- Context: 2026-11-13 memory audit (`artifacts/memory-audit-state.md`) found conflicting live rules across AGENTS.md, PLAN.md, TASKS.md, DECISIONS.md and config docs, and a history file that claimed to be verbatim but was condensed. DO approved the resolutions below.
- Decision:
  1. Archive: `artifacts/archive/decisions-history.md` is condensed, not verbatim; its header is corrected. Git HEAD holds the pre-restructure text. This file is canonical for live rules.
  2. D-046 amended: a daily 09:00 local launchd run (D-051, installed) is live. It is prefill-only and never submits. Manual `run` remains allowed. (Amended by D-069: no scheduled run.)
  3. D-045 amended: the `validator=substitution` mark also clears a fuzzy `ok~bank` fill under condition 4(i). Other conditions unchanged.
  4. D-050 governs street address and ZIP. Any DO-only rule on them is superseded; agents may use and send them (D-054).
  5. D-047 amended: DO no longer edits `data/unknowns.md` or bank rows by hand; DO decisions go through the D-047 review page and promotion worker. Retires the hand-edit wording in D-027 item 4 and D-036.
  6. D-022 amended: status is set by hand, or by the Gmail status read (D-062, TRK-1) where a status email exists. Manual submits stay DO-set (D-059).
  7. Cron submit stays "no" until DO decides (PLAN open question).
  8. Dates: date-only UTC (`YYYY-MM-DD`) timestamps are the project convention for records; the global second-precision rule does not apply here.
  9. Docs: `docs/policy.md` is the ID-tagged summary of live rules; DECISIONS.md is canonical and wins on conflict. AGENTS.md is kept to pointers. M3 stays In progress until VAL-2 is done.
  10. Clarifications, no behaviour change: a validator `flag` (D-044) leaves the row for DO and blocks submit only through D-045 condition 2 (validator is not a gate). Command set is `discover`, `search`, `inspect`, `open`, `run`, `refill`; the D-016 three-command scope is history.
- Rationale: One live rule per topic, matching what the code and scheduler do; DO approval recorded in one place.
- Revisit when: SUB-1 is built and tested; DO decides the cron submit question; DO changes the address, substitution or schedule policy; read-only Gmail consent is completed; or `docs/policy.md` drifts from this file.

## D-065
**Owner:** Decision Owner.
- Context: Decision Owner pivot, 2026-11-23. The agent-in-the-loop design (in-session LLM does judgement; Coordinator and workers edit state; Lavish review; promotion worker) is replaced by code. D-027 item 1, D-028, D-044, D-045 condition 3 and D-047 are amended below.
- Decision:
  1. Deterministic code pipeline. An LLM is called from code only where judgement is needed. The agent is not in the loop for those steps.
  2. LLM calls come from code by direct HTTP to OpenCode Zen (`https://opencode.ai/inference/anthropic/v1/messages` for Claude models; Bearer auth), stdlib `urllib`, new module `src/greenhouse_apply_assistant/llm.py`. API key is env var `OPENCODE_API_KEY` only; never in Git, logs or reports. Model per call stays configurable (validator default per D-044).
  3. Code may write `data/unknowns.md` rows via `_write_unknowns` (`cli.py:264-304`): `proposed` rows from LLM output, validator marks (`accept`/`revise`/`flag`; `validator=substitution`/`generated`) and tailored free responses. Code-generated answers are agent-generated for D-045 and never count as bank until promoted or confirmed.
  4. Promotion of DO decisions into `config/answers.md` and `config/short_form_answers.md`, and the matching `unknowns.md` row update, moves from a promotion worker to code, keeping backup and count check. This is per-decision promotion only. It does not amend D-036; row consolidation is out of scope (D-066).
  5. Lavish is replaced by a persistent local review server (stdlib `http.server`, 127.0.0.1 only, per-run token, Origin and Host check on POST), kept running (e.g. launchd KeepAlive) so the page is waiting when DO returns. On submit the handler writes the decisions file and promotes or moves rows in code; no agent in between. Google Form or any hosted medium rejected: it would send answers and resume-derived text off-machine and needs a poller.
  6. PII rules unchanged (D-019, D-050, D-054). The resume sanitizer (currently inline in `docs/runbooks/validator.md` section 1) moves into code. Validator payload stays sanitized resume plus question rows only.
  7. Scheduled 09:00 run stays prefill-only (no LLM call) for now. Submit gate SUB-1 stays unbuilt; never-submit unchanged. Gmail via `one` unchanged (D-062, D-052).
- Amended by D-066 (consolidation out of scope, D-036 untouched; review command name; promotion scope) and D-067 (Airflow orchestration; item 7 scheduling; superseded by D-068: Airflow dropped, see D-068).
- Rationale: Removes the agent from routine judgement and state-writing steps. Answer data and resume-derived text stay on the machine. A persistent local page avoids a hosted medium and a poller.
- Revisit when: The LLM module and review server are built and verified; or cost or API key handling becomes a problem.

## D-066
**Owner:** Decision Owner (amends D-065 items 4-5; D-036 untouched).
- Context: Pivot (D-065) needs review and promotion code. Question whether row consolidation (D-036 row moves at milestones) belongs in the pivot. Decision Owner amendment, 2026-11-23.
- Decision:
  1. Consolidation is out of scope for now: no batch row movement under D-036 or `docs/runbooks/answer-bank.md` section 4 consolidate, and no artifact row consolidation. D-036 is untouched and stays in force as written.
  2. Focus is workflow change outside consolidation: LLM proposals and validator marks (LLM-1, LLM-2), code promotion of per-decision review results (PROMO-1), review server (REV-1), Airflow (D-067; see D-068).
  3. Review command: `greenhouse-assistant review-server`. Stdlib `http.server`, 127.0.0.1 only, per-run token, Origin and Host check on POST, persistent (D-065 item 5). Built by a code worker (REV-1).
  4. On submit, code promotes the decided rows into `config/answers.md` and `config/short_form_answers.md` and updates the matching `data/unknowns.md` rows (`promote` logic, PROMO-1). Per decision only. Backup written outside the repo before any write; count check before and after; any mismatch aborts and reports. No agent in between.
- Rationale: Per-decision promotion covers DO's review without batch moves; keeps the pivot narrow; a named command makes the review server scriptable for launchd and `daily` (Airflow dropped, see D-068).
- Revisit when: Consolidation is requested or D-036 is reopened by a new decision; the count check fails in live use; or lost or duplicated rows appear.

## D-067
**Superseded by D-068 (2026-11-25).** Airflow was built on 2026-11-23 and is removed; the text below is history.

**Owner:** Decision Owner (amends D-065 item 7 scheduling only; launchd job untouched).
- Context: The daily flow now has several steps (prefill, LLM propose, LLM validate, build review page; then review decisions and code promotion). Decision Owner has Airflow experience. The live launchd 09:00 job (D-051, D-064) is prefill-only.
- Decision:
  1. Orchestration: Apache Airflow, local standalone. Installed only through an optional project extra in the project venv, not a core dependency. DAGs live under `dags/` in the repo.
  2. DAG `greenhouse_daily`: prefill run, then LLM propose answers, then LLM validate, then build the review page. The persistent review server (D-065 item 5, D-066) takes decisions; on submit, code promotes rows. The review server is not a DAG task. The DAG ships paused.
  3. Until DO verifies the DAG: the scheduled run stays prefill-only with no LLM call (LLM steps gated off by default). The launchd job `com.greenhouse-assistant.run` (D-051) stays untouched: do not edit, unload or remove it until DO verifies the DAG and says so.
  4. Submit stays unbuilt (SUB-1). The DAG never submits (D-017, D-045).
- Rationale: Airflow gives task-level retries, run history and visibility for a multi-step daily flow; Decision Owner has the experience. Standalone and optional keeps the POC footprint small.
- Tradeoffs: Airflow setup and maintenance cost on a POC; a second scheduler exists until the launchd job is retired.
- Revisit when: Airflow setup or upkeep is too heavy for a POC. Fallback: launchd plus CLI commands (`run`, LLM steps, `review-server`). Also when DO verifies the DAG and decides whether to retire the launchd job.

## D-068
**Owner:** Decision Owner (supersedes D-067 in full; D-065 item 7 scheduling is unchanged).
- Context: 2026-11-25. D-067 built Airflow standalone (`.venv-airflow`, `dags/greenhouse_daily.py`, `data/airflow/` metadata DB). The daily flow is linear and single-user. Airflow adds a second daemon, a DB, a separate venv and a UI, and gives no step the CLI cannot run. Decision Owner approved removal.
- Decision:
  1. Airflow dropped: `dags/`, `scripts/airflow_standalone.sh`, `docs/runbooks/airflow.md`, the `airflow` optional extra, `.venv-airflow/` and `data/airflow/` removed. No Airflow references remain outside this decision history.
  2. Interface: `greenhouse-assistant daily [--family data_engineer]`. It runs `run` (prefill, same args as the launchd job); then `propose` and `validate` only when `OPENCODE_API_KEY` is set in the environment (else skipped with a printed note; the key is never printed); then `refill` only when the review window from `run` is still open. One status line per step; the first failed step stops the chain with non-zero exit. Prints the review URL and a note if the review server is not reachable. Never submits.
  3. Scheduler stays launchd: `com.greenhouse-assistant.run` (D-051) is untouched by this decision. The DO points it at `daily` when ready (commands in `docs/flow.md` self-test step 10); then LLM steps run when the key is in that job's environment. Until then the job runs `run` only (no LLM call, D-064).
  4. Review server stays a separate persistent process (`review-server`, D-066; launchd install in `docs/runbooks/answer-bank.md` section 4). `daily` checks it and does not start it.
  5. Submit stays unbuilt (SUB-1); the `daily` chain has no submit path (D-017, D-045).
- Rationale: A linear single-user pipeline does not need a second scheduler, DB, venv or UI. One CLI entry point is simpler to run, read and debug; launchd already schedules the job.
- Tradeoffs: No task-level retries, run history or UI. `daily` stops at the first failure and the operator reruns it; `data/runs.md` and `data/unknowns.md` remain the record.
- Revisit when: workflows multiply (more than one daily pipeline or scheduled job); retries or history beyond `data/runs.md` are needed; or the DO wants a UI.

## D-069
**Owner:** Decision Owner (amends D-046, D-051, D-064 item 2, D-065 item 5, D-066, D-068 items 3-4).
- Context: 2026-11-25. The launchd job `com.greenhouse-assistant.run` (D-051, installed 2026-11-10) reports not loaded. The review server KeepAlive install (D-065 item 5, D-068 item 4, `docs/runbooks/answer-bank.md` 4a) is also dropped. Decision Owner drops launchd entirely.
- Decision:
  1. launchd is dropped; the project uses no scheduler (no launchd, cron or other). `docs/launchd/` and all plist references are removed from the repo.
  2. `greenhouse-assistant daily` and `review` (or `review-server`) are run by hand. No run starts without a human command.
  3. Amendments: D-046 and D-064 item 2 (a scheduled daily run is no longer live; manual `run` and `daily` remain allowed); D-051 (archived; installed job removed, see item 4); D-065 item 5 and D-066 (no KeepAlive; review server started by hand); D-068 items 3-4 (scheduler is none; review server started by hand).
  4. The installed job `com.greenhouse-assistant.run` and its plist in `~/Library/LaunchAgents/` are outside the repo. Decision Owner removes them (commands in the 2026-11-25 worker report); the tool never loads, unloads or installs launchd jobs.
  5. Submit stays unbuilt (SUB-1); never-submit unchanged (D-017, D-045). With no scheduled run, the cron-submit open question in `PLAN.md` is closed: no scheduled run exists.
- Rationale: A manual single-user POC needs no scheduler; an unattended run and a KeepAlive server were not reviewed in practice and add an install step the tool does not need.
- Tradeoffs: No unattended daily prefill; the operator starts `daily` and keeps `review` open.
- Revisit when: Decision Owner asks for scheduling again (new decision required; no installer is in the tool).

## D-070
**Owner:** Decision Owner (amends D-044 model default).
- Context: 2026-11-25. D-044 set the validator to `opencode/claude-sonnet-5-5`. Decision Owner wants the validator (quality pass, not a gate) on a cheaper model; propose stays on Sonnet.
- Decision:
  1. Validator default model: `claude-haiku-5-5`. Propose default: `claude-sonnet-5-5` (unchanged).
  2. Both are set in tracked `config/guardrails.yaml` under `models:` (`propose`, `validate`). Code defaults in `DEFAULT_GUARDRAILS["models"]` (`cli.py`) apply when a key is unset, blank or unknown.
  3. Per run, `--model ID` on `propose` and `validate` overrides the configured model for that run only. `llm-check` keeps its own default and accepts `--model`. `selftest` and `daily` use the configured models.
  4. Docs naming the model (`docs/runbooks/validator.md`, `docs/runbooks/answer-bank.md`, `docs/policy.md`) point to `config/guardrails.yaml`.
  5. Reviewer marks for D-055 substitution and D-045 tailored-row classification (`validator=substitution|generated`) are made by the validator model, so they change with it. Revisit if Haiku misjudges them.
- Rationale: The validator is a quality pass with sanitized input; a smaller model is enough and cheaper. Keeping propose on Sonnet preserves answer quality. Config plus `--model` avoids code edits to change models.
- Tradeoffs: Haiku may miss errors Sonnet would catch; the validator is not a submit gate (D-045), so a miss does not submit anything.
- Revisit when: Haiku validator marks are wrong in live use (flag or revise misses); Decision Owner picks another model.
- Superseded in part by D-071 (2026-11-25): the validator is dropped; the propose default (Sonnet) is unchanged.

## D-071
**Owner:** Decision Owner (supersedes in part D-045 answer-source conditions 1-4 and 9; drops the validator of D-044 and D-070; amends D-027 and D-047 status wording).
- Context: 2026-11-25. D-045 made submit depend on validator marks (`validator=substitution`, fuzzy-fill clearing) and bank-only answers, so almost no job could pass. The validator (D-044, D-070) added a model call and marks but has no gate role. The queue statuses `proposed` and `unanswered` needed a state machine that DO does not want.
- Decision:
  1. Answer source for the submit gate. Every filled answer must come from (a) the answer bank (`config/answers.md`, exact key, alias or fuzzy key, including `ok~bank`; no marks needed), or (b) an LLM answer from `propose` with confidence `high`. A `medium` or `low` answer, or an unanswered question, blocks submit until DO confirms or edits it into the bank (promotion, `source=you`). Fresh free responses stay `low` (D-028), so they need DO.
  2. Validator dropped: the `validate` command and `validate.py`, the `daily` validate step, the `selftest` validate check, the `models.validate` config key and `docs/runbooks/validator.md` are removed. D-044 and D-070 are superseded in part. Validator marks (`validator=` text in `note`, D-045 conditions 3 and 4(i)) are no longer written; existing text is ignored.
  3. Statuses merged: one queue status `open`. Confidence (`high|med|low`) is the first word of `note`. An `open` row with a high-confidence answer is filled into the form and kept in `data/unknowns.md` as an audit record; it needs no review. An `open` row with no answer, or with a medium or low answer, needs DO review (review page; Apply moves it to the bank or drops it). No queue concept or state machine: `data/unknowns.md` is the per-question review list. Legacy `unanswered` and `proposed` rows read as `open` and are rewritten as `open` on the next write; legacy `confirmed` rows stay readable.
  4. Unchanged D-045 conditions: required-empty 0 and no required control missing (5); fit and denylist (6); cap 5 per run, first 3 submits need DO approval (7); report and record generated and used answers (8); never-submit until SUB-1 is built and tested (10).
  5. Submit remains unbuilt. Never-submit (AGENTS.md, D-017, D-045 cond. 10) stays in force until SUB-1 is built and tested. D-071 only redefines the future gate; it grants no submit now.
- Rationale: LLM high-confidence answers were already filled and bank answers were already trusted. Keeping review for medium, low and blank answers puts DO's time where a mistake is likely, and removes a model step and a state machine.
- Tradeoffs and risk: LLM self-reported confidence can be wrong, so a wrong `high` answer can pass the gate without a human decision on that row. A fuzzy bank key can also pick a wrong bank answer; that now counts as bank without a mark. DO still checks the filled form before any submit click (SUB-1 approval for the first 3 submits).
- Revisit when: a wrong high-confidence or fuzzy-bank answer is found on a submitted job; SUB-1 is built and tested (re-check this gate against D-045 conditions 5-8 and 10); or DO changes the confidence threshold or wants a second check.

## D-072
**Owner:** Decision Owner (amends D-061 optional-identity clause and alias use; supersedes the 2026-12-01 always-skip instruction; amends D-047 covered-drop for EEO rows).
- Context: 2026-12-01 DO feedback (`artifacts/do-feedback-2026-12-01.md` item B) made every EEO self-ID question always skipped: no fill, no queue row, not counted. That instruction was given in feedback and was never recorded as a decision; this entry records it as superseded. Effect: required EEO fields that offer a decline option were left blank, which DO rejected.
- Decision:
  1. EEO self-ID set (regex `_IDENTITY` in `answers.py`): gender (incl. gender identity), race/ethnicity (incl. racial/ethnic background), sexual orientation, pronouns, disability, veteran status, transgender.
  2. Not required (`required` no in the API or page scan): skip. Blank, no queue row, no LLM proposal, not counted as required-empty or unanswered.
  3. Required: fill the page's decline option (an option worded as a D-061 `_DECLINE` entry) with source bank, confidence high. Requires a bank layer that covers the key (exact, D-061 alias or fuzzy); the bank answer text itself is not used, so a race fact such as "Two or More Races" is not chosen for a required race question.
  4. Required with no decline option on the page, or no bank row covering it: leave blank and write an `open` queue row (note `required EEO: ...`); it needs review and counts as required-empty. Never guessed.
  5. `promote` covered-drop: blank optional EEO rows are removed. Blank required EEO rows are removed as covered only when a decline option and a bank row exist; otherwise they stay open.
  6. D-061 decline aliases are restored in `_ALIASES` (removed by the 2026-12-01 change). The bank decline rows in `config/answers.md` are unchanged.
- Rationale: the bank decline is the owner's standing answer; applying it only where the form requires an answer keeps optional questions untouched and makes required gaps visible instead of silent.
- Tradeoffs and risk: a required race or veteran question is answered "decline" even where the applicant might self-identify; the bank race fact is not used for required questions. A required EEO question with no bank row (e.g. Hispanic/Latino) becomes an open row rather than a fill. Required status comes from the API and page scan, which can differ by employer; disability and veteran were `required: no` on several ITD and BOX rows and `yes` on TWI veteran rows.
- Revisit when: a required EEO page where the decline is wrong; DO wants bank values used for required race or veteran questions; the page scan shows `required` is unreliable for EEO sections.
