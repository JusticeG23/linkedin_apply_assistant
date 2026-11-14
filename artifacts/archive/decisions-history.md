# Decisions history (archive)

Archived 2026-11-12 from DECISIONS.md during the Layout B restructure (see artifacts/archive/decisions-restructure.md). Text below is condensed, not verbatim, from DECISIONS.md before restructure (audit 2026-11-13: some blocks rewritten, some timestamp and status lines dropped; see `artifacts/memory-audit-state.md`). For verbatim pre-restructure text use git history (HEAD). IDs kept; DECISIONS.md index rows marked archived point here.

## D-004: Preserve legacy work before destructive cleanup

> Archive disposition (2026-11-12): fully superseded by D-018 (2026-11-05); history only.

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

## D-006: Use data-platform resume sources for Twitch trial

> Archive disposition (2026-11-12): stale; Twitch trial finished, history only.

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

## D-010: Required blockers stop all automated browser mutation

> Archive disposition (2026-11-12): fully superseded by D-017; history only.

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

> Archive disposition (2026-11-12): stale; short-answer layer now live (D-048 d), history only.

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

## D-013: Preserve existing plans with numbered revisions

> Archive disposition (2026-11-12): fully superseded by D-017; history only.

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

> Archive disposition (2026-11-12): fully superseded by D-017; history only.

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

> Archive disposition (2026-11-12): stale; cross-board search added by D-030, history only.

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

## D-026: Scheduled runner, email security code, and submit boundary

> Archive disposition (2026-11-12): stale; email assumption confirmed by D-042 and submit line superseded by D-040, history only.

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

## Legacy LinkedIn decisions

> Archive disposition (2026-11-12): retired LinkedIn flow (no ID), not Greenhouse POC scope; history only.

These apply only to the retired LinkedIn flow; they are not Greenhouse POC
requirements:

- Canonical LinkedIn job detail pages as screening evidence.
- Deterministic job-fit filters before an advisory job-requirements judge.
- Human approval before inserting discovered jobs into SQLite.
- SQLite as storage for LinkedIn discovery queue/export.

The Greenhouse POC does not yet require job screening, LLM job judging, a job
queue, or SQLite. See `PLAN.md` and `TASKS.md` for current scope and blockers.

## D-043: AGENTS.md never-submit bullet updated to D-040

> Archive disposition (2026-11-12): fully superseded by D-052 (2026-11-10); history only.

**Timestamp:** 2026-11-09T08:46:31Z

**Owner:** Decision Owner (user).

**Context:** Decision Owner chose policy (b) (D-040) and explicitly approved updating `AGENTS.md` now (Q5 yes). Q5 applies only with (b) or (c).

**Decision:** Edit only the never-submit bullet in project `AGENTS.md` to state the D-040 policy. Submit is not implemented; until it is, the tool never submits.

**Rationale:** Keep the project's rule file in line with the approved policy; limited edit only.

**Revisit when:** D-040 gate changes or Decision Owner reverts to never-submit.

## D-051: Launchd daily run installed (CRON-1 scheduler): prefill only

> Archive disposition (2026-11-12): stale point-in-time status (last scheduled run failed); history only.

**Status:** Active. Run status: last scheduled run failed (see Context); see TASKS CRON-1.

**Timestamp:** 2026-11-10T05:36:29Z

**Owner:** Decision Owner (user). Scheduler confirmed by DO (D-039 D asked for confirmation before install).

**Context:** D-039 D set a daily 09:00 local run and left the scheduler open. The Coordinator recommended macOS launchd. The job was installed for the user session.

**Decision:**
(a) LaunchAgent `com.greenhouse-assistant.run` (`~/Library/LaunchAgents/com.greenhouse-assistant.run.plist`): daily 09:00 local, `greenhouse-assistant run --family data_engineer`, working dir the project, stdout and stderr to `data/run.log`. Prefill only; never submits (D-046 review windows stay open).
(b) Kickstart run: 2026-11-09 09:10Z row in `data/runs.md` (6 prefilled, required-empty 20 on that run). The 2026-11-09 17:00Z scheduled run exited 2 with `TimeoutError: Locator.click` (prefilled 0), which is recorded in `data/runs.md` and `data/run.log`. Cause not yet found; next scheduled run 2026-11-10 17:00Z.

**Rationale:** Launchd is user-session; the Chrome profile is per user. DO asked for an unattended daily prefill; nothing submits.

**Revisit when:** The 2026-11-10 17:00Z run fails again; the family changes; or DO wants to unload the job (`launchctl bootout gui/$(id -u)/com.greenhouse-assistant.run`).

## D-001 (folded into D-017)

> Archive disposition (2026-11-12): folded into D-017 (submit boundary and blocker wording); form-answer rule per D-027, submit gate per D-045. Verbatim block below.

**Owner:** Decision Owner.
- Context: Human review and submission boundary is a project success criterion (`PLAN.md:19-24,59-65`).
- Decision: Never click the final submit control until submit is implemented and the D-040/D-045 gate passes. Unsupported required fields and required cover letters block the run (blocker wording superseded by D-017). Eligible short-text generation only under the answer policy and approved evidence sources.
- Rationale: The user owns final content and submission. Unknown facts must not be guessed (form-answer rule amended by D-027).
- Revisit when: Decision Owner changes submission boundary, answer policy, or evidence rules.

## D-003 (folded into D-019)

> Archive disposition (2026-11-12): folded into D-019 (PII/LLM rule; profile-local and PDF-upload lines carried into D-019). Verbatim block below.

**Owner:** Decision Owner.
- Context: Approved contract bounds local profile and resume inputs (contract in rollback tarball).
- Decision: Private profile stays local; PDF resume is upload-only. Minimal CLI reads no Markdown resume and calls no LLM. Reviewed Markdown excerpts only if short-answer generation is added later. Relaxed by D-019 (ordinary profile facts may go to an LLM).
- Rationale: Personal data and answer provenance need explicit boundaries.
- Revisit when: Decision Owner approves a changed data/LLM boundary or input schema.

## D-020 (folded into D-027)

> Archive disposition (2026-11-12): folded into D-027 (answer bank, agent judgement, select-option rules, guess rule). Verbatim block below.

**Owner:** Decision Owner.
- Context: `open` prefills only name, email, phone, location and resume. Custom questions vary in wording and options.
- Decision: Code stays deterministic: fetch questions from the Greenhouse API, look up the local answer bank, fill by control type, read back, never submit. The agent (in-session LLM, no API key) is used only for judgement: map a question to profile facts, pick the exact option label, draft free text. Questions without a banked answer go to `data/unknowns.md` and stay blank. Answers live in `config/answers.md` (markdown table, git-ignored). A select answer is used only if it exactly matches an option. Sensitive, legal and self-identification questions are treated like any other. Free-text answers are drafted into the table from the resume and short-form answers, then filled by `open`. Supersedes D-001's ban on short-text generation. Submit stays human. "Never guess" is superseded for form answers by D-027 (and D-021).
- Rationale: No API key, dependency or per-run model call; answers are reusable and reviewable.
- Revisit when: Volume makes the manual loop slow (switch to direct LLM API), or a wrong answer is filled.

## D-021 (folded into D-027)

> Archive disposition (2026-11-12): folded into D-027 (fuzzy closest-option rule, guess: review marker). Verbatim block below.

**Owner:** Decision Owner.
- Context: Nothing is submitted yet; strict exact-answers-only slowed testing.
- Decision: While testing (no submission), best-effort guesses are allowed for unfilled fields, marked `guess: review` in the bank. When a dropdown answer has no exact match, code picks the closest real option by fuzzy matching (rapidfuzz/difflib, minimum score about 60) and reports `ok~`. No LLM call in code. Unresolved questions are filled by the agent into the bank. Supersedes D-020's "never guess". Revisit before any real submission.
- Rationale: Speed; fuzzy matching is free and deterministic.
- Revisit when: The owner submits real applications, or a guess is wrong.

## D-024 (folded into D-033)

> Archive disposition (2026-11-12): folded into D-033 (`--limit` prefill cap; jobs-read cap superseded there). Verbatim block below.

**Owner:** Decision Owner.
- Context: M4 needs per-run caps (GRD-1). DO set the prefill cap at the number of jobs passing filters, capped, starting at 5.
- Decision: `discover --filter` keeps at most `--limit N` matches, applied after fit filtering and the denylist; default 5 (`cli.DEFAULT_LIMIT`). Summary line states the cap when it trims. No "jobs read" cap was set here (superseded by D-033).
- Rationale: Simple, visible bound on how many jobs a run hands to `open`.
- Revisit when: DO sets a different value, moves it to config, or defines a "jobs read" cap.

## D-025 (folded into D-060)

> Archive disposition (2026-11-12): folded into D-060 (denylist rules; list changes). Verbatim block below.

**Owner:** Decision Owner.
- Context: High-value companies must never be applied to (GRD-2). DO gave Google, Uber, Anthropic and asked for obvious peers.
- Decision: Denylist file `config/denylist.md`, one `- Company` per line, optional `(alias)`. Match on normalized names (lowercase, punctuation removed, Inc/LLC/Corp/Ltd dropped): equal, or rapidfuzz ratio >= 85, or every entry word present in the company name (`Google Cloud` matches `Google`). `discover --filter` rejects a denylisted board (`company_denylisted`); `open` refuses before any browser action. Aliases cover spellings fuzzy matching cannot reach. Examples: `Snapdragon Labs`, `Snapfish`, `Metabase`, `Applied Intuition`, `Snowflake` do not match; `Stripes` and `Apple Hospitality` match (accepted). Original seed list superseded by D-060; plain `discover` not refused (D-038).
- Rationale: Errs toward refusing; threshold 85 avoids short-name false positives; reuses rapidfuzz.
- Revisit when: A wrong refusal or miss is seen, or Decision Owner edits the list.

## D-027 (replaced by D-027 net rule; old text overturned/merged)

> Archive disposition (2026-11-12): surviving D-027 rewritten as the merged net rule (absorbs D-020, D-021); row-move clause still per D-036. Verbatim old block below.

**Owner:** Decision Owner.
- Context: M3 worker loop (AGT-1, AGT-2). Questions not in `config/answers.md` were left blank and listed in `data/unknowns.md`, so every run needed manual gap filling. DO wants the worker to fill without waiting, with human review as the safeguard.
- Decision: For an unknown question (not in `config/answers.md` or confirmed rows in `data/unknowns.md`), the worker always proposes an answer, guessing if unsure. Proposed answers are filled immediately and logged to `data/unknowns.md` with status `proposed`, source/confidence and job URL. DO promotes a proposal by editing the answer and setting status `confirmed`; DO does not move rows between files (amended by D-036). The tool reads `confirmed` rows and `config/answers.md`; `proposed` rows are not reused until confirmed. Supersedes the "unknown facts are never guessed" rule (D-001, D-020) for form answers only. Human review and never-submit (D-001, D-017) unchanged.
- Rationale: Wrong guesses are caught at mandatory human review and never reach submit. Confirmed-only reuse keeps unverified guesses from spreading.
- Revisit when: A wrong proposal is submitted or nearly submitted, real submission is enabled (SUB-1), or DO restores the no-guess rule.

## D-030 (folded into D-031)

> Archive disposition (2026-11-12): folded into D-031 (login-based search rules; location part was already superseded by D-031). Verbatim block below.

**Owner:** Decision Owner.
- Context: SRCH-1 needs keyword and location search across boards. Logged-out `my.greenhouse.io/jobs/search` redirects to sign-in. Logged-in search returns JSON-backed results (`artifacts/archive/srch-1-search-test.md`).
- Decision: Login-based search on `my.greenhouse.io` approved with DO's own account, read-only. DO types credentials and any email code; the agent never handles them. Persistent Playwright Chrome profile at `~/.config/greenhouse-assistant/chrome-profile`, outside the repo, never DO's normal profile. No CAPTCHA or bot-block circumvention; stop and report. Seed board-API route (`config/seeds.md`, `boards-api.greenhouse.io`) kept as fallback. Never-submit unchanged. Location part superseded by D-031.
- Rationale: Logged-in search is the only cross-company keyword search found. Location is not enforced server-side. Persistent profile keeps the login out of the repo.
- Revisit when: Greenhouse ToS or account policy changes or blocks the session; DO withdraws approval; session expiry makes search unreliable; or the seed fallback replaces it.

## D-035 (folded into D-060)

> Archive disposition (2026-11-12): folded into D-060 (short-name exact-only rule, missing-name refusal; removed-names part already superseded by D-060). Verbatim block below.

**Owner:** Decision Owner (defaults set by Coordinator while DO did not answer; revisit on DO feedback).
- Context: M4 denylist audit (`artifacts/archive/m4-denylist-audit.md`). `Snap-on`, `Snap Finance`, `Apple Bank`, `Apple Hospitality` matched via word-subset rule. A missing company name silently skipped the denylist at `open`, `filter_board` and search rows. `config/denylist.md` listed LinkedIn under Microsoft.
- Decision:
  - Single-word entries of 5 characters or fewer (`Snap`, `Apple`, `Uber`, `Meta`) match by equality or similarity only, not word-subset. Legal and subsidiary names listed as explicit aliases.
  - LinkedIn alias removed from Microsoft. Other aliases kept. Waymo not added.
  - Missing or blank company name refused, not skipped: `company_missing` in `filter_board` (covers discover and search rows) and in `open` preflight.
  Removed-names part superseded by D-060.
- Rationale: Denylist errs toward refusing, but a missing name must not disable the check. Exact-only for short names avoids false refusals. Trade-off: unlisted subsidiaries such as `Meta Hospitality` no longer match.
- Revisit when: DO edits the list or flags a wrong refusal or miss; or a short-name subsidiary needs refusal (list it as an alias).

## D-037 (folded into D-061)

> Archive disposition (2026-11-12): folded into D-061 (identity-field rule as amended by D-061 decline aliases; 3-run budget; runbook location). Verbatim block below.

**Owner:** Decision Owner (Coordinator default for the identity rule; revisit on DO feedback).
- Context: M3 integration (AGT-1) and AGT-4 found optional personal-identity fields (pronouns, gender identity, sexual orientation, similar) with no profile fact and no decline option; D-027 says always guess. Verification `open` runs were not counted in the rerun budget (Sony, Everpure), so the budget was exceeded twice.
- Decision:
  - Optional personal-identity fields with no profile fact and no decline option: leave blank and report key and label. Every other unknown gets a guess per D-027, required or optional.
  - Every `open` run counts toward the budget, including verification runs. Maximum 3 runs per job (run 1 plus 2 reruns).
  - Runbook moved from `artifacts/` to `config/worker-loop.md` (tracked). Corrections: title and company from the `open` job line; a header naming another company is swapped and its title reported; no `|` in notes; unlabeled checkbox key `checkbox:<id>` (can take `proposed`); bank value not in page options falls through to proposals.
  Decline-row fill reading amended by D-061.
- Rationale: Identity guesses add no value and risk wrong self-description. Counting verification runs keeps the budget honest.
- Revisit when: DO wants identity fields guessed; a required identity field has no profile fact; or reruns need a higher cap.

## D-040 (folded into D-045)

> Archive disposition (2026-11-12): folded into D-045 (submit gate; condition 1 already superseded there). Verbatim block below.

**Owner:** Decision Owner.
- Context: D-001 and D-017 forbid submit. DO reviewed the submit gate in one Lavish page (`data/submit-gate.html`, ignored; feedback 2026-11-09).
- Decision: Policy (b). The tool may submit only when ALL gate conditions pass:
  1. Every proposed answer is `high` confidence and validated (superseded by D-045: bank-only answers).
  2. Required-empty is 0 and no required control is `missing`.
  3. The job passes fit criteria and the company denylist.
  4. Submit cap per run: 5 (earlier default was 1).
  5. The first 3 submissions need DO approval before the click.
  Any failed condition blocks submit (fail closed). Report after each submit: generated answers; record in `data/runs.md` and `data/applications.md` (status `submitted`). Intent only: DO intends to submit five open review jobs (Verkada 5283644007, Sony 6226474004, Figma 5552549004, Everpure 8306078, Verkada 5283655007) once submit is implemented and the gate passes. Nothing submitted; submit not implemented.
- Rationale: Gated submit chosen over never-submit; caps and approval keep first runs human-checked.
- Revisit when: Submit is implemented and tested (SUB-1); a wrong answer is submitted; cap or first-N approval changes; or the cron run is considered for submit (PLAN open question).

## D-041 (folded into D-044)

> Archive disposition (2026-11-12): folded into D-044 (validator decision; submit-gate role already moved to D-045). Verbatim block below.

**Owner:** Decision Owner.
- Context: Haiku-proposed answers can be wrong. DO asked for a stronger second model to validate guesses before they count toward submit.
- Decision: Validator: yes. Model: left open by DO (VAL-1 blocked; D-044 sets the model). Scope: all proposed rows. Result: `revise` uses the validator's answer; `flag` blocks submit and leaves the answer for DO; `accept` keeps the agent answer. Validator sees question, options, answer, basis note, job title and company, and resume text; no profile facts. No longer a submit gate (D-045).
- Rationale: A second model reduces wrong answers; revise lets validator fixes count without manual edits.
- Revisit when: Exact model is chosen; resume PII concern resolved; validator error rate seen; or DO changes scope or result handling.

## D-042 (folded into D-062)

> Archive disposition (2026-11-12): folded into D-062 (security-code rules unchanged; status-email widening). Verbatim block below.

**Owner:** Decision Owner.
- Context: The submit step needs the emailed Greenhouse security code. D-026 assumed `one` Gmail access; this confirms it.
- Decision: The agent may read Gmail via the `one` skill to fetch the latest Greenhouse security code for the submit step only. Sender must be Greenhouse; subject must be the Greenhouse security code; newest matching message only; the code is never stored (used once, then discarded). Widened by D-062 to status emails.
- Rationale: DO approved the email step; restrictions limit access to one message type.
- Revisit when: Gmail access scope changes, Greenhouse changes its email, or DO withdraws access.

## D-045 (replaced by D-045 net rule; old text overturned/merged)

> Archive disposition (2026-11-12): surviving D-045 rewritten as the complete net submit gate (absorbs D-040, D-055, D-057). Verbatim old block below.

**Owner:** Decision Owner.
- Context: The D-040 gate required every proposed answer to be `high` confidence and validated (D-041, D-044). VAL-1 showed all validated rows so far were `low`, so the gate could not pass. DO reviewed the gate again and changed the eligibility rule. Submit still not implemented.
- Decision: Supersedes D-040 condition 1 and the D-044 submit-gate line.
  1. A job may be submitted only if EVERY answer filled came from the answer bank (`config/answers.md`) or from `confirmed` rows in `data/unknowns.md` (DO-confirmed).
  2. If the agent generated any answer for the job (any `proposed` row used, or any `source=agent`), do NOT submit. Leave the filled form for DO review.
  3. Unchanged from D-040: required-empty 0; no required control `missing`; fit and denylist pass; per-run cap 5; first 3 submissions need DO approval before the click; report generated and used answers after each submit, split bank vs agent.
  4. The validator (D-041, D-044) stays a quality pass on proposals, no longer a submit gate.
  5. Never-submit (D-001, D-017) stays in force until submit is implemented and tested (SUB-1).
- Rationale: Bank and confirmed answers are human-reviewed; agent-generated answers never reach submit without a human reviewing the filled form.
- Revisit when: Submit is implemented and tested (SUB-1); a wrong answer is submitted or nearly so; DO changes the bank-only rule or first-3 approval; or the validator is needed as a gate again.

## D-055 (folded into D-045)

> Archive disposition (2026-11-12): folded into D-045 (tailored free-response substitution rule). Verbatim block below.

**Owner:** Decision Owner.
- Context: D-028 has the worker tailor free-response answers from `config/short_form_answers.md` to each job. D-045 blocks submit for any `source=agent` answer, so every tailored free response blocked submit. Most tailoring only swaps a company, title or role term; other edits change content.
- Decision: Amends D-028 (submit eligibility) and D-045 condition 2 for tailored free-response rows only.
  - (a) A tailored free-response answer counts as bank for the D-045 gate only if the change from its source answer is a simple substitution: company name, job title or role name, team or product name, or a role field swap (e.g. "full stack" to "data engineering").
  - (b) Any other change (new, removed or reworded claims or sentences, or an answer written fresh with no header match) is agent-generated and blocks submit.
  - (c) Workers cannot classify or promote. A reviewer (the Coordinator, or a validator run with explicit model `opencode/claude-sonnet-5-5`) compares tailored text with its source answer and writes the mark in the `note` of the `data/unknowns.md` row: `validator=substitution` (counts as bank) or `validator=generated` (blocks submit). Note fields are `;`-separated.
  - (d) A tailored free-response row with no mark counts as agent-generated until reviewed.
  - (e) The reviewer never edits `config/short_form_answers.md`. Procedure: `config/worker-loop.md` section 7b.
- Rationale: Header-matched substitutions can pass the gate without a human rewriting each answer; rewritten content stays fail closed.
- Tradeoffs: The substitution call is a model judgment; a wrong `substitution` mark would let generated text count as bank. Unmarked rows stay blocked, so the default is safe.
- Revisit when: A wrong `substitution` mark is found or submitted; DO changes the substitution list; or the D-045 bank-only rule changes.

## D-057 (folded into D-045)

> Archive disposition (2026-11-12): folded into D-045 (fuzzy bank-fill clearance rule). Verbatim block below.

**Owner:** Decision Owner (Coordinator default, until DO decides; revisit on DO feedback).
- Context: `open` fills a question from a fuzzy `config/answers.md` key and reports `ok~bank` (D-020, D-048). Fuzzy matching can pick a bank key that is close but not the same question. D-045 counts bank rows as bank, so a fuzzy fill could pass the gate unreviewed. Code rule (`answers.py` `_FUZZY_COVER` 0.5, `_FUZZY_LEN` 1.5): key tokens at most 1.5x question tokens and shared tokens at least 50% of both sides. Exact and alias matches are not affected.
- Decision:
  - (a) Exact-key and alias bank fills count as bank for the D-045 gate.
  - (b) A fuzzy bank fill (`ok~bank`) does NOT count as bank until either (i) a reviewer (Coordinator, or `opencode/claude-sonnet-5-5`) marks it `validator=substitution`, or (ii) DO makes it an exact bank key (question text becomes its own `key` or alias in `config/answers.md`).
  - (c) Until (i) or (ii), an `ok~bank` fill blocks submit like a `proposed` row; the form is left for DO review.
  - (d) Fuzzy rule unchanged.
- Rationale: Fail closed on a match the code cannot prove is the same question. The reviewer path or an exact key clears it.
- Tradeoffs: Many dropdown and basic fills will block submit until keys are exact. `answers.md` rows have no note field, so there is no mark slot for a fuzzy fill; route (ii) is the operative clearance until a mark location is defined.
- Revisit when: DO rules on the default or changes the fuzzy rule; a mark slot for fuzzy fills is defined; a fuzzy fill is found wrong on a real form; or SUB-1 is built.

## D-058 (folded into D-059)

> Archive disposition (2026-11-12): folded into D-059 (bank-key decisions; native-name item resolved there). Verbatim block below.

**Owner:** Decision Owner (amended for one row by D-059).
- Context: Five jobs (Verkada 5283637007, PlayStation Global 6237581004, SpaceXSI Kernels 5286869007, SpaceXSI Training 5286879007, Atomic Machines 4478735009) filled some questions via fuzzy bank keys (`ok~bank`, D-057). Live labels differed from bank keys. Review ran as one Lavish page (`data/key-review.html`, gitignored, deleted after apply).
- Decision: DO decided per item (answers as shown).
  - Confirmed as exact keys (source `you`, appended to `config/answers.md`): Verkada master's OR bachelor's: No (as shown; changed to Yes by D-059); Verkada onsite five days per week at San Mateo: Yes; SpaceXSI "If working in the US, will you now ... sponsorship": No (both jobs); SpaceXSI "How did you hear about us?": LinkedIn (both jobs); Atomic "Are you legally allowed to work in the United States?": Yes.
  - Skipped: SpaceXSI "Full Legal Name in Native Language" (no bank value; stays unknown, required-empty 1 on both SpaceXSI jobs).
  - Stale proposed rows kept: Atomic current location (bank alias covers it); SpaceXSI Kernels preferred coding language (still proposed).
  - Counts: `config/answers.md` 94 to 99 rows; `data/unknowns.md` unchanged (9). Conflicts 0.
  - Verification (headless `open`, 5 tabs, never submitted): Verkada, PlayStation and Atomic bank-only eligible YES (required-empty 0); SpaceXSI Kernels and Training required-empty 1 (native name), bank-only eligible NO. `pytest -q`: 92 passed.
- Rationale: Exact keys make the matched questions bank-only (D-045, D-057 (b)(ii)). Native-name answer not guessed.
- Revisit when: Native-name answer is provided (then re-run the two SpaceXSI jobs); preferred coding language row is needed for submit; the Verkada master's answer proves wrong on a real form.

