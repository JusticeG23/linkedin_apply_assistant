# Decisions and Product Constraints

Last updated: 2026-11-10

## D-001: Keep application submission human-controlled

**Status:** "Unknown facts must not be guessed" superseded for form answers by D-027 (2026-11-08T23:13:25Z); submit boundary unchanged.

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

**Status:** "Never guess" rule superseded for form answers by D-027 (2026-11-08T23:13:25Z).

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

## D-023: Organise work into milestones M1–M5

**Timestamp:** 2026-11-08T23:00:21Z

**Owner:** Decision Owner (user).

**Context:** Work had been tracked as flat task IDs. Decision Owner set an ordered
goal: M1 search → open one posting → fill whole form for review; M2 role-family
search params; M3 worker agent fills gaps; M4 guardrails (per-run caps, company
denylist); M5 unattended cron run with one-line summary.

**Decision:** `PLAN.md` and `TASKS.md` are organised by milestone; task IDs are
kept. "Applied" in M5 means prefilled and ready for review. Never-submit (D-001,
D-017) is unchanged. Whether the cron run may submit is an open question, not
decided. Cap values and denylist contents are not decided; they await Decision
Owner input.

**Rationale:** Milestones give a clear order and stop condition without changing
the tool's boundaries.

**Revisit when:** Decision Owner reorders milestones, sets cap or denylist values,
or decides the cron submit question.

## D-024: Per-run prefill cap of 5 on discover --filter

**Timestamp:** 2026-11-08T23:07:04Z

**Owner:** Decision Owner (user).

**Context:** M4 needs per-run caps (GRD-1). Decision Owner set the prefill cap
at the number of jobs passing filters, capped; start at 5 to test several jobs at
a time.

**Decision:** `discover --filter` keeps at most `--limit N` matches, applied after
fit filtering and the denylist; default 5 (code constant `cli.DEFAULT_LIMIT`).
Summary line states the cap when it trims. No "jobs read" cap is set: the code
has no per-run read count, so none is invented (open question in `PLAN.md`).

**Rationale:** Simple, visible bound on how many jobs a run hands to `open`.

**Status:** Value moved to config and "jobs read" cap defined by D-033 (2026-11-09).

**Revisit when:** Decision Owner sets a different value, moves it to config, or
defines a "jobs read" cap.

## D-025: Company denylist in config/denylist.md with fuzzy matching

**Status:** Plain `discover` (no `--filter`) is not refused; see D-038 (2026-11-09T07:47:33Z).

**Timestamp:** 2026-11-08T23:07:04Z

**Owner:** Decision Owner (user).

**Context:** High-value companies must never be applied to (GRD-2). Decision
Owner gave Google, Uber, Anthropic and asked for obvious peers.

**Decision:** Denylist file `config/denylist.md`, one `- Company` per line, optional
`(alias)`. Seeded with Google, Uber, Anthropic, Meta, Apple, Amazon, Microsoft,
OpenAI, Netflix, Stripe, Snap Inc. (Snapchat). Match on normalized names
(lowercase, punctuation removed, Inc/LLC/Corp/Ltd and similar dropped): equal,
or rapidfuzz ratio >= 85, or every entry word present in the company name
(`Google Cloud` matches `Google`). `discover --filter` rejects a denylisted board
(`company_denylisted`); `open` refuses before any browser action. Aliases cover
spellings a fuzzy ratio cannot safely reach (`Snapchat` vs `Snap`, ratio 67).
Examples: `Snapdragon Labs`, `Snapfish`, `Metabase`, `Applied Intuition`,
`Snowflake`: no match. `Stripes`, `Apple Hospitality`: match (accepted).

**Rationale:** Denylist errs toward refusing; threshold 85 avoids short-name
false positives. Reuses rapidfuzz already a dependency.

**Revisit when:** A wrong refusal or miss is seen, or Decision Owner edits the list.

## D-026: Scheduled runner, email security code, and submit boundary

**Timestamp:** 2026-11-08T23:07:04Z

**Owner:** Decision Owner (user).

**Context:** Decision Owner answered open questions for M5 planning.

**Decision:** (1) The scheduled runner may be an agent on a schedule, not only
cron. (2) Assumption, to be confirmed: reading the Greenhouse email security code
will use the `one` skill's Gmail access; not built, SUB-1 still applies. (3)
Never-submit stays in force (D-001, D-017). Decision Owner will say when
submitting is allowed; until then the scheduled run prefills only.

**Rationale:** Keeps the schedule flexible while leaving the submit boundary
unchanged.

**Revisit when:** Decision Owner confirms or corrects the email assumption, or
allows submission (then SUB-1 and PLAN open question).

## D-027: Worker proposes answers to unknown questions; human confirms later

**Status:** "Decision Owner does not move rows between files" superseded by D-036 (2026-11-09T07:29:58Z); DO still edits `answer`/`status` only.

**Timestamp:** 2026-11-08T23:13:25Z

**Owner:** Decision Owner (user).

**Context:** M3 worker loop (AGT-1, AGT-2). Questions not in `config/answers.md`
were left blank and listed in `data/unknowns.md`, so every run needs manual gap
filling. Decision Owner wants the worker to fill the form without waiting, with
human review as the safeguard.

**Decision:** For an unknown question (not in `config/answers.md` or confirmed
rows in `data/unknowns.md`), the worker always proposes an answer, guessing if
unsure, whether or not it is derivable from known facts. Proposed answers are
filled into the form immediately, before human review, and logged to
`data/unknowns.md` with status `proposed`, source/confidence, and job URL.
Decision Owner promotes a proposal by editing its answer in `data/unknowns.md`
and setting status `confirmed`; Decision Owner does not move rows between files.
The tool reads `confirmed` rows from `data/unknowns.md` on later runs, and still
reads `config/answers.md`. `proposed` rows are not reused for other jobs until
confirmed. This supersedes the "unknown facts are never guessed; leave blank"
rule (D-001, D-020) for form answers only. Human review of every form before
submit and the never-submit rule (D-001, D-017) are unchanged. Project
`AGENTS.md` still states the old rule; it needs Decision Owner's explicit
instruction to edit.

**Rationale:** Speed in the M3 loop; wrong guesses are caught at the mandatory
human review and never reach submit. Confirmed-only reuse keeps unverified
guesses from spreading across jobs.

**Revisit when:** A wrong proposal is submitted or nearly submitted, real
submission is enabled (SUB-1), or Decision Owner restores the no-guess rule.

## D-028: Two answer classes; free-response tailored from short-form file

**Status:** Submit eligibility of tailored free responses set by D-055 (2026-11-10T06:11:19Z): simple substitution counts as bank; other changes block submit.

**Timestamp:** 2026-11-08T23:19:41Z

**Owner:** Decision Owner (user).

**Context:** Decision Owner pasted personal free-response answers into
`config/short_form_answers.md` (ignored; `### Q:` headers, one answer each).
Basic facts already live in `config/answers.md` and `config/applicant.yaml`.
Project `AGENTS.md` no longer carries the "never guess" rule (removed by
Decision Owner); D-027 is the governing rule for form answers.

**Decision:** Two question classes:
1. Basic info (name, contact, work authorization, EEO, etc.): answered from
   `config/answers.md` (bank) and `config/applicant.yaml`.
2. Free response: the worker finds the matching `### Q:` header in
   `config/short_form_answers.md` and tailors that answer to the current job
   title and company. If no header matches, it proposes a fresh answer and logs
   that too. Tailored output is `proposed` in `data/unknowns.md` (D-027). The
   source file is never overwritten.

No separate `config/facts.md`: reusable facts go in `applicant.yaml` or
`answers.md`; free-form text goes in `short_form_answers.md`. Legal,
attestation, and EEO questions are guessed like all others (proposed, human
review). This is consistent with D-027, which supersedes the no-guess rule for
form answers; D-001 and D-020 status lines already point there. Submit boundary
unchanged.

**Rationale:** Two sources keep facts and prose separate and reviewable; header
lookup avoids sending the whole file per question. Proposed-only reuse keeps
guesses from spreading.

**Revisit when:** A wrong proposal is submitted or nearly submitted, real
submission is enabled (SUB-1), the short-form file grows beyond header lookup,
or Decision Owner changes the policy.

## D-029: Role terms gate `discover --filter` (R1)

**Timestamp:** 2026-11-08T23:55:34Z

**Owner:** Decision Owner (user).

**Context:** R1 (TASKS.md). Filter currently loosened for pipeline testing;
53 Verkada matches included sales, legal, marketing. `config/criteria.yaml`
holds `allowed_role_terms` and `reject_role_terms`. SRCH-1 (per-role-family
presets) blocked on this choice.

**Decision:** Yes. Role terms gate `discover --filter`. Chosen via Lavish form
(`artifacts/archive/answers-form.html`, R1 = yes). Code change and any `criteria.yaml`
edit are left to SRCH-1 / Decision Owner; this entry records the choice only.

**Rationale:** Decision Owner choice. Decision Owner also noted, in the same
feedback, a starting search: role "Software Engineer", location "Mountain View,
CA" (input for SRCH-1 presets; not applied here).

**Revisit when:** SRCH-1 lands and `discover` returns family-specific lists, or
Decision Owner reverses the gate or moves to named-family-only gating.

## D-030: Logged-in Greenhouse search with own account (SRCH-1)

**Timestamp:** 2026-11-09T00:35:00Z

**Owner:** Decision Owner (user).

**Context:** SRCH-1 needs keyword + location search across boards. Logged-out
`my.greenhouse.io/jobs/search` redirects to sign-in. Logged-in search returns
JSON-backed results (`artifacts/archive/srch-1-search-test.md`, "Logged-in search").

**Status:** Location part superseded by D-031 (2026-11-09).

**Decision:** Login-based search on `my.greenhouse.io` is approved with Decision
Owner's own account, read-only (search and read results only). Decision Owner
types credentials and any email code himself; the agent never handles them.
Use a persistent Playwright Chrome profile at `~/.config/greenhouse-assistant/chrome-profile`,
outside the repo, never his normal Chrome profile. No CAPTCHA or bot-block
circumvention; stop and report if hit. Seeds board-API route
(`config/seeds.md`, `boards-api.greenhouse.io`) kept as fallback. Never-submit
(D-001, D-017) unchanged.

**Rationale:** Logged-in search is the only source of cross-company keyword
search found. Location is not enforced server-side, so client-side filtering stays
required. Persistent profile keeps the login out of the repo and avoids storing
secrets.

**Revisit when:** Greenhouse ToS or account policy changes or blocks the session;
Decision Owner withdraws approval; session expiry makes the search unreliable;
or the seed fallback replaces it.

## D-031: Search location decided by fit config, not a client city screen (SRCH-1a)

**Timestamp:** 2026-11-09T06:53:13Z

**Owner:** Decision Owner (user).

**Context:** `search` kept only rows whose listed locations name "Mountain View"
(client `at_city`), so neighbour postings (e.g. Verkada San Mateo, job
5283655007) were dropped although `config/criteria.yaml` `allowed_locations`
lists San Mateo. EarnIn 8335461 and 8348241 list "Mountain View, CA" while the
board API primary location is "Remote, US", so `location.include` rejected them.

**Decision:** (1) `search` keeps the server-side Mountain View picker params
(radius, results stay local) but drops the client city check. (2) Location is
decided only by the existing fit path: `location.include` (`allowed_locations`)
and `hybrid_allowed_locations`. (3) For search rows, fit sees the listed
locations alongside the board's primary location (joined in one location string),
so a row listed at an allowed city is not rejected solely because its primary
location is "Remote, US". `discover --filter` is unchanged (board API location
only). (4) `DEFAULT_SEARCH_PAGES` 8 (was 5); 3 s spacing unchanged. Denylist,
fit rules, hosted-URL filter, dedupe and `--limit` (default 5) unchanged.
Reverses the earlier "exclude neighbours" rule (SRCH-1a, 2026-11-08). Supersedes
the location part of D-030.

**Rationale:** Decision Owner approved; `criteria.yaml` is the single location
source; the server radius keeps results near Mountain View.

**Revisit when:** Decision Owner trims `allowed_locations` (current values in
`config/criteria.yaml`), `--location` gets a geocode step (SRCH-1b), or
search rows should be judged on the list locations only.

## Legacy LinkedIn decisions

These apply only to the retired LinkedIn flow; they are not Greenhouse POC
requirements:

- Canonical LinkedIn job detail pages as screening evidence.
- Deterministic job-fit filters before an advisory job-requirements judge.
- Human approval before inserting discovered jobs into SQLite.
- SQLite as storage for LinkedIn discovery queue/export.

The Greenhouse POC does not yet require job screening, LLM job judging, a job
queue, or SQLite. See `PLAN.md` and `TASKS.md` for current scope and blockers.

## D-032: Role-term gate enforced in fit (ROLE-1, implements D-029)

**Timestamp:** 2026-11-09T07:08:31Z

**Owner:** Decision Owner (user).

**Context:** D-029 made role terms gate `discover --filter`, but
`allowed_role_terms` stayed score-only in fit, so "IT Engineer" (Vailexa) passed
`search` and `discover --filter`. `search --family` keywords (e.g. "Applied AI
Engineer") would also be rejected by the gate unless handled.

**Decision:** Enforced. A job passes only if its title contains at least one
`allowed_role_terms` entry (casefold; punctuation and `_` normalized to spaces;
substring match) and no `reject_role_terms` entry (unchanged title exclusion).
A miss adds reason `criteria_unmatched:role.include`; missing title adds
`metadata_missing:role.include`. Applies to `search` and `discover --filter`.
`search --family NAME` adds that family's keyword phrase as an extra allowed
title term for that run only (`config/criteria.yaml` unchanged). `criteria.yaml`
values not edited.

**Rationale:** Decision Owner chose the gate (D-029). Adding the family phrase
to allowed terms is the simplest way to keep family queries working without
editing criteria or widening the global allowlist (e.g. adding bare "engineer"
would re-admit IT Engineer).

**Revisit when:** Decision Owner wants plural or word-boundary matching,
`allowed_role_terms` changes, or family-specific role lists replace the
phrase-as-term approach.

## D-033: Per-run caps in config/guardrails.yaml; jobs-read cap defined (GRD-3)

**Timestamp:** 2026-11-09T07:24:21Z

**Owner:** Decision Owner (user).

**Context:** M4 asks for per-run caps with values from config (PLAN M4). Only a
prefill cap existed (D-024, code constant). The jobs-read cap had no basis
because "read" was undefined (PLAN open question).

**Decision:** Tracked `config/guardrails.yaml` holds `max_read` 50, `max_prefill`
5, `max_pages` 8. Code constants are fallback only when the file or a key is
missing. Definitions: "jobs read" = posting given a per-job detail fetch (when
listing content is missing) and fit evaluation, in `search` and `discover
--filter`. Reading stops at `max_read` or when `max_prefill` matches are found,
whichever first; denylisted postings are refused without a read. `max_prefill`
also caps `open` URLs per call (refused above the cap, no override). CLI
`--max-read`, `--limit` (prefill cap), `--pages` override the file for one run.
Run summary states `read N/cap`, `matched`, `shown`, and `stopped`. Supersedes
the "no jobs-read cap" part of D-024.

**Rationale:** Fit evaluation is the expensive step (detail fetch, requests),
so counting it bounds requests directly. Early stop saves requests once the
prefill cap is met. Config makes the values reviewable without code edits.

**Revisit when:** Decision Owner sets different values or wants a different
read definition (e.g. count search rows or requests), or a run shows the 50
read cap is hit routinely.

## D-034: AGT-2 folded into AGT-1; M3 and M4 status (TASKS/PLAN)

**Timestamp:** 2026-11-09T07:26:02Z

**Owner:** Decision Owner (user). Recorded by the coordinator's worker on
coordinator instruction; Decision Owner to confirm.

**Context:** AGT-2 (agent proposes for unsupported controls) was blocked on
FRM-1. FRM-1 closed: radio and native `<select>` never observed on live forms,
not implemented. AGT-3 Done (offline table test plus live Verkada run, 92 tests).
M4 caps and denylist implemented (GRD-1/2/3); verification not yet done.

**Decision:** (1) AGT-2 is folded into AGT-1: the worker proposes for all
unsupported and missing controls, with unsupported items reported when no answer
is possible. AGT-2 row dropped. (2) M3 is In progress: AGT-1 and AGT-4 Ready,
integration run in progress (`artifacts/archive/m3-integration-report.md`); AGT-5 added
(job title and company in `open`/`search` output). (3) M4 is Done pending
verification; GRD-4 added (independent check of caps, denylist fixes, fail-closed).
Owner: Decision Owner for scope and acceptance.

**Rationale:** Blocked row with no path to unblock; the worker loop covers
unsupported controls without a separate task. Tailoring (AGT-4) needs job title
and company in output. Independent check before M4 is marked Done.

**Revisit when:** Radio or native select appears on a live form (reopen FRM-1
and split the control work), or GRD-4 finds a fail-open gap.

## D-035: Denylist matcher exact-only for short names; fail closed on missing company (GRD-2)

**Timestamp:** 2026-11-09T07:27:23Z

**Owner:** Decision Owner (user). Defaults set by Coordinator while DO did not answer; revisit on DO feedback.

**Context:** M4 denylist audit (`artifacts/archive/m4-denylist-audit.md`). `Snap-on`, `Snap Finance`, `Apple Bank`, `Apple Hospitality` matched via word-subset rule. Missing company name skipped the denylist silently at `open`, `filter_board`, and search rows. `config/denylist.md` listed LinkedIn under Microsoft although DO's criteria prefer LinkedIn.

**Decision:**
- Single-word entries of 5 characters or fewer (`Snap`, `Apple`, `Uber`, `Meta`) match by equality or similarity only, not word-subset. Legal and subsidiary names listed as explicit aliases (`Uber Technologies`, `Uber Freight`, `Meta Platforms`).
- LinkedIn alias removed from Microsoft. Other aliases kept. Waymo not added.
- Missing or blank company name refused, not skipped: `company_missing` in `filter_board` (covers discover and search rows) and in `open` preflight.

**Rationale:** Denylist errs toward refusing, but a missing name must not disable the check. Exact-only for short names avoids false refusals on unrelated companies. Trade-off: `Meta Hospitality`-style subsidiaries not on the alias list no longer match.

**Revisit when:** DO edits the list or flags a wrong refusal or miss; or a short-name subsidiary (e.g. `Snap Robotics`) needs refusal, then list it as an alias.

## D-036: Rows move only at consolidation; workers edit in place

**Timestamp:** 2026-11-09T07:29:58Z

**Owner:** Decision Owner (user).

**Context:** D-027 said DO edits rows in `data/unknowns.md` and does not move
them between files. Workers were also at risk of copying rows between tables
mid-work (new files, duplicated rows, lost status).

**Decision:** Workers edit rows in place, in the table where each row lives
(`data/unknowns.md`, `TASKS.md`, `data/applications.md`). No new files, no
copying rows elsewhere mid-work. At a milestone or other stopping point, a
dedicated consolidation worker moves rows: `confirmed` unknowns to
`config/answers.md` (`key | answer | source`, source `you`; DO's answer wins on
conflict, reported, never overwritten silently), then removed from
`unknowns.md`; `proposed` rows stay until DO confirms; `unanswered` rows for
closed jobs dropped only if DO says so. Finished tasks move to the Done table;
artifacts get a disposition line and move to `artifacts/archive/` (no deletion
without asking). Procedure: `config/worker-loop.md` section 6 "Consolidation".
Supersedes the "does not move rows between files" part of D-027. DO still edits
only `answer` and `status`.

**Rationale:** Keeps in-flight work in one place and avoids duplicate or lost
rows. Batch moves at stopping points are reviewable and reversible (backup of
`config/answers.md` first).

**Revisit when:** Consolidation causes lost or duplicated rows, DO wants
per-edit moves, or `config/answers.md` gains a different schema.

## D-037: Optional identity fields may stay blank; runbook moved to config/worker-loop.md

**Timestamp:** 2026-11-09T07:40:39Z

**Owner:** Decision Owner (user). Coordinator default for the identity rule; revisit on DO feedback.

**Context:** M3 integration (AGT-1) and AGT-4 found optional personal-identity
fields (pronouns, gender identity, sexual orientation, and similar) with no
profile fact and no decline option. D-027 says always guess. Verification
`open` runs were not counted in the rerun budget (Sony, Everpure), so budget was
exceeded twice.

**Decision:**
- Optional personal-identity fields with no profile fact and no decline option:
  leave blank and report key and label. Every other unknown gets a guess per
  D-027, required or optional.
- Every `open` run counts toward the budget, including verification runs. Maximum
  3 runs per job (run 1 plus 2 reruns).
- Runbook moved from `artifacts/` to `config/worker-loop.md` (tracked). Corrections
  applied: title and company from the `open` job line; a header naming another
  company is swapped and its title reported; no `|` in notes; unlabeled checkbox
  key `checkbox:<id>` (can take `proposed`); bank value not in page options falls
  through to proposals.

**Rationale:** Identity guesses add no value and risk wrong self-description.
Other unknowns stay filled, with human review as the safeguard (D-027). Counting
verification runs keeps the budget honest.

**Revisit when:** Decision Owner wants identity fields guessed; a required
identity field has no profile fact (guess applies); or reruns need a higher cap.

## D-038: Plain discover lists denylisted boards; open and --filter refuse (GRD-4)

**Status:** Confirmed by Decision Owner 2026-11-09 (D-039, option C: keep).

**Timestamp:** 2026-11-09T07:47:33Z

**Owner:** Decision Owner (user). Coordinator default (GRD-4 item 1); revisit on DO feedback.

**Context:** GRD-4 (`artifacts/archive/grd-4-report.md`, check 4). Plain `discover` (no `--filter`) lists all jobs of a denylisted board (Anthropic: 677 jobs). D-025 and the denylist audit say the denylist applies to `discover --filter` and `open`.

**Decision:** Plain `discover` stays unrefused for denylisted boards. Listing is read-only and applies nothing. `discover --filter` (`company_denylisted`) and `open` (refused before browser) still refuse.

**Rationale:** Matches D-025 scope literally; the denylist guards applications, not reading job lists. Keeps the CLI unchanged.

**Revisit when:** Decision Owner wants plain `discover` refused too (one-line change in `cli.py` near the no-filter branch), or a denylisted board's listing is shared or saved.

## D-039: Lavish batch review of Decision Owner questions (A-E)

**Timestamp:** 2026-11-09T08:30:09Z

**Owner:** Decision Owner (user). Coordinator rule recorded by worker on coordinator instruction; Decision Owner to confirm.

**Context:** Open M4/M5 questions (denylist aliases, caps, D-038, M5 schedule) and 40 proposed unknowns were pending. Decision Owner answered in one Lavish page (`data/answers-review.html`, ignored).

**Decision:**
- Coordinator rule: use Lavish for any batch of 2+ Decision Owner questions. One page, one queued feedback prompt.
- A (denylist): all seven pending aliases kept (YouTube, Facebook, Instagram, WhatsApp, AWS, Twitch, GitHub). Waymo not added. No other company names. Confirms D-035 alias defaults.
- B (guardrails): `max_read` 50, `max_prefill` 5, `max_pages` 8 kept (`config/guardrails.yaml` unchanged). Confirms D-033 values.
- C (D-038): plain `discover` stays unrefused. No code change. Confirms D-038.
- D (M5 schedule, prefill only): daily at 09:00 local. Search "Software Engineer" only. Summary line to `data/runs.md` (not `applications.md`). Scheduler not chosen: Coordinator recommends macOS launchd (user-session agent; Chrome profile is per user). Nothing installed. Decision Owner confirms scheduler before install. Submit stays disabled until Decision Owner says so.
- E (unknowns): 38 proposed rows confirmed (answers as shown in the page), moved to `config/answers.md` (source `you`); bank 28 → 65 (37 appended, 1 changed: key `gender`, DO value wins). 2 proposed rows skipped (stay proposed). 1 unanswered row kept. `data/unknowns.md` 41 → 3 rows. No key conflicts.

**Rationale:** One review surface cuts round trips; defaults were confirmed as sensible; consolidation follows D-036 with backups and count checks.

**Revisit when:** Decision Owner picks a different scheduler or search scope, or changes a confirmed answer; a wrong proposal is submitted (D-027); or submission is enabled (SUB-1).

## D-040: Submit policy (b): submit only when the full gate passes

**Status:** Gate condition 1 (validated high-confidence answers) superseded by D-045 (2026-11-09T09:02:45Z): bank-only answers.

**Timestamp:** 2026-11-09T08:46:31Z

**Owner:** Decision Owner (user).

**Context:** D-001 and D-017 forbid submit. Decision Owner reviewed the submit gate in one Lavish page (`data/submit-gate.html`, ignored; feedback 2026-11-09T08:46:31Z).

**Decision:** Policy (b). The tool may submit only when ALL gate conditions pass:
1. Every proposed answer is `high` confidence and validated (validator result accept or revise, per D-041).
2. Required-empty is 0 and no required control is `missing`.
3. The job passes fit criteria and the company denylist.
4. Submit cap per run: 5 (Decision Owner value; the earlier default was 1).
5. The first 3 submissions need Decision Owner approval before the click.

Any failed condition blocks submit (fail closed). Report after each submit: list the generated answers; record in `data/runs.md` and `data/applications.md` (status `submitted`).

Intent recorded (not action): Decision Owner intends to submit all five open review jobs (Verkada 5283644007, Sony 6226474004, Figma 5552549004, Everpure 8306078, Verkada 5283655007) once submit is implemented and the gate passes. Nothing is submitted now. Submit is not implemented.

**Rationale:** Decision Owner chose a gated submit over never-submit; caps and approval keep the first runs human-checked.

**Revisit when:** Submit is implemented and tested (SUB-1); a wrong answer is submitted; the cap or first-N approval changes; or the cron run is considered for submit (PLAN open question, not decided here).

## D-041: Validator checks proposed answers with a stronger model

**Status:** No longer a submit gate; quality pass only, per D-045 (2026-11-09T09:02:45Z).

**Timestamp:** 2026-11-09T08:46:31Z

**Owner:** Decision Owner (user).

**Context:** Haiku-proposed answers can be wrong. Decision Owner asked for a stronger second model to validate guesses before they count toward submit.

**Decision:**
- Use a validator: yes.
- Model: not yet fixed. Decision Owner left the model field as the placeholder "coordinator model (Sonnet) or a stronger one; exact ID to be set". Exact model ID is open (VAL-1 blocked). Subagents default to Haiku, so the validator run must set the model explicitly.
- Scope: all proposed rows.
- Result handling: revise (use the validator's revised answer). Flag blocks submit and leaves the answer for Decision Owner. Accept keeps the agent answer.
- Validator sees: question, options, answer, basis note, job title and company, and resume text (Decision Owner added resume). Profile facts not selected.

Open for Decision Owner: resume text may hold a street address or phone. Project PII rule forbids street address. Filter or confirm before VAL-1 runs.

**Rationale:** A second model reduces wrong answers reaching submit; revise lets validator fixes count without manual edits.

**Revisit when:** Exact model chosen; resume PII concern resolved; validator error rate seen; or Decision Owner changes scope or result handling.

## D-042: Greenhouse security code read via Gmail (`one`), restricted

**Timestamp:** 2026-11-09T08:46:31Z

**Owner:** Decision Owner (user).

**Context:** The submit step needs the emailed Greenhouse security code. D-026 assumed `one` Gmail access; this confirms it.

**Decision:** Yes, the agent may read Gmail via the `one` skill to fetch the latest Greenhouse security code for the submit step only. Restrictions: sender must be Greenhouse; subject must be the Greenhouse security code; newest matching message only; the code is never stored (used once, then discarded).

**Rationale:** Decision Owner's approval for the email step; restrictions limit access to one message type.

**Revisit when:** Gmail access scope changes, Greenhouse changes its email, or Decision Owner withdraws access.

## D-043: AGENTS.md never-submit bullet updated to D-040

**Timestamp:** 2026-11-09T08:46:31Z

**Owner:** Decision Owner (user).

**Context:** Decision Owner chose policy (b) (D-040) and explicitly approved updating `AGENTS.md` now (Q5 yes). Q5 applies only with (b) or (c).

**Decision:** Edit only the never-submit bullet in project `AGENTS.md` to state the D-040 policy. Submit is not implemented; until it is, the tool never submits.

**Rationale:** Keep the project's rule file in line with the approved policy; limited edit only.

**Revisit when:** D-040 gate changes or Decision Owner reverts to never-submit.

## D-044: Validator defaults (VAL-1): model, input, result recording

**Status:** Submit-gate line (`high` and `validator=accept|revised`) superseded by D-045 (2026-11-09T09:02:45Z). Model, input and recording still apply. Input rule "drop street address" (and suite/apt lines) superseded by D-050 (2026-11-10T05:36:29Z): street address may be sent.

**Timestamp:** 2026-11-09T08:48:00Z

**Owner:** Decision Owner (user). Default, revisit on DO feedback. Coordinator defaults set while DO did not answer the D-041 open items; recorded by VAL-1 worker.

**Context:** D-041 left the validator model unset and the resume PII question open. VAL-1 blocked on both.

**Decision:**
- Model: `opencode/claude-sonnet-5-5`, set explicitly on the validator subagent call (subagents default to Haiku).
- Input: question, options, answer, basis note, job title and company, and resume text. Resume text is the family `resume.md` with contact lines dropped (email, phone, URL or handle site, street address, suite/apt). No profile facts. Never send street address, IDs, payment, or passwords.
- Scope: all `proposed` rows for the job URL.
- Result per row: `accept`, `revise` (validator's revised text replaces `answer`), or `flag` (blocks submit; row left for DO). Recorded in `note` as `validator=accept|revised|flag - reason`; no new column. Only the orchestrator writes `data/unknowns.md`.
- Submit gate: a row counts only if confidence `high` and `validator=accept|revised`.
- Procedure: `config/worker-loop.md` section 7.

**Rationale:** Sonnet is the coordinator's stronger model without a new provider. Dropping contact lines resolves the PII concern for resume text without changing D-041 scope. Note-field recording avoids a schema change.

**Revisit when:** DO picks another model or input; a flagged or revised row is wrong; the sanitizer misses or over-drops lines; or a PDF text extractor is added (currently the Markdown source is used).

## D-045: Submit gate uses bank-only answers; validator is a quality pass

**Status:** Tailored free-response rows: amended by D-055 (2026-11-10T06:11:19Z); `validator=substitution` counts as bank.

**Timestamp:** 2026-11-09T09:02:45Z

**Owner:** Decision Owner (user).

**Context:** D-040 gate required every proposed answer to be `high` confidence and validated (D-041, D-044). VAL-1 showed all validated rows so far were `low`, so the gate could not pass. Decision Owner reviewed the gate again and changed the eligibility rule. Submit is still not implemented.

**Decision:** Supersedes the eligibility conditions in D-040 (condition 1) and the submit-gate line in D-044.
1. A job may be submitted only if EVERY answer filled came from the answer bank (`config/answers.md`) or from `confirmed` rows in `data/unknowns.md` (DO-confirmed).
2. If the agent generated any answer for the job (any `proposed` row used, or any `source=agent`), do NOT submit. Leave the filled form for Decision Owner review.
3. Unchanged from D-040: required-empty 0; no required control `missing`; fit and denylist pass; per-run cap 5; first 3 submissions need Decision Owner approval before the click; report generated and used answers after each submit, split bank vs agent.
4. The validator (D-041, D-044) stays as a quality pass on proposals. It is no longer a submit gate.
5. Never-submit (D-001, D-017) stays in force until submit is implemented and tested (SUB-1).

**Rationale:** Bank and confirmed answers are human-reviewed; agent-generated answers never reach submit without a human reviewing the filled form. This removes the unpassable `high` requirement while keeping fail-closed behaviour.

**Revisit when:** Submit is implemented and tested (SUB-1); a wrong answer is submitted or nearly submitted; Decision Owner changes the bank-only rule or the first-3 approval; or the validator is needed as a gate again.

## D-046: `run` opens a headed review window and exits; manual start, no schedule

**Status:** Active. Does not change CRON-1 (scheduling text left as is).

**Timestamp:** 2026-11-09T19:58:37Z

**Owner:** Decision Owner (user).

**Context:** Decision Owner wants to start runs manually, not on a schedule. `run` previously prefilled headless and closed the browser on exit. Decision Owner may be away for hours, so the tool must not wait.

**Decision:**
- `run` prefills in a headed Chrome window, exits immediately with no Enter wait, and leaves one tab per prefilled job open for later review.
- Chrome is launched detached (own process group) with a local-only remote-debugging port (127.0.0.1), driven via Playwright `connect_over_cdp`. The tool never closes it.
- Each run uses a fresh user-data-dir under `~/.config/greenhouse-assistant/review-windows/`, never the `search` profile.
- `open` (Enter wait, closes) and `--headless` are unchanged.
- Never submits. Summary line, `data/runs.md` row, exit codes, caps, denylist and login-needed behaviour are unchanged.
- Implemented in `cli.py` (`_launch_detached`, `_chrome_binary`, `_run` with detach).

**Rationale:** The browser survives process exit without a long wait. A separate profile avoids singleton-lock conflicts with `search` and between runs.

**Tradeoffs:** Review windows do not share the search login (public pages, so fine). Old profile dirs accumulate (no credentials; Decision Owner may delete them). Any local process can attach to the debug port while a window is open. Login-needed path is untested live.

**Revisit when:** Any tradeoff above bites; or a scheduler (CRON-1) is installed (unattended headless may be preferable there).

## D-047: Review and promote flow for the unknowns queue

**Status:** Active.

**Timestamp:** 2026-11-09T20:44:57Z

**Owner:** Decision Owner (user).

**Context:** The loop leaves `proposed` and `unanswered` rows in `data/unknowns.md`. DO reviewed the 2026-11-09 queue (55 rows, 34 entries) in `artifacts/unknowns-review-data.md` and set per-entry decisions.

**Decision:**
- Flow: `config/worker-loop.md` section 8. Coordinator builds one Lavish page; DO confirms, edits, or skips; a promotion worker writes the files. DO never edits the state files.
- Bank facts and job-specific questions go to `config/answers.md` by key. Free response goes to `config/short_form_answers.md` with header = question.
- Promotion applied 2026-11-09: queue 55 rows -> 0 (`data/unknowns.md` reduced to header). `config/answers.md` bank 65 -> 82 rows (+18 new keys, 3 changed, 1 moved out). `config/short_form_answers.md` 13 -> 15 sections (+2: "What makes you the ideal candidate", "Why do you want to join Figma?"). Changed: `gender` -> "I don't wish to answer"; `how did you hear about this opportunity` -> "LinkedIn"; `personal information policy` -> "Acknowledge". Skipped: pronouns (figma), Figma Additional Information, itD start/end dates.

**Rationale:** One review page keeps DO's time short. The worker keeps the banks clean and the queue empty, so the loop's next run only sees new gaps.

**Tradeoffs:** Keys for "how did you hear about twilio/us" are not added (DO mapped them to the existing "how did you hear about this job" key). The itD racial wording key is `racial/ethnic background`, separate from `race`. Manual promotion by a worker; no automatic promotion.

**Revisit when:** The queue grows past one review page; a promoted key misses a live form; or DO changes the skip rules.

**Amendment (2026-11-09T20:50:33Z, Owner: Decision Owner):** Loop rule in `config/worker-loop.md` sections 1 step 4 and 3: before guessing any textarea/free-response question, match it by meaning against `### Q:` headers in `config/short_form_answers.md`; use a match (company/title swapped) and fall back to a `low` proposal only when none matches. Section 8 note: `run` only prefills, so its unanswered rows need the loop before review.

## D-048: Refill of open review windows; max_prefill 5; bank-key fuzzy match; test-mode impersonation

**Status:** Active.

**Timestamp:** 2026-11-09T21:14:43Z

**Owner:** Decision Owner (user).

**Context:** Loop iteration 1 test run (2026-11-09). Review windows were not refilled after answers were banked. `max_prefill` drifted to 10 in the config. Live labels missed bank keys (synonyms, decline wording). The Coordinator answered Lavish review questions in the DO's place for loop iterations 1..N.

**Decision:**
- (a) `refill` command and `data/review-window.json`: answers saved after a run are filled into the still-open window's tabs (see README and `config/worker-loop.md` section 8). Implemented (loop iterations 1/2).
- (b) `max_prefill` restored to 5 (was 10 by drift; D-033; verified `config/guardrails.yaml`). `run --limit N` overrides the cap for one run.
- (c) Fuzzy bank-key matching (`answers.py` `bank_key`) and decline synonyms (`answers.py` `_DECLINE`) approved by DO.
- (d) `config/short_form_answers.md` becomes a code answer layer for free-response questions (implemented: `cli._plan` free layer, text/textarea only, strict key match; verified loop iteration 2).
- (e) Test-mode impersonation: for loop iterations 1..N the Coordinator answered Lavish questions in the DO's place. Every row banked that way has source `impersonated` in `config/answers.md`. These rows are unreviewed. They MUST NOT count as DO-confirmed for the D-045 submit gate.

**Rationale:** Refill lets a later `run` finish open tabs without reopening them. Fuzzy matching and decline synonyms cut required-field misses. Impersonation kept the loop testable without blocking on DO time.

**Tradeoffs:** Impersonated bank rows can carry wrong answers. Coordinator judgment replaced DO judgment for consent, job-specific, and education-date rows.

**Revisit when:** DO reviews the `impersonated` rows and purges or confirms them (then change their source); or submit is built (D-040/D-045 gate must then exclude `impersonated` rows).

**Iteration 2 (2026-11-09, worker):** added aliases `linkedin url` -> `linkedin profile url` and EarnIn immigration label -> `will you now or in the future require sponsorship for employment visa status`; refill drops unknown rows the live form already holds. Refill: itD unanswered 5->4 (linkedin url filled); EarnIn 8335327 required-empty 2->1 (immigration select shows No via CDP); Box required-empty 1->1 (PII city/zip row left open). Submit not clicked; window left open.

## D-049: Employment-history hard rule; impersonated answers promoted to confirmed

**Status:** Active.

**Timestamp:** 2026-11-10T05:01:52Z

**Owner:** Decision Owner (user).

**Context:** Decision Owner: the applicant has only ever worked at Amazon. Employment-history questions about other companies were answered from scattered bank rows, and `impersonated` rows (D-048 (e)) were unreviewed.

**Decision:**
- (a) Hard rule: an employment-history question about a named company ("have you ever been employed at X", "have you previously worked for X", "are you a current or former employee of X", "have you worked with X before (employment history)") is answered **No** when X is not Amazon, and **Yes** when X is Amazon/AWS. Several companies: all Amazon -> Yes; none Amazon -> No; mixed -> fall through. Applied in `cli._plan` before any bank layer, via `answers.py` `employment_history_option` (select/multi only; the pattern is the code constant; employer fact mirrors `config/applicant.yaml` `employment.employers_ever_worked: [Amazon]`). Not triggered by previously applied, referral, relatives, non-compete/restrictions, current-employer questions (bank), work authorization, or "with us". Ambiguous -> bank.
- (b) The 10 `impersonated` rows in `config/answers.md` are promoted to source `you` (DO-confirmed). Backup: `/private/var/folders/gg/6m80srtj76321mfpxhh6l8wc0000gn/T/opencode/answers-backup-20261110T050015Z/answers.md`. Supersedes the "must not count as DO-confirmed" caveat in D-048 (e) for those rows only; other D-048 caveats stand.

**Rationale:** Deterministic rule removes a class of wrong answers the bank could not cover for every company name; promotion clears the review backlog the DO already approved.

**Tradeoffs:** Rule is pattern-based; a new phrasing falls through to the bank (fail closed), so coverage can lag. Promoted rows are not re-reviewed.

**Revisit when:** DO's employment history changes (update the rule and `applicant.yaml`); a false positive appears in an `open` run; or the wording of employment questions changes.

## D-050: Street address and ZIP may be used by agents and sent to the LLM (M5/PII)

**Status:** Active.

**Timestamp:** 2026-11-10T05:36:29Z

**Owner:** Decision Owner (user). Gives the address decision explicitly; supersedes the street-address parts of the PII rules in `AGENTS.md`, D-044 and `config/worker-loop.md` section 5 (see Decision).

**Context:** Live Greenhouse forms ask for a mailing address (EarnIn 8335327, "What is your primary mailing address?", required). Previous rules left it for the DO, which blocked submit. DO instructed agents may handle the street address.

**Decision:**
(a) Agents may use the street address and send it to the LLM. Value lives only in `config/applicant.yaml` (gitignored) as `street_address` and `postal_code`; `config/applicant.example.yaml` holds placeholders only.
(b) `open` fills address questions from profile (`answers.py` `profile_address`, before bank layers): label `address`, `street address`, `address line 1` -> street; `mailing address`, `home address`, `current address`, `what is your (primary) (mailing) address` -> `street, city, state postal`; `zip`, `zip code`, `postal code`, `zip/postal code` -> postal. Exact normalized label only; any part missing falls through to the bank.
(c) The resume sanitizer in `config/worker-loop.md` section 7 no longer drops street or suite/apt lines. Email, phone, URL lines are still dropped.
(d) Still prohibited: SSN and government IDs, payment card or bank details, passwords, latitude and longitude. Unchanged.

**Rationale:** Matches DO instruction; the real mailing address is needed for required fields and the owner is the only person who can check it. Keeps the value out of Git and out of examples.

**Revisit when:** DO changes the address policy; a wrong address reaches a form; or `AGENTS.md` PII bullet is updated (it still says never send street address; stale until DO decides).

## D-051: Launchd daily run installed (CRON-1 scheduler): prefill only

**Status:** Active. Run status: last scheduled run failed (see Context); see TASKS CRON-1.

**Timestamp:** 2026-11-10T05:36:29Z

**Owner:** Decision Owner (user). Scheduler confirmed by DO (D-039 D asked for confirmation before install).

**Context:** D-039 D set a daily 09:00 local run and left the scheduler open. The Coordinator recommended macOS launchd. The job was installed for the user session.

**Decision:**
(a) LaunchAgent `com.greenhouse-assistant.run` (`~/Library/LaunchAgents/com.greenhouse-assistant.run.plist`): daily 09:00 local, `greenhouse-assistant run --family data_engineer`, working dir the project, stdout and stderr to `data/run.log`. Prefill only; never submits (D-046 review windows stay open).
(b) Kickstart run: 2026-11-09 09:10Z row in `data/runs.md` (6 prefilled, required-empty 20 on that run). The 2026-11-09 17:00Z scheduled run exited 2 with `TimeoutError: Locator.click` (prefilled 0), which is recorded in `data/runs.md` and `data/run.log`. Cause not yet found; next scheduled run 2026-11-10 17:00Z.

**Rationale:** Launchd is user-session; the Chrome profile is per user. DO asked for an unattended daily prefill; nothing submits.

**Revisit when:** The 2026-11-10 17:00Z run fails again; the family changes; or DO wants to unload the job (`launchctl bootout gui/$(id -u)/com.greenhouse-assistant.run`).

## D-052: AGENTS.md never-submit bullet matches D-045 wording; Gmail stays `full` for now

**Status:** Active.

**Timestamp:** 2026-11-10T05:36:29Z

**Owner:** Decision Owner (user). Consent given on the Lavish review page.

**Context:** D-043 set the never-submit bullet to D-040. D-045 then changed the eligibility wording to bank-only answers. The current `AGENTS.md` bullet already states the bank-only and no-agent-answer rule, but still cites D-040.

**Decision:**
(a) The never-submit bullet in project `AGENTS.md` follows D-045 wording: submit only when every answer comes from the bank or DO-confirmed rows, no agent-generated answers, and the rest of the D-040 gate passes. Until SUB-1 is built, never submit.
(b) Gmail (`one`): the connection keeps `full` access for now. A read-only connection needs the DO to finish a new consent in the browser. Old key `live::gmail::default::eaff0c42e9464af3a8bb52de3784192d` stays until the DO approves deletion. No Gmail change made by the agent.

**Rationale:** The DO confirmed the submit rule; Gmail scope change needs a browser consent only the DO can give; the old key may still be in use.

**Revisit when:** SUB-1 is built or tested; the DO completes read-only consent; or the DO approves deleting the old Gmail key.

## D-053: Review browsers: not closed; open pending DO approval

**Status:** Active.

**Timestamp:** 2026-11-10T05:36:29Z

**Owner:** Decision Owner (user). Decision: leave the windows open until DO says otherwise.

**Context:** The Coordinator's batch asked to close the review browsers. Check at 2026-11-10T05:36Z found Chrome processes still running with remote-debugging: `data/review-window.json` names live pid 97953 (saved 2026-11-10T05:18Z, EarnIn and other job tabs). The earlier check that they were already gone was wrong.

**Decision:**
Review windows stay open. The agent did not kill them. `data/review-window.json` is kept: it is the live pointer `refill` uses (D-048 (a)).

**Rationale:** Killing a window would drop unreviewed tabs and unlanded work (AGENTS: no teardown without approval). The DO decides when to close.

**Revisit when:** DO approves closing; or the windows are closed by the DO (then `review-window.json` can be removed).

## D-054: AGENTS.md PII bullet amended to match D-050

**Status:** Active.

**Timestamp:** 2026-11-10T05:40:17Z

**Owner:** Decision Owner (user). Explicit DO instruction to amend the PII bullet in project `AGENTS.md`; edits made on that instruction (also `config/agent-sop.md` lines 11 and 71, and D-044 status line).

**Context:** D-050 allowed agents to use and send the street address and ZIP, but the `AGENTS.md` PII bullet still said never send street address.

**Decision:** The `AGENTS.md` PII bullet now allows street address and ZIP (D-050). SSN/government IDs, payment card or bank details, passwords, latitude/longitude, and similar stay prohibited. `config/agent-sop.md` and the D-044 status line follow D-050.

**Rationale:** DO instruction; removes the stale rule that blocked address fields.

**Revisit when:** DO changes the address policy again.

## D-055: Tailored free response counts as bank only for simple substitution

**Status:** Active. Amends D-028 (submit eligibility) and D-045 condition 2 for tailored free-response rows only.

**Timestamp:** 2026-11-10T06:11:19Z

**Owner:** Decision Owner (user).

**Context:** D-028 has the worker tailor free-response answers from `config/short_form_answers.md` to each job. D-045 blocks submit for any `source=agent` answer, so every tailored free response blocked submit. Most tailoring only swaps a company, title or role term; other edits change content.

**Decision:**
(a) A tailored free-response answer counts as a bank answer for the D-045 gate only if the change from its source answer is a simple substitution: company name, job title or role name, team or product name, or a role field swap (e.g. "full stack" to "data engineering").
(b) Any other change (new, removed or reworded claims or sentences, or an answer written fresh with no header match) is agent-generated and blocks submit.
(c) Workers cannot classify or promote. A reviewer (the Coordinator, or a validator run with explicit model `opencode/claude-sonnet-5-5`) compares the tailored text with its source answer and writes the mark in the `note` of the `data/unknowns.md` row: `validator=substitution` (counts as bank) or `validator=generated` (blocks submit). Note fields are `;`-separated.
(d) A tailored free-response row with no mark counts as agent-generated until reviewed.
(e) The reviewer never edits `config/short_form_answers.md`. Procedure: `config/worker-loop.md` section 7b.

**Rationale:** Header-matched substitutions can pass the gate without a human rewriting each answer. Rewritten content stays fail closed. Marks sit in the existing `note` field, so no schema change.

**Tradeoffs:** The substitution call is a model judgment; a wrong `substitution` mark would let generated text count as bank. Unmarked rows stay blocked, so the default is safe.

**Revisit when:** A wrong `substitution` mark is found or submitted; DO changes the substitution list; or the D-045 bank-only rule changes.

## D-056: Bank review via Lavish: 3 agent guesses confirmed, 4 bank rows confirmed

**Timestamp:** 2026-11-10T06:17:29Z

**Owner:** Decision Owner (user).

**Context:** Three Verkada/Atomic Machines form questions had agent-proposed answers only (`proposed`, source `agent`). Four `config/answers.md` rows had source `derived`, `guess`, or "Decision Owner to confirm". Review ran as one Lavish page (`data/bank-review.html`, gitignored, deleted after apply).

**Decision:** Decision Owner confirmed all 7 rows as shown (no edits, no removals).
- Moved to `config/answers.md` (source `you`), removed from `data/unknowns.md`: 3 rows (Linux experience: Yes; 3 years systems software: Yes; onsite five days Mon-Fri: Yes). Dedupe by key: no conflicts.
- Kept in `config/answers.md`, source changed to `you`: 4 rows (veteran status; everpure previously worked; everpure deemed export; discipline).
- Backups taken outside repo before apply.

**Counts:** `config/answers.md` 91 → 94 rows. `data/unknowns.md` 12 → 9 rows. Conflicts: 0.

**Rationale:** DO review of agent guesses and derived bank rows per D-027, D-036, D-047, D-045.

**Revisit when:** A confirmed answer proves wrong on a real form, or a new derived/guess bank row appears.

## D-057: Fuzzy bank fills (`ok~bank`) do not count as bank for the submit gate until reviewed

**Status:** Coordinator default, revisit on DO feedback. Amends D-045 condition 1 and D-055 scope for fuzzy bank fills only.

**Timestamp:** 2026-11-10T06:21:41Z

**Owner:** Decision Owner (user).

**Context:** `open` fills a question from a fuzzy `config/answers.md` key and reports `ok~bank` (D-020, D-048). Fuzzy matching can pick a bank key that is close but not the same question. D-045 counts bank rows as bank, so a fuzzy fill could pass the gate unreviewed. Code rule (`answers.py` `_FUZZY_COVER` 0.5, `_FUZZY_LEN` 1.5): key tokens <= 1.5x question tokens and shared tokens >= 50% of both sides. Exact and alias matches are not affected.

**Decision:** Coordinator default until the DO decides otherwise:
(a) Exact-key and alias bank fills count as bank for the D-045 gate.
(b) A fuzzy bank fill (`ok~bank`) does NOT count as bank until either (i) a reviewer (Coordinator, or `opencode/claude-sonnet-5-5`) marks it `validator=substitution`, or (ii) the DO makes it an exact bank key (the question text becomes its own `key` in `config/answers.md`, or an alias).
(c) Until (i) or (ii), an `ok~bank` fill blocks submit like a `proposed` row; the form is left for DO review.
(d) Fuzzy rule unchanged: key tokens <= 1.5x question tokens and shared tokens >= 50% of each side.

**Rationale:** Fail closed on a match the code cannot prove is the same question. The reviewer path or an exact key clears it with a human or model judgment on the specific question.

**Tradeoffs:** Many dropdown and basic fills will block submit until keys are made exact. Note: `answers.md` rows have no note field, so there is no mark slot for a fuzzy fill; until the mark location is defined, route (ii) is the operative clearance.

**Revisit when:** DO rules on the default or changes the fuzzy rule; a mark slot for fuzzy fills is defined; a fuzzy fill is found wrong on a real form; or SUB-1 is built.

## D-058: Bank keys confirmed for fuzzy fills on 5 jobs (Lavish review)

**Timestamp:** 2026-11-10T06:32:14Z

**Owner:** Decision Owner (user).

**Context:** Five jobs (Verkada 5283637007, PlayStation Global 6237581004, SpaceXSI Kernels 5286869007, SpaceXSI Training 5286879007, Atomic Machines 4478735009) filled some questions via fuzzy bank keys (`ok~bank`, D-057). Live labels differed from bank keys. Review ran as one Lavish page (`data/key-review.html`, gitignored, deleted after apply).

**Decision:** Decision Owner decided per item (answers as shown, no edits except as noted):
- Confirmed as exact keys (source `you`, appended to `config/answers.md`), 5 rows:
  - Verkada master's OR bachelor's (Yes/No): answer No (as shown). Coordinator flagged that the live wording accepts a Bachelor's and the applicant holds one; DO kept No.
  - Verkada onsite five days per week at San Mateo: Yes.
  - SpaceXSI "If working in the US, will you now ... sponsorship": No (both jobs).
  - SpaceXSI "How did you hear about us?": LinkedIn (both jobs).
  - Atomic "Are you legally allowed to work in the United States?": Yes.
- Skipped: SpaceXSI "Full Legal Name in Native Language" (no bank value; stays unknown, required-empty 1 on both SpaceXSI jobs).
- Stale proposed rows kept (no removal): Atomic current location (bank alias covers it); SpaceXSI Kernels preferred coding language (not bank-covered; still proposed).

**Counts:** `config/answers.md` 94 -> 99 rows. `data/unknowns.md` unchanged (9 rows). Conflicts: 0. Backup taken outside repo before apply.

**Verification (headless `open`, one run, 5 tabs; never submitted):**
- Verkada: required-empty 0; unanswered 0; ok~bank 0; proposed used 0; bank-only eligible YES (gender uses exact key with approximate option, `ok~`).
- PlayStation: required-empty 0; unanswered 0; ok~bank 0; proposed used 0; bank-only eligible YES.
- SpaceXSI Kernels: required-empty 1 (native name); ok~bank 0; proposed used 1 (preferred coding language); bank-only eligible NO.
- SpaceXSI Training: required-empty 1 (native name); ok~bank 0; bank-only eligible NO.
- Atomic: required-empty 0; unanswered 0; ok~bank 0; proposed used 0 (bank alias); bank-only eligible YES.
- `pytest -q`: 92 passed.

**Rationale:** Exact keys make the matched questions bank-only (D-045, D-057 (b)(ii)). Native-name answer not guessed (no bank value).

**Revisit when:** Native-name answer is provided (then re-run the two SpaceXSI jobs); preferred coding language row is needed for submit; the Verkada master's answer proves wrong on a real form; the `open` run rewrote `data/applications.md` recorded timestamps (already happened; no content change).

## D-059: Five jobs submitted manually by DO; tracker and bank corrected; submit code on hold

**Timestamp:** 2026-11-10T06:49:30Z

**Owner:** Decision Owner (user).

**Context:** DO submitted all five D-058 jobs himself on 2026-11-10 (Verkada 5283637007, PlayStation Global 6237581004, SpaceXSI Kernels 5286869007, SpaceXSI Training 5286879007, Atomic Machines 4478735009). The tool did not submit any of them. Tracker still showed `prefilled`.

**Decision:**
- `data/applications.md`: the 5 rows set to `submitted` (one row per URL; date column unchanged, it holds the prefill timestamp only).
- `config/answers.md`: Verkada master's-or-bachelor's key (D-058) answer changed No -> Yes, source `you`, per DO. This amends D-058 for that row only. Live label normalizes to the bank key exactly (checked against board API). SpaceXSI "Full Legal Name in Native Language (e.g. Chinese Characters, Cyrillic, Farsi etc)" added as exact key, answer = applicant full legal name (value kept in gitignored `config/answers.md`), source `you`; it normalizes to the live label on both SpaceXSI jobs.
- `data/unknowns.md`: the two SpaceXSI native-name `unanswered` rows removed (now banked).
- Submit code is not started. Per DO, no `open`, `refill`, or live-browser work for these jobs.
- Coordinator default: DO manual submits do not count toward the "first 3 submissions need Decision Owner approval" rule in SUB-1 (the rule counts tool submissions only).

**Rationale:** Tracker and bank must match what was actually submitted so later runs do not treat submitted jobs as open and so the native-name answer is bank-only.

**Revisit when:** The submit gate is built (SUB-1), or the DO wants manual submits counted toward the first-3 approval rule.

## D-060: Denylist edited by Decision Owner; high-value names removed, Figma added

**Timestamp:** 2026-11-10T07:05:00Z

**Owner:** Decision Owner (user).

**Context:** DO edited `config/denylist.md` on 2026-11-10 by hand. Staged diff (`git diff --cached -- config/denylist.md`) shows removed entries: Uber (Uber Technologies) (Uber Freight), Anthropic, Apple, Microsoft (GitHub), Netflix, Stripe, Snap Inc. (Snapchat). Added: Figma. Unchanged content: Google (Alphabet) (YouTube), OpenAI, Amazon (AWS) (Twitch), Meta (Facebook) (Instagram) (WhatsApp) (Meta Platforms) (Meta and Amazon lines moved to the end of the list; content unchanged). Alias entries YouTube and AWS are unchanged.

**Decision:**
- Denylist now: Google (Alphabet) (YouTube), Figma, OpenAI, Amazon (AWS) (Twitch), Meta (Facebook) (Instagram) (WhatsApp) (Meta Platforms).
- Supersedes for the removed names only: D-039 "keep aliases, no other names" (its audit kept all entries) and the original GRD-2 high-value seed (D-035 scope) for Uber, Anthropic, Apple, Microsoft, Netflix, Stripe, Snap.
- File header comment still says "all kept" (D-039); left as is, stale for this edit.

**Rationale:** DO's own choice; denylist is hand-edited by DO.

**Revisit when:** DO wants high-value peers (removed names above) back on the denylist.
