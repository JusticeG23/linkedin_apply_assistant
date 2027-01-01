# Memory audit: config + procedure docs (read-only)

Date: 2026-11-13. Scope: README.md, config/{agent-sop,worker-loop,role_families,context_rules,criteria,guardrails,denylist,seeds,short_form_answers}, config/answers.md (structure only, no values), artifacts/*.md (active), D-0 refs in src/ and tests/. DECISIONS.md read for IDs/status only. No edits outside this file. No values from applicant.yaml or answers.md reproduced.

Cite format: `file:line`. "Stale ID" = cites archived/folded decision.

## 1. Conflicts / stale

Severity high:
- C1 PII/address rule contradicts D-050 and D-047. `config/agent-sop.md:58` keeps "mailing address, ZIP" rows for DO; also `agent-sop.md:77` ("Remaining DO-only rows (PII, dates, mailing address, ZIP)"). D-050(a,b) lets agents fill street/ZIP; D-047 says queue goes to 0. `worker-loop.md:162` says empty to header (no keep-list).
- C2 Who edits state files. `agent-sop.md:14` says "Agents never edit DECISIONS/PLAN/TASKS" and in the same bullet "W edits them (section 4)"; section 4 does not. `agent-sop.md:86` has C drafts decision entries. AGENTS.md: Coordinator owns PLAN/TASKS/DECISIONS; workers do not.
- C3 Lavish page author. `agent-sop.md:3,40` (W builds) vs `worker-loop.md:155` (Coordinator builds; D-047 says Coordinator).
- C4 DO edit flow. `README.md:190-191` and D-027 item 4 (DO edits row, sets `confirmed`) vs D-047 + `worker-loop.md:156` (DO never edits state files; Lavish page).
- C5 Window gone. `README.md:32` ("run again or open URL") vs `agent-sop.md:68` (do not relaunch without DO approval).
- C6 LLM/privacy. `README.md:203` "Profile stays local; no LLM calls" vs D-050(a), D-019, AGENTS.md PII bullet, `worker-loop.md:97` (LLM validator), `worker-loop.md:17-18` (agent sees profile facts).
- C7 Submit-gate text cites archived IDs. `worker-loop.md:135` "Submit gate (D-040 ...)" and "other D-040 conditions"; D-040 folded into D-045 (conditions 5-7 there). `worker-loop.md:93` says fuzzy fill clears "by DO"; D-045 item 4 clears via reviewer `validator=substitution` or DO exact key.
- C8 Radio/select. `README.md:160` "not supported" vs `worker-loop.md:51` "Write proposed only if options exist".
- C9 Resolved open question still open. `worker-loop.md:89` "confirm lat/long exclusion" = D-050(d), already decided.
- C10 Dangling cross-ref. `agent-sop.md:36` "go to step 5" (step 5 is itself).

Severity medium:
- C11 Two entry paths, undeclared: `agent-sop.md:18` (`run --family`) vs `worker-loop.md:11` (`open --headless` per URL). README.md:43 points to both.
- C12 Example drift: `README.md:72-73` shows `| data_platform | Data Platform |`; real row `config/role_families.md:12` is "Data Platform Engineer".
- C13 Bank answer vs fit config: `config/answers.md` row 49 (python + TF/PyTorch experience = Yes) vs `config/criteria.yaml:62-64` `hard_gap_terms` (tensorflow, pytorch). Intent check (value not reproduced).
- C14 Short-form duplicate header: `config/short_form_answers.md:59` and `:67` both "What makes you the ideal candidate..." with different answers; worker match-by-meaning is ambiguous.
- C15 Header level: `short_form_answers.md:55,67` use `####` (others `###`).
- C16 Code default drift (no ID): `src/.../fit.py:23` `target_min_base` default 200000 vs `criteria.yaml:1` 165000.
- C17 `config/denylist.md:3` "never discovered (`discover --filter`)" vs D-038 (plain `discover` lists denylisted boards).
- C18 `.gitignore` lists `config/short_answers.yaml` (no such file). `criteria.yaml` is excluded only via `.git/info/exclude`, not `.gitignore`; README.md:15 calls it fit rules, not private.
- C19 `answers.md` row 4 key truncated (`o-1` missing `)`); rows 62-63 are long prose (free-response in the basic bank).
- C20 Duplicate or alias keys in answers.md (structure only): authorization (L3, L13, L32, L51, L55, L101); sponsorship (L4, L14, L27, L33, L99); "linkedin profile" (L5) vs "linkedin profile url" (L38); "how did you hear" (L18, L30, L100); race (L7, L44, L76); veteran (L6, L45); hispanic (L10, L43); website (L9, L39, L53); everpure vs pure (L12/L23, L15/L24); legal name native (L72, L102).

## 2. Duplicated / obsolete (merge or delete)

Duplicates:
- Review and promote: `agent-sop.md:38-61` (sec 3-4) ~= `worker-loop.md:150-162` (sec 8). Same steps, owners differ. Keep one.
- Refill: `README.md:32`, `agent-sop.md:62-71`, `worker-loop.md:161`, D-048. Keep one.
- Report format: `agent-sop.md:73-80` ~= `worker-loop.md:56-66`.
- Propose/basic/free-response rules: `agent-sop.md:26-36` ~= `worker-loop.md:9-54` ~= `README.md:157-170`.
- Consolidation / backup + count check: `worker-loop.md:77-87` ~= `agent-sop.md:53-60` ~= `worker-loop.md:161`.
- Never-submit / PII / caps: AGENTS.md; `README.md:201-202`; `agent-sop.md:9-12`; `worker-loop.md:70-74`; `README.md:110-126`; `guardrails.yaml:2-7`. Keep AGENTS for rules; caps in guardrails.yaml comments plus one README table.
- Fill priority / statuses / consolidation: `README.md:173-195` ~= `worker-loop.md:22, 77-87`.
- Denylist: `README.md:153-155` ~= `denylist.md:3-6`. Role families: `README.md:140-142` ~= `role_families.md:3-7`. Search location: `README.md:128-131` ~= `README.md:144-151`.
- `open` usage: `README.md:36-41`, `:93-101`, `:104-108`, `:150-170`.
- Validator model string: `README.md:197`, `worker-loop.md:95`, `:141`.

Obsolete / delete candidates:
- `config/agent-sop.md`: fold into runbooks (circular pointer with `worker-loop.md:3`). Ask DO.
- `artifacts/archive/worker-loop-runbook.md`: superseded copy (runbook moved to config per D-061). Ask DO before delete.
- `config/denylist.md:8` HTML audit comment: history; move to archive or D-060.
- `config/seeds.md:9-11` run-history notes (RUN-1, L4): trim to URL + one-line note.
- `.gitignore` `config/short_answers.yaml`: stale entry.
- `README.md:43` "Gaps via agent" section overlaps worker-loop §1; keep one pointer.

## 3. Proposed layout (operational docs)

Keep root = README, AGENTS, PLAN, TASKS, DECISIONS. Keep config/ = data only.

- `docs/runbooks/prefill.md`: run/open/refill cycle, stop rules, window handling. Sources: README "Running it yourself", Option B, Guardrails window text; agent-sop §1, §5; worker-loop §1, §4.
- `docs/runbooks/answer-bank.md`: answer sources, fill priority, status meanings, propose rules (class A/B), review/promote, consolidation. Sources: README "Unknown answers", agent-sop §2-4, worker-loop §2, §3, §6, §8.
- `docs/runbooks/validator.md`: validator brief, sanitizer, recording, substitution review (7b), submit-gate statement. Sources: worker-loop §7, §7b; README:197.
- `docs/runbooks/discovery.md`: discover/search/run commands, role families, seeds, denylist, search location. Sources: README "Commands", search location, role families, seeds.md header.
- `README.md`: purpose, setup, quick start (one command), links to runbooks. Target ~70 lines (now 218).
- `config/` data only: criteria, context_rules, guardrails (with cap comments), role_families, denylist, seeds, answers, short_form_answers.
- AGENTS.md: add one pointer line to `docs/runbooks/` (needs DO instruction).

## 4. Active artifacts disposition

- `artifacts/config-history-audit.md`: keep active. Finding (committed personal-profile-like values in git history for criteria/searches/applicant.example) needs DO decision: accept or rewrite history. Promote outcome to DECISIONS once decided. Delete-ask not needed. Note: `config/searches.yaml` no longer exists.
- `artifacts/feedback-2026-11-12.md` (untracked): BitGo YOE root cause, fixed by D-061. Archive after one-line disposition ("resolved by D-061"). No promotion needed.
- `artifacts/sub-2-email-code.md` (tracked): SUB-2 PARTIAL; relevant only when submit is built. Cites archived D-040, D-042, D-026. Contains a live connection key identifier: delete-ask or redact. Keep active until SUB-2 decision.
- `artifacts/unknowns-review-data.md`, `-2.md`, `-3.md` (untracked): review queues for DO answers, applied by D-047, D-049, D-056. Archive after confirming `data/unknowns.md` has no residual rows for these jobs. Disposition: "applied via D-047/D-049/D-056". Contain proposed answer text: keep out of Git (agent-sop §8).

## 5. Source comments citing stale decision IDs

- `src/greenhouse_apply_assistant/search.py:1` cites D-030 (archived, folded into D-031). Use D-031.
- `src/greenhouse_apply_assistant/answers.py:151` cites D-020 (archived, folded into D-027) and D-045. Use D-027/D-045.
- No stale IDs in `tests/`.
- Not stale (checked): fit.py:99, :261 (D-029, active; D-032 extends); fill.py:538 (D-019); answers.py:322, :332, :370; cli.py:80, :322, :375, :379.

## Estimated savings

- Procedure docs in scope: 471 lines (README 218 + agent-sop 90 + worker-loop 163). Target ~300 after merge/move (about -170). Dedup alone about -80.
- answers.md: -15 to -25 rows if DO approves dedupe/one-off removal (C20, company one-offs).
- short_form_answers.md: about -15 lines if the three "Why Applied Intuition?" headers and duplicate "ideal candidate" are merged (DO decision).
- Total: about -200 lines, mostly procedure docs.

## Questions for Decision Owner

1. Approve `docs/runbooks/` layout and deletion of `config/agent-sop.md` (after merge)?
2. Confirm D-050 supersedes the "mailing address / ZIP = DO-only" rule (C1), so agent-sop §4.3, §5.6, §6 change?
3. Confirm DO never edits `unknowns.md` (D-047), so README 190-191 change to the Lavish flow?
4. Which "What makes you the ideal candidate" answer wins (C14)? Merge the three Applied Intuition headers into one template?
5. answers.md row 49: is "Yes" to TF/PyTorch intended, given criteria hard-gap terms (C13)?
6. Approve removing one-off company rows and duplicate keys from answers.md (C20)?
7. Git history (config-history-audit): accept or rewrite?
8. Delete or redact `artifacts/sub-2-email-code.md` (connection key)? Delete `artifacts/archive/worker-loop-runbook.md`?
9. Approve archiving the four review/feedback artifacts (section 4)?
