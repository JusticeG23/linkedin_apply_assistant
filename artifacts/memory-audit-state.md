# Memory audit: root state files (2026-11-13, read-only)

Scope: AGENTS.md (31 ln), PLAN.md (137), TASKS.md (175), DECISIONS.md (438; index L9-73, blocks L77-438), artifacts/archive/decisions-history.md (451), config/worker-loop.md (163), config/agent-sop.md (90), README.md (218, cites only), ~/.config/opencode/AGENTS.md (read only). No edits except this file. Not committed.

## 0. Validation of the folding pass

- Index: 63 rows (D-001..D-063). 38 active/amended rows = 38 `## D-` blocks. No active row without block, no block for archived row. PASS.
- Archived index rows (25) all have a `## D-xxx (folded into ...)` entry in `artifacts/archive/decisions-history.md`. PASS for presence.
- HEAD (`git show HEAD:DECISIONS.md`, 1380 ln, 60 blocks) minus live blocks = 25 IDs, all present in history. PASS.
- FAIL: history is NOT verbatim as its header claims (L3: "Text below is verbatim"). Word/sentence diff vs HEAD:
  - Verbatim (OK): D-004, D-006, D-010, D-011, D-013, D-014, D-015, D-026, D-043, D-051.
  - Condensed/rewritten, lost text: D-001, D-003, D-020, D-021, D-024, D-025, D-030, D-035, D-037, D-040, D-041, D-042, D-055, D-057, D-058 (also D-027, D-045 old versions).
  - Dropped: all `**Timestamp:**` and `**Status:**` lines; D-040 "Intent recorded" list of 5 jobs (0 hits in history); D-058 counts/verification detail shortened; D-042 restrictions shortened; D-021 timestamp.
- Restructure source was 1428 ln (`artifacts/archive/decisions-restructure.md:3`); HEAD is 1380 ln. ~48 ln of pre-restructure text may exist in neither HEAD nor history. Unverified.
- Folded IDs still cited as LIVE (should point to successor):
  - AGENTS.md:13 D-040 (submit policy bullet)
  - PLAN.md:21 D-055; :22 D-041; :28,:30,:62,:119 D-040; :50 D-021; :62,:121,:130 D-042; :31,:102 D-055
  - TASKS.md:37 D-020; :41 D-021; :88,:171 D-037; :143 D-042; :152 D-040,D-055,D-057; :153 D-040; :160 D-055; :173 D-041
  - README.md:168 D-040; :197 D-040,D-041
  - config/agent-sop.md:5 D-040; config/worker-loop.md:5 D-020,D-040,D-041 (D-040 at :135 "as amended")
- Git: DECISIONS.md and TASKS.md modified, uncommitted; history + restructure untracked.

## 1. Conflicts (top first)

1. **Lossy folding vs full-fidelity rule.** `artifacts/archive/decisions-history.md:3` says verbatim; false (see §0). Global AGENTS "Keep canonical plans, decisions... full-fidelity" (~/.config/opencode/AGENTS.md, Compression section). Current = HEAD (`git show HEAD:DECISIONS.md`). Fix: rebuild history blocks from HEAD verbatim; fix header.
2. **Submit rule text.** AGENTS.md:13 (cites D-040; no substitution/fuzzy clause, no DO-first-3 wording detail) vs DECISIONS.md:276-289 D-045 (current) and D-052(a) L354 (says AGENTS must follow D-045 — not done). Current = D-045. Fix: AGENTS bullet → one-line pointer to D-045.
3. **Schedule.** DECISIONS.md:293-296 D-046 (active) "manual start, no schedule" vs DECISIONS.md:256 D-039 D (daily 09:00 launchd), D-051 (archived, installed), PLAN.md:129-131 (Decided), TASKS.md:121 (CRON-1 In progress). Current = launchd daily prefill (D-051). Fix: amend D-046 decision text.
4. **Substitution mark scope.** DECISIONS.md:279 D-045 cond 3 (`validator=substitution` = tailored free response only) vs :280 cond 4(i) (same mark clears fuzzy `ok~bank` fills). Also PLAN.md:20-22 (tailored only) and config/worker-loop.md:135, 137-148 (7b tailored only). Fix: amend D-045 cond 4 to route (ii) only, or define a separate mark for fuzzy fills (DO question).
5. **Agent may use address?** config/agent-sop.md:58 and :77 ("DO-only rows: mailing address, ZIP") vs D-050 DECISIONS.md:343-345 and AGENTS.md:16-18 (allowed). Current = D-050. Fix agent-sop.
6. **Validator `flag` vs "not a gate".** DECISIONS.md:268 D-044 (`flag` blocks submit) vs :285 D-045 cond 9 (validator not a submit gate). Resolve: `flag` blocks only via cond 2 (proposed row used). Reword D-044 result line.
7. **Status ownership.** DECISIONS.md:155 D-022 (owner sets `submitted` by hand; index row :32 "status set by hand") vs DECISIONS.md:426-428 D-062 (daily Gmail status updates; index "daily"). TASKS.md:162 TRK-1 says schedule "decided after a manual run" (conflicts with D-062 "daily"). Fix: amend D-022 status clause.
8. **Done vs acceptance.** PLAN.md:80 M3 "Done" but PLAN.md:102 M3 acceptance requires reviewer marks; TASKS.md:160 VAL-2 Ready (P2, M3 work). Fix: M3 → In progress (or VAL-2 counted as M3 blocker).
9. **Commands.** AGENTS.md:5-9 "three commands" (discover, inspect, open); PLAN.md:40-48 in-scope same; actual CLI also has `search` (SRCH-1a), `run` (D-046), `refill` (D-048). DECISIONS.md:26 D-016 (three commands) predates these. Fix: AGENTS/PLAN list the real commands; D-016 stays as history.
10. **Date/time format.** DECISIONS.md:5 "Dates UTC YYYY-MM-DD; n/a" and index dates vs ~/.config/opencode/AGENTS.md "UTC timestamps to the second (YYYY-MM-DDTHH:MM:SSZ)". Fix: DO decides (exception recorded in DECISIONS, or switch).
11. **Stale operator docs.** config/agent-sop.md:58 and :77 (see 5). config/worker-loop.md:5 "Rules: D-040" and D-041 "validator"; README.md:168 "Submit gate (D-040) is not implemented" (ok but cites folded ID).
12. **Stale task statuses.**
   - TASKS.md:161 SKIP-1 Ready (P1) but depends on "DO go-ahead"; D-063 (DECISIONS.md:436-437) "awaits DO go-ahead" → should be Blocked.
   - TASKS.md:143 SUB-2 "In progress" but Next = "at first real submit trigger" → Blocked.
   - TASKS.md:162 TRK-1 Ready but depends on SUB-2 (partial) → Blocked.
   - TASKS.md:121 CRON-1 Next "read the 2026-11-10 17:00Z run result" — no result recorded; stale.
   - TASKS.md:152 SUB-1 Blocked; acceptance text duplicates D-045 (long).
13. **Stale decision text.** DECISIONS.md:162 D-023 "Cap values and denylist contents await DO input" (decided D-033/D-060). DECISIONS.md:115 D-034 "M3 In progress" (now Done). Event records; annotate, don't rewrite.
14. **Tests count.** TASKS.md:25 "192 tests", :30 "263 tests", PLAN.md:88 and many "92 pass". Stale numbers; drop.

## 2. True essentials (live rules, ≤40; tag = decision ID)

Submit / boundary
1. Never click submit, never call application POST, until submit built+tested (SUB-1). D-017, D-045 cond 10, D-052a
2. Submit only if ALL D-045 conditions pass; any miss = no submit (fail closed). D-045
3. Gate: every answer from bank (`answers.md` exact/alias key) or DO-confirmed `unknowns` rows; no agent-generated answer. D-045 cond 1-2
4. Fuzzy bank fill (`ok~bank`) not bank until reviewer mark or DO exact key. D-045 cond 4
5. Tailored free response is bank only if reviewer marks `validator=substitution`; unmarked = generated. D-045 cond 3
6. Gate also: required-empty 0, no required `missing`, fit+denylist pass. D-045 cond 5-6
7. Cap 5 submits per run; first 3 tool submits need DO approval before click. D-045 cond 7
8. DO manual submits do not count toward first-3. D-059
9. Validator (sonnet-5-5) is quality pass, not a gate; result `accept|revise|flag` in note. D-044, D-045 cond 9
10. After each submit: report bank vs agent answers; record `runs.md` + `applications.md` `submitted`. D-045 cond 8
11. Cron/scheduled run may NOT submit until DO decides (open question). PLAN.md:116-124, D-023

Fit / discovery / denylist
12. Greenhouse-only; hosted-board URL `/{board}/jobs/{id}`; `my.greenhouse.io` normalized. D-002, D-005, D-019(4)
13. Fit = `config/criteria.yaml` + `context_rules.yaml`; fail closed on unknown active filters. D-009
14. Role gate: title must contain an `allowed_role_terms` entry and no `reject_role_terms`. D-029, D-032
15. Location decided by fit (`allowed_locations`, `hybrid_allowed_locations`); search keeps server radius, drops client city check. D-031
16. Denylist `config/denylist.md`: fuzzy >=85, short names exact/similar only; aliases explicit. D-060
17. Missing company name = refused (`company_missing`). D-060
18. Plain `discover` lists denylisted boards; `discover --filter` and `open` refuse. D-038
19. Skip tracker `submitted|skipped|rejected` jobs in discover/run (SKIP-1; pending DO go-ahead). D-063

Caps / run
20. Caps in `config/guardrails.yaml`: max_read 50, max_prefill 5, max_pages 8; CLI overrides per run. D-033, D-048(b)
21. `open` refuses >max_prefill URLs per call. D-033

Fill / browser
22. `open` prefills fixed whitelist only (name, email, phone, location, links, resume PDF), reads back, never submits. D-017
23. `run`: headed detached window, exits without Enter; tool never closes it; windows stay open until DO says close. D-046, D-053
24. `refill` fills empty fields only in the open window; typed values kept; never submits. D-048(a)
25. Education controls: "Software Engineering" first; "Computer Science" only if no exact option; exact match only. D-008, D-061
26. Employment history: Amazon only (Amazon/AWS = Yes; other named company = No). D-049
27. Optional identity fields: fill decline row if bank has one, else blank and report. D-061
28. Free response: match `### Q:` header in `config/short_form_answers.md`, tailor, never overwrite source. D-028, D-047
29. Unknown questions: agent always proposes (guess ok), logs `proposed` to `data/unknowns.md`, not reused until `confirmed`. D-027

Answers / data
30. Reusable facts in ignored `config/applicant.yaml`; per-job answers in ignored `data/`; bank = ignored `config/answers.md`. D-007, D-012, D-027
31. Street address + ZIP may be used and sent to LLM; filled from profile on exact labels. D-050
32. PII never sent or logged: SSN/gov IDs, card/bank, passwords, lat/long. D-019(3), D-050(d)
33. Resume text to validator: drop email/phone/URL lines; keep street lines. D-044, D-050(c)
34. Promotion: DO sets `confirmed`; consolidation worker moves rows (D-036); DO edits only `answer`/`status`. D-036, D-047
35. Tracker `data/applications.md`: one row per URL; statuses prefilled/submitted/skipped/rejected (set by DO; see conflict 7). D-022, D-061

Gmail / email
36. Gmail via `one`: security code only for submit step (Greenhouse sender+subject, newest, never stored). D-062(1)
37. Status emails: read-only use, narrow filter, tracker status + date only. D-062(2), D-052b

Schedule
38. launchd daily 09:00 prefill-only; summary line to `data/runs.md`. D-039 D, D-051

Process / state
39. Tests low priority; no new tests unless asked; no database; markdown/CSV storage. D-019(1,2)
40. Delete only DO-approved file lists; keep rollback copy; no commit/push without DO instruction. D-018, global AGENTS

## 3. Domain grouping proposal

Target layout (root stays README/AGENTS/PLAN/TASKS/DECISIONS):
- `AGENTS.md` (~20 ln): purpose, the 6 hard rules as pointers (submit→D-045, PII→docs/policy.md, storage, tests, root hygiene, commit rule), canonical file list.
- `PLAN.md` (~75 ln): objective, milestone table, in/out scope, acceptance, stop, open questions. Drop M1-M5 prose duplicates of decisions.
- `TASKS.md` (~70 ln): In progress / Blocked / Ready only + Done pointer. Done tables → `artifacts/archive/tasks-done.md`.
- `DECISIONS.md`: index + active blocks (unchanged content, fixed text). Canonical for all rules. Keep.
- `docs/policy.md` (new, ~55 ln): single rule sheet, each bullet with D-ID: submit gate, PII, answer sources, fit/denylist, caps, schedule. Source of truth remains DECISIONS.md; docs/policy.md is the summary. Alternatively skip docs/ and rely on DECISIONS + AGENTS essentials.
- `config/worker-loop.md`, `config/agent-sop.md`: keep as runbooks (tracked). Delete duplicated rule prose (see §4).
- `config/denylist.md`, `config/guardrails.yaml`, `config/criteria.yaml`: keep; add one-line header pointing to D-ID.

Domains:
- Submit gate / never-submit: D-017, D-045, D-044, D-052a, D-059, D-062(1) → DECISIONS; summary docs/policy.md.
- Answer bank / sources / free response: D-007, D-012, D-027, D-028, D-036, D-047, D-048(c,d), D-056, D-061(school/EEO) → runbook config/worker-loop.md §5-8; DECISIONS.
- Fit / discovery / denylist: D-002, D-005, D-009, D-029, D-031, D-032, D-038, D-060, D-063 → DECISIONS; denylist rules live in config/denylist.md header.
- Fill / browser: D-017 whitelist, D-046, D-048(a), D-053, D-061 (YOE, EEO), D-049 → config/worker-loop.md; README run section.
- PII: D-007, D-019(3), D-044 sanitizer, D-050 → docs/policy.md.
- Scheduling / tracking: D-022, D-039 D, D-046, D-051, D-062, D-063 → PLAN M5 + DECISIONS.
- Process / state: D-016, D-018, D-019(1,2,5), D-023, D-034, D-036, D-039 coordinator rule (Lavish) → AGENTS.md (short) + DECISIONS.

DECISIONS.md keeps: every decision ID with rationale and revisit; index rows; amendments.

## 4. Redundancies to delete / shrink

- AGENTS.md:13 (5 ln): replace with 2-ln pointer to D-045. -3.
- PLAN.md:7-34 M3 + submit paragraph (~28 ln) duplicates D-027/D-028/D-045. Shrink to 6 ln. -20.
- PLAN.md:49-55 in-scope answer bank bullets duplicate D-021/D-028. -5.
- PLAN.md:85-88 live-run paragraph (stale 2026-11-08 data). Delete. -4.
- PLAN.md:116-131 open questions carry D-040/D-042 detail. Shrink to 3 bullets. -8.
- TASKS.md:16-43, 57-63, 84-92, 106-111, 133-135, 166-173 Done tables (~50 rows). Move to `artifacts/archive/tasks-done.md`. -75.
- TASKS.md:152 SUB-1 acceptance = D-045 copy. Replace with "see D-045". -4.
- TASKS.md:175 "Dropped with the pivot" line. Delete. -1.
- TASKS.md:5-8 "Old task list (52 rows) superseded". Delete. -2.
- config/worker-loop.md:135 submit gate restatement of D-045. Replace with pointer. -? (check ~6).
- config/agent-sop.md:9, :11 restate AGENTS PII/never-submit. Pointer. -2.
- README.md:168, :197 gate/validator restatements; fix IDs. ~-2.
- DECISIONS.md blocks: D-045/D-059/D-058 long context restatements; archived index rows 25 keep (index one row per ID rule). Small saving only, ~-30 total by trimming D-045 tradeoffs, D-046 tradeoffs, D-048 context.

Stale task rows: SKIP-1 (Ready→Blocked), SUB-2 (In progress→Blocked), TRK-1 (Ready→Blocked), CRON-1 (stale Next), VAL-2 (under M3), L6 (line counts stale: 2,388 vs 2,714 in AUD-1; keep P3 or drop).

Line estimate:
- Root now: AGENTS 31 + PLAN 137 + TASKS 175 + DECISIONS 438 = 781.
- Target: AGENTS ~20, PLAN ~75, TASKS ~70, DECISIONS ~400 (after trims) = ~565. Saving ~215 root lines.
- Moved (not deleted): TASKS Done → archive ~55 ln.
- New docs/policy.md ~55 ln (net root+docs ≈ -160 ln).

## 5. Migration plan (ordered)

1. DO answers §6 questions (approval needed for every edit below).
2. Restore history: regenerate the 25 folded blocks in `artifacts/archive/decisions-history.md` from `git show HEAD:DECISIONS.md` verbatim (keep disposition lines); fix header L3. Check: word-diff vs HEAD = 0 diffs. Also locate any 1428-ln pre-restructure copy.
3. Amend DECISIONS (new dated amendment blocks, DO-approved): D-046 schedule; D-045 cond 4 vs 3 scope; D-044 `flag` wording; D-022 status clause; D-023 stale text; timestamp format exception or switch.
4. Rewrite AGENTS.md (≈20 ln): pointer to D-045; real command list (discover, search, inspect, open, run, refill); point to docs/policy.md.
5. Fix stale cites: PLAN.md 21,22,28,30,50,62,119,121,130; TASKS.md 37,41,88,143,152,153,160,171,173; README 168,197; config/agent-sop.md 5,58,77; config/worker-loop.md 5,135.
6. TASKS: re-status SKIP-1, SUB-2, TRK-1 → Blocked; CRON-1 Next refresh (read latest run); M3 → In progress until VAL-2 done (or VAL-2 moved under M3); move Done tables to `artifacts/archive/tasks-done.md` with disposition line. Keep order In progress, Blocked, Ready, Done.
7. PLAN: shrink per §4; drop stale live-run and test counts; update "Last updated".
8. Create `docs/policy.md` (DO approval; one bullet per essential with D-ID); AGENTS.md links it. Optional if DO prefers DECISIONS only.
9. Add one-line header to config/denylist.md, guardrails.yaml pointing to D-033/D-060.
10. Validate: index-vs-block script (63/38/25), `grep -n 'D-0\(01\|03\|10\|11\|13\|14\|20\|21\|24\|25\|30\|35\|37\|40\|41\|42\|55\|57\|58\)\b'` returns only history/DECISIONS historical lines; line counts; `pytest -q` untouched (no code change).
11. Commit only on explicit DO instruction. No force, no stash of current uncommitted DECISIONS/TASKS edits without approval.

## 6. Questions for Decision Owner

- Q1: Rebuild the 25 folded blocks verbatim from HEAD (approve)? Any pre-restructure 1428-ln copy existing?
- Q2: Scheduler: keep launchd daily 09:00 prefill-only as live (D-039 D/D-051), and amend D-046 to match?
- Q3: Substitution mark: keep it for tailored free response only (fuzzy fills need DO exact key), or add a separate fuzzy-fill mark?
- Q4: Timestamps: keep date-only (project exception) or move to second-precision per global rule?
- Q5: SKIP-1: approve key (job id) and scope (discover, run, open) so it can go Ready?
- Q6: Approve docs/policy.md (new) and tasks-done archive; or keep rules only in DECISIONS + AGENTS?
- Q7: D-022 vs D-062: status updates by Gmail automated, or by hand only?
- Q8: Does the cron run ever submit (open, D-023/PLAN)? Keep "no" until decided.

Disposition: this artifact is active (unresolved). Nothing promoted yet; no archive move needed.
