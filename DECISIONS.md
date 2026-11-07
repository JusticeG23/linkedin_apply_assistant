# Decisions and Product Constraints

Last updated: 2026-11-07

## D-001: Keep application submission human-controlled

**Metadata normalized:** 2026-09-29T20:30:35Z; original decision timestamp was
not recorded.

**Owner:** Decision Owner (user).

**Context:** Human review and submission boundary is part of project success
criteria (`PLAN.md:19-24,59-65`; contract proposal (deleted; in rollback tarball)).

**Decision:** Never click the final submit control. Stop at the agreed
pre-submission review point. Unsupported required fields and required cover
letters block the run. Eligible short-text generation is allowed only under the
completed answer policy and approved evidence sources.

**Rationale:** The user owns final application content and submission. Unknown facts
must not be guessed.

**Revisit when:** Decision Owner changes submission boundary, approved-answer
policy, or evidence rules.

## D-002: Greenhouse-only, one-URL POC

**Metadata normalized:** 2026-09-29T20:30:35Z; original decision timestamp was
not recorded.

**Owner:** Decision Owner (user).

**Context:** `PLAN.md:7-24,43-57` scopes one supplied Greenhouse URL and excludes
LinkedIn/other ATS expansion.

**Decision:** Target one supplied Greenhouse job URL. Do not build LinkedIn
discovery or support other applicant-tracking systems in this POC.

**Rationale:** Greenhouse application preparation gives project a narrower,
measurable end-to-end target. Current LinkedIn functionality is legacy, not POC
scope.

**Revisit when:** Decision Owner approves a different ATS or a multi-job
discovery scope.

## D-003: Keep applicant profile local and LLM inputs bounded

**Status:** Relaxed by D-019 (2026-11-05): ordinary facts may go to an LLM; high-sensitivity data may not.

**Metadata normalized:** 2026-09-29T20:30:35Z; original decision timestamp was
not recorded.

**Owner:** Decision Owner (user).

**Context:** Approved contract bounds local profile and resume evidence inputs
(contract proposal (deleted; in rollback tarball)).

**Decision:** Private applicant profile stays local and is never sent to an LLM.
PDF resume is for upload only. Current minimal CLI does not read a Markdown
resume or call an LLM; reviewed Markdown excerpts may be considered only if
short-answer generation is added later. Use accepted schemas/classifications in
contract proposal (deleted; in rollback tarball).

**Rationale:** Personal data and answer provenance need explicit boundaries. Any
later changes to accepted defaults require a recorded decision.

**Revisit when:** Decision Owner approves a changed data/LLM boundary or a revised
input schema/classification.

## D-004: Preserve legacy work before destructive cleanup

**Status:** Superseded by D-018 (2026-11-05).

**Metadata normalized:** 2026-09-29T20:30:35Z; original decision timestamp was
not recorded.

**Owner:** Decision Owner (user).

**Context:** `PLAN.md:26-35,47-48` retains legacy baseline until POC passes;
`TASKS.md` cleanup task requires rollback copy first.

**Decision:** Retain existing LinkedIn code until the Greenhouse POC passes; do
not develop it further. Before later deletion/replacement, save a rollback copy.

**Rationale:** The working tree includes substantial uncommitted work. Reversible
transition avoids accidental loss while prioritizing Greenhouse POC.

**Revisit when:** Greenhouse POC passes and Decision Owner authorizes cleanup after
rollback copy.

## D-005: Accept both Greenhouse hosted-board domains

**Metadata normalized:** 2026-09-29T20:30:35Z; original decision timestamp was
not recorded.

**Owner:** Decision Owner (user).

**Context:** Approved contract lists two hosted-board domains and one URL shape
(contract proposal (deleted; in rollback tarball)).

**Decision:** Accept only HTTPS URLs on `boards.greenhouse.io` or
`job-boards.greenhouse.io` with `/{board_token}/jobs/{numeric_job_id}` path.
Reject custom domains and alternate shapes.

**Rationale:** User-supplied Twitch posting uses `job-boards.greenhouse.io`; keep
host validation strict while supporting this official Greenhouse board URL.

**Revisit when:** Verified Greenhouse documentation or Decision Owner-approved
scope requires another host/path shape.

## D-006: Use data-platform resume sources for Twitch trial

**Metadata normalized:** 2026-09-29T20:30:35Z; original decision timestamp was
not recorded.

**Owner:** Decision Owner (user).

**Context:** Decision Owner designated the data-platform resume family for Twitch
and restricted trial to no-LLM/no-regeneration behavior.

**Decision:** For Twitch `8817023002`, use Markdown and PDF from
`role_family_build/data_platform/` under user-designated resume root. Use
`role_family_build/short_form_answers.md` only for directly relevant
user-authored answers. Do not call an LLM or regenerate PDFs during this trial.

**Rationale:** Posting is a Data Platform role and user designated this directory as
resume source of truth. Both existing PDFs have identical SHA-256 and are newer
than `resume.md`; no generation needed.

**Revisit when:** Decision Owner changes the Twitch trial's resume source or
answers policy.

## D-007: Keep reusable application facts in local applicant profile

**Metadata normalized:** 2026-09-29T20:30:35Z; original decision timestamp was
not recorded.

**Owner:** Decision Owner (user).

**Context:** Approved contract assigns reusable private facts to ignored local
profile and keeps unknowns null (contract proposal (deleted; in rollback tarball)).

**Decision:** Put reusable citizenship, phone country code, employer history,
prior applications, professional links, education, work authorization,
sponsorship, non-compete, H-1B history, and residency-history facts in ignored
`config/applicant.yaml`.
Keep listing-specific answers in per-job worksheet under ignored `data/`.

**Rationale:** These facts apply across applications and should not be requested or
stored in Git repeatedly. Unknown values stay null. User-authorized resume
employment inference may resolve whether employer appears in experience; do not
infer other legal or sensitive facts.

**Revisit when:** Decision Owner changes profile storage policy, corrects a fact,
or approves a new reusable fact category.

## D-008: Use profile education fallback only when exact option absent

**Metadata normalized:** 2026-09-29T20:30:35Z; original decision timestamp was
not recorded.

**Owner:** Decision Owner (user).

**Context:** Decision Owner specified an education option preference and explicit
fallback; accepted profile schema includes education field/fallback
(contract proposal (deleted; in rollback tarball)).

**Decision:** Use `Software Engineering` from education source when available;
use `Computer Science` only if Greenhouse offers no exact `Software Engineering`
option. Keep source and per-value review status.

**Rationale:** Preserve resume fact when possible while honoring user's explicit
fallback for this application form.

**Revisit when:** Decision Owner changes the preference/fallback or target form
offers materially different choices.

## D-009: Reuse existing fit criteria for one-URL Greenhouse preparation

**Metadata normalized:** 2026-09-29T20:30:35Z; original decision timestamp was
not recorded.

**Owner:** Decision Owner (user).

**Context:** Updated one-URL fit workflow reuses existing criteria/context
against public Greenhouse metadata (`PLAN.md:7-24,43-57`).

**Decision:** The minimal workflow starts from one user-supplied Greenhouse
hosted-board URL and reuses deterministic rules from `config/criteria.yaml` and
`config/context_rules.yaml` against available public Greenhouse title, company,
location, and posting content. Ignore LinkedIn-only Easy Apply and score-only
signals for pass/fail; fail closed on unknown active filters. Do not use
`config/searches.yaml` LinkedIn query presets, crawl boards, add multi-job queues,
or expand ATS support.

**Rationale:** Preserve the approved one-URL Greenhouse boundary while covering
inspect → filter → prepare without requiring duplicate criteria files or
reviving LinkedIn discovery.

**Revisit when:** Decision Owner changes fit scope or verified source semantics
require revising the Greenhouse adapter.

## D-010: Required blockers stop all automated browser mutation

**Status:** Superseded by D-017 (2026-11-05).

**Metadata normalized:** 2026-09-29T20:30:35Z; original decision timestamp was
not recorded.

**Owner:** Decision Owner (user).

**Context:** Approved contract says required manual/sensitive/unsupported fields
block automation (contract proposal (deleted; in rollback tarball));
current browser implementation follows this fail-closed rule.

**Decision:** If plan contains any required-field blocker, including required
manual/unsupported answers, do not fill any answer or select the PDF. Leave
hosted form open for human handling. Only blocker-free plans with per-value
approvals can execute supported fills; never click submit or call application
POST.

**Rationale:** "Required fields block automation" means stop automation, not merely
avoid final submission; fail closed on incomplete or uncertain applications.

**Revisit when:** Decision Owner explicitly changes blocker policy; application
POST and automated submission remain prohibited.

## D-011: Omit unused Markdown resume input from current CLI

**Metadata normalized:** 2026-09-29T20:30:35Z; original decision timestamp was
not recorded.

**Owner:** Decision Owner (user).

**Context:** Current POC has no short-answer generator or Markdown reader;
`PLAN.md:17-20` limits resume use to explicit PDF selection.

**Decision:** `prepare` requires only an explicit PDF resume path. Profile,
criteria, and context rules use existing project defaults. Do not request or
read Markdown resume until POC implements eligible short-answer generation.

**Rationale:** Current POC does not consume Markdown contents or call an LLM;
requiring unused path adds user work without changing application preparation.

**Revisit when:** Short-answer generation is implemented and its evidence/input
policy is explicitly accepted.

## D-012 — Persist explicitly reusable Lavish answers locally

**Timestamp:** 2026-09-29T20:08:37Z

**Metadata normalized:** 2026-09-29T20:30:35Z.

**Owner:** Decision Owner (user).

**Context:** Decision Owner answered first Twitch application questions in a
Lavish questionnaire and explicitly designated a subset as reusable across
applications.

**Decision:** Persist only those explicitly reusable facts in ignored
`config/applicant.yaml`; keep other Twitch answers job-specific. Preserve
per-value approval before any browser fill. Store no answers in tracked docs or
artifacts, and do not prepare, fill, or submit an application as part of answer
collection.

**Rationale:** Avoid repeated questions while keeping sensitive values local and
submission human-controlled.

**Revisit when:** Decision Owner corrects reusable facts, asks to remove them, or
changes per-application approval/submission policy.

## D-013: Preserve existing plans with numbered revisions

**Status:** Superseded by D-017 (2026-11-05).

**Timestamp:** 2026-09-29T20:38:48Z

**Owner:** Decision Owner (user).

**Context:** Prior Twitch plan predates updated local profile and references a
different selected PDF; CLI currently refuses an existing `{board}-{job_id}.json`.

**Decision:** `prepare` writes base plan name when absent; on collision, create a
numbered run revision using exclusive create. Never overwrite, rename, or delete
an existing plan.

**Rationale:** Preserve private historical plan state while allowing next
non-overwriting preparation after inputs change.

**Revisit when:** Plan storage gains explicit user-managed versioning or a new
retention policy is approved.

## D-014: Allow one-run fit exception for Twitch review plan

**Status:** Superseded by D-017 (2026-11-05).

**Timestamp:** 2026-09-29T20:44:13Z

**Owner:** Decision Owner (user).

**Context:** Public GET fit rejected Twitch posting with
`criteria_rejected:target_min_base` and `criteria_unmatched:location`; Decision
Owner selected one-run exception for review-only plan.

**Decision:** Permit explicit one-run fit override for plan generation only for
Twitch `board_token=twitch`, `job_id=8817023002`. Persist original fit-fail status
and override marker; do not alter global criteria. `apply` must refuse override
plans. No browser fill, PDF selection, application POST, or submission in this
exception. Any other job requires separate approval.

**Rationale:** Let Decision Owner inspect application questions and blockers
without silently weakening reusable screening rules or automating application.

**Revisit when:** This Twitch review is complete; any future exception requires
separate explicit approval.

## D-015: Discover and filter within one Greenhouse board

**Timestamp:** 2026-09-30T00:02:53Z

**Owner:** Decision Owner (user).

**Context:** Decision Owner requested parallel work on job discovery/filtering to
complete minimal discover → filter → prepare flow; prior scope accepted one job
URL only.

**Decision:** Use one supplied supported Greenhouse job URL as a seed to identify
its board and discover open postings on that board only. Apply existing local
criteria/context to candidates, return matches for human selection, then prepare
only the selected job. No cross-board search, persistent queue, ATS expansion, or
automated submission.

**Rationale:** Add job discovery while preserving Greenhouse-only scope, reuse of
existing user criteria, and human control of job choice and submission.

**Revisit when:** Decision Owner requests multi-board discovery or another ATS, or
official board API evidence requires a different seed/selection design.

## D-016: Pivot to a lean three-command tool

**Timestamp:** 2026-11-05T08:29:04Z

**Owner:** Decision Owner (user).

**Context:** Mocked-only POC grew about 2,700 source lines and 6 root docs, with
plan/approval/override machinery, and still no working live run. Nothing sets
`approval: approved`, so `apply` could not fill from generated plans.

**Decision:** Prioritise leanness and simplicity. Target about 1,000 lines:
`discover`, `inspect`, `open`. Drop plan JSON, answers worksheet, override flags,
numbered revisions, and approval/blocker logic. Keep root docs to README,
AGENTS, PLAN, TASKS, DECISIONS.

**Rationale:** Prove the live loop first; add machinery only when a real run needs it.

**Revisit when:** Live smoke test shows a concrete need for more structure.

## D-017: Whitelist prefill replaces plan/approval gating

**Timestamp:** 2026-11-05T08:29:04Z

**Owner:** Decision Owner (user).

**Context:** D-010 blocked all fills on any required manual field; D-013/D-014
added plan revisions and a fit override. Together they prevented a working run.

**Decision:** `open` prefills only a fixed whitelist (name, email, phone,
location, links, resume PDF) from the local profile, reads back each value, and
reports field status without values. Unknown or other required fields are left
blank for the human and do not block. Still never click submit/continue, call the
application POST, or solve CAPTCHA. Profile stays local; no LLM calls. Supersedes
D-010, D-013, D-014 and per-value approval.

**Rationale:** The fixed whitelist plus readback bounds risk; the human reviews
and submits everything.

**Revisit when:** Whitelist prefill writes a wrong value, or scope expands past
the whitelist.

## D-018: Delete confirmed legacy LinkedIn code after rollback copy

**Timestamp:** 2026-11-05T08:29:04Z

**Owner:** Decision Owner (user).

**Context:** Legacy LinkedIn code is out of scope. Rollback tarball exists
(`PLAN.md` Reference). `fit.py` depended on `context_rules.py` and
`job_sections.py`, which are being copied into the Greenhouse package.

**Decision:** Delete only files confirmed legacy-only (LinkedIn source, tests,
config, docs, `jobbot` script) in task L3, after L2 and L4, and only after the
Decision Owner approves the exact file list. Supersedes D-004.

**Rationale:** Legacy code is dead weight, but a wrong deletion is costly.

**Revisit when:** The file list is disputed or the rollback copy is lost.

## D-019: Tests low priority; no database; relaxed PII rule

**Timestamp:** approx. 2026-11-05 (exact time not recorded)

**Owner:** Decision Owner (user).

**Context:** Project is far from production; process and tests were slowing
progress. Legacy SQLite queue is gone.

**Decision:** (1) Do not add new tests unless asked; keep existing ones only while
cheap. (2) No database; use markdown tables or CSV for saved data. (3) Sharing
ordinary profile facts (name, email, city such as "Mountain View, CA", employer)
with an LLM is acceptable. Never share street address, SSN/government IDs,
payment card/bank details, or similar. This relaxes D-003's blanket local-only
rule. (4) `my.greenhouse.io/jobs/{board}/{id}` URLs are accepted and normalized
to `job-boards.greenhouse.io` (extends D-005). (5) Delete anything not needed,
including stale `data/` outputs and generated egg-info.

**Rationale:** Speed and simplicity over assurance at POC stage.

**Revisit when:** Moving toward production, or sensitive data enters the flow.

## D-020: Answer bank with agent-in-the-loop for custom questions

**Timestamp:** 2026-11-05T09:21:43Z

**Owner:** Decision Owner (user).

**Context:** `open` prefills only name, email, phone, location, and resume. Custom
questions (sponsorship, work authorization, etc.) vary in wording and option sets.

**Decision:** Keep code deterministic: fetch questions from the Greenhouse API,
look up answers in a local answer bank, fill by control type, read back, never
submit. Use the agent (LLM, in-session, no API key) only for judgement: map a
question to profile facts, pick the exact option label, and draft free-text
answers. Questions without a banked answer are listed in `data/unknowns.md` and
left blank. Answers live in `config/answers.md` (markdown table, git-ignored,
user-editable). A select answer is used only if it exactly matches a real option.
Sensitive/legal/self-identification questions are treated like any other: answered
from profile facts when present, never guessed; speed over ceremony. Free-text
answers are drafted by the agent into the table from the resume and the user's
short-form answers, then filled by `open`. Supersedes D-001's ban on short-text
generation; submit stays human.

**Rationale:** No API key, dependency, or per-run model call; answers are reusable
and reviewable.

**Revisit when:** Volume makes the manual loop slow (switch to direct LLM API), or
a wrong answer is filled.

## D-021: Guesses allowed pre-submit; closest-option matching in code

**Timestamp:** approx. 2026-11-05 (exact time not recorded)

**Owner:** Decision Owner (user).

**Context:** Nothing is submitted yet; strict exact-answers-only slowed testing.

**Decision:** While testing (no submission), best-effort guesses are allowed for
unfilled fields, marked `guess: review` in the bank. When a dropdown answer does
not exactly match an option, code picks the closest real option with fuzzy matching
(rapidfuzz/difflib, minimum score about 60) and reports `ok~`. No LLM API call in
code. Questions that remain unresolved are filled by the agent into the bank.
Supersedes D-020's "never guess". Revisit before any real submission.

**Rationale:** Speed; fuzzy matching is free and deterministic.

**Revisit when:** The owner submits real applications, or a guess is wrong.

## D-022: Record prefilled jobs in a local markdown table

**Timestamp:** 2026-11-07T22:03:21Z

**Owner:** Decision Owner (user).

**Context:** Owner wants a durable list of jobs worked on, including at least the
job link. Decision D-019 rules out a database.

**Decision:** `open` appends one row per job to ignored `data/applications.md`
(`date | company | title | url | resume | required-empty | status`). Status starts
as `prefilled`; the owner changes it to `submitted` by hand. Repeat runs on the same
URL update that row in place. The file stays out of Git.

**Rationale:** Simple, reviewable, no new dependencies.

**Revisit when:** Records need search or sharing, or submit becomes automated
(see SUB-1).

## Legacy LinkedIn decisions

These apply only to the retired LinkedIn flow; they are not Greenhouse POC
requirements:

- Canonical LinkedIn job detail pages as screening evidence.
- Deterministic job-fit filters before an advisory job-requirements judge.
- Human approval before inserting discovered jobs into SQLite.
- SQLite as storage for LinkedIn discovery queue/export.

The Greenhouse POC does not yet require job screening, LLM job judging, a job
queue, or SQLite. See `PLAN.md` and `TASKS.md` for current scope and blockers.
