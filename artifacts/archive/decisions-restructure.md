# DECISIONS.md restructure proposal (worker, 2026-11-12)

Disposition (2026-11-12): Layout B applied to DECISIONS.md (DO-approved; blocks kept for all 53 non-archived decisions, not only multi-rule ones); archived entries moved to artifacts/archive/decisions-history.md. Proposal archived.

Scope: read-only review of `DECISIONS.md` (1428 lines, D-001..D-063). Only this file written. No canonical file edited.

## 1. Candidate layouts (prototype: D-059, D-061)

### Layout A — one wide table row per decision

| ID | Date (UTC) | Owner | Status | Decision | Context / rationale | Revisit when |
|---|---|---|---|---|---|---|
| D-059 | 2026-11-10T06:49:30Z | Decision Owner | Active | DO submitted 5 D-058 jobs manually. Tracker 5 rows → `submitted`. Verkada master's/bachelor's key No→Yes (amends D-058 row). SpaceXSI native-name added as exact key (value in gitignored `answers.md`, source `you`). Submit code not started. DO manual submits do not count toward SUB-1 first-3 rule. | Tracker and bank must match what was submitted; native name bank-only. | SUB-1 built, or DO counts manual submits toward first-3 rule |
| D-061 | 2026-11-12T22:30:00Z | Decision Owner | Active (amends D-037) | YOE: `"required"` added to `HEADER_KINDS` (`job_sections.py`); BitGo now fails. School: exact option match only, no `ok~`; unmatched left blank (`mismatch`). EEO: 4 `_ALIASES` map itD gender identity, racial/ethnic, sexual orientation, disability → "I don't wish to answer" rows. xAI skipped by DO. Tracker: 4482772009, 8187581003 `rejected`; 6233298004 `submitted`; 5286971007, 8880855002 `skipped`. | Narrowest fixes for observed misses. | School/EEO fill misfires live; another header variant hides YOE |

Pros: one line per decision; `grep D-059` hits one row; sortable; status column scannable.
Cons: cells hold 40–80 words → very wide lines, unreadable in editors without soft-wrap and GitHub renders tables poorly; multi-part decisions lose numbering; `|` in content breaks cells (e.g. D-044 `validator=accept|revised`); context and decision share one row, so edits touch the whole row.

### Layout B — compact index + slim blocks (recommended)

Index (top of file, one line per decision):

| ID | Date (UTC) | Decision (one line) | Status | Detail |
|---|---|---|---|---|
| D-059 | 2026-11-10T06:49:30Z | DO manual submits logged; tracker/bank corrected; submit code on hold | Active | [↓](#d-059) |
| D-061 | 2026-11-12T22:30:00Z | Fit YOE, school exact-match, EEO decline aliases; 4 tracker statuses | Active; amends D-037 | [↓](#d-061) |

Slim block (only where a rule needs more than one line):

### D-059 — 2026-11-10T06:49:30Z — Owner: Decision Owner
- **Context:** DO submitted all five D-058 jobs himself; tool did not submit. Tracker still `prefilled`.
- **Decision:** `data/applications.md` 5 rows → `submitted`. `config/answers.md`: Verkada master's/bachelor's key No→Yes, source `you` (amends D-058 row only; live label matches key exactly). SpaceXSI "Full Legal Name in Native Language" added as exact key (value in gitignored `answers.md`, source `you`); two `unanswered` rows removed. Submit code not started; no `open`/`refill` for these jobs.
- **Rationale:** Tracker and bank must match what was submitted.
- **Revisit when:** SUB-1 built, or DO wants manual submits counted toward first-3 rule.

### D-061 — 2026-11-12T22:30:00Z — Owner: Decision Owner
- **Context:** BitGo 8880855002 (6+ YOE) passed fit; itD 4482772009 school filled wrong; itD demographic questions unfilled.
- **Decision:** (1) `"required"` in `HEADER_KINDS` (`job_sections.py`) → bold Required sections feed `max_required_yoe`; BitGo fails; 31 tracked jobs checked. (2) Education controls (school, university, degree, discipline): exact option only, no `ok~` readback; unmatched left unanswered (`mismatch`); untested live. (3) EEO: 4 `_ALIASES` map itD gender identity, racial/ethnic, sexual orientation, disability → "I don't wish to answer" (amends D-037 reading: decline rows are filled). No new bank values. (4) xAI 5286971007 skipped by DO; 5+ YOE rule unchanged. (5) Tracker: 4482772009, 8187581003 `rejected`; 6233298004 `submitted`; 5286971007, 8880855002 `skipped`.
- **Rationale:** Narrowest fixes for observed misses.
- **Revisit when:** School or EEO fill misfires live; another header variant hides a YOE requirement.

Pros: index scannable (status, supersession visible); blocks keep multi-part rules readable and diffable; grep `^### D-059` and index both work; no `|` in prose.
Cons: two places to keep in sync (index one-liner vs block); index needs discipline when a decision is amended.

### Layout C — topic-grouped index + single-heading blocks (alternative)

Group by area instead of ID order: Submit gate (D-001, D-017, D-040, D-045, D-055, D-057, D-059), Answers and bank (D-020, D-021, D-027, D-028, D-036, D-047, D-048, D-049, D-056, D-058), Fit and search (D-009, D-029–D-035, D-038, D-061), Data/PII (D-003, D-007, D-019, D-050, D-054, D-062), Run/tooling (D-016, D-022–D-026, D-046, D-051–D-053, D-063). Each decision then uses the fixed single-line heading `### D-059 · 2026-11-10T06:49:30Z · Owner: Decision Owner · Active` with three labelled bullets (Context folded into Rationale; Decision; Revisit).

Pros: finds rules by topic (e.g. "all submit-gate rules" in one place); superseded rules cluster visibly.
Cons: ID order lost (grep by ID still works); topic grouping is a judgement call and decisions span areas (D-040 fits two); more rework to create now; harder to append.

### Recommendation: Layout B
Index table for scanning and status, slim blocks for decisions with more than one rule. Table-only for trivial one-rule decisions. Avoid long table cells (A) and avoid topic grouping (C) until the decision count justifies it. Keep `Owner:` in each block; date as `YYYY-MM-DDTHH:MM:SSZ`.

## 2. Whole-file scan

Counts (grep/awk):
- Decisions: 63 (D-001..D-063). Lines: 1428. Average: 22.6 lines per decision (including blank separators).
- Decisions with exact UTC timestamp: 52. Non-compliant: 11 with no timestamp (D-001..D-011, only `Metadata normalized` 2026-09-29T20:30:35Z); 2 `approx.` (D-019, D-021).
- Boilerplate `Metadata normalized` lines: 12 (about 24 lines, removable with history move).
- Owner line present in all 63.

Status pointers (explicit, from grep `Status:|Supersede|supersede|amends|Amends|Superseded`):

Fully superseded (5):
- D-004 ← D-018 (2026-11-05, legacy cleanup)
- D-010 ← D-017 (2026-11-05, blocker policy)
- D-013 ← D-017 (plan revisions)
- D-014 ← D-017 (fit override)
- D-043 ← D-052 (AGENTS never-submit wording; D-043 has no Status line, D-052 says it follows D-045). Implicit.

Partly superseded or amended (18):
- D-001 ← D-027 (form answers; submit boundary unchanged)
- D-003 ← D-019 (LLM sharing relaxed)
- D-020 ← D-027 ("never guess"), D-021 (fuzzy/guess)
- D-024 ← D-033 (jobs-read cap, config)
- D-025 ← D-038 (plain discover not refused); seed list ← D-060
- D-027 ← D-036 (rows move at consolidation)
- D-028 ← D-055 (tailored free response submit eligibility)
- D-030 ← D-031 (location part)
- D-035 ← D-060 (removed names)
- D-037 ← D-061 (EEO decline rows filled; amends)
- D-039 ← D-060 (alias "keep all" for removed names)
- D-040 ← D-045 (gate condition 1, bank-only)
- D-041 ← D-045 (no longer submit gate)
- D-042 ← D-062 (widened to status emails)
- D-044 ← D-045 (submit line), D-050 (street address rule)
- D-045 ← D-055, D-057 (amends)
- D-055 ← D-057 (fuzzy fills)
- D-058 ← D-059 (Verkada row changed)

Stale without pointer (5), candidates to fix or archive:
- D-006: Twitch trial (job decided; finished)
- D-011: "no Markdown resume until short-answer generation" — short-form layer now live (D-048 (d))
- D-015: "no cross-board search" — D-030 search added, not linked
- D-026 (2) email assumption confirmed by D-042; (3) "DO will say when submit allowed" superseded by D-040
- D-051 status line: "last scheduled run failed" (point-in-time, likely stale)

Also stale text: D-050 says AGENTS PII bullet stale — fixed by D-054; the pointer is still in D-050 Revisit. D-025 body still lists old seed names (D-060).

Missing status pointers (amended but no Status line on target): D-037 (by D-061), D-042 (by D-062), D-058 (by D-059), D-043 (by D-052), D-016 (no successor explicit).

Active (no Status pointer and not superseded): about 40 decisions (63 − 5 full − 18 partial).

## 3. Migration plan (proposal, needs DO approval; not executed)

1. Create `artifacts/archive/decisions-history.md`: move full text of the 5 fully superseded decisions (D-004, D-010, D-013, D-014, D-043) plus the "Legacy LinkedIn decisions" block (no ID, retired flow). Add the disposition line required by AGENTS. Keep IDs; history is never deleted.
2. In `DECISIONS.md`, keep the other 58 decisions. Replace each with: index row (layout B) and a slim block only for those with >1 rule (estimate ~25 decisions). One-rule decisions keep index row plus a single-line Decision.
3. For the 18 partial and 5 stale items: keep in place, add `Superseded-by:` / `Amended-by:` lines in the index Status column; resolve stale text (D-006, D-011, D-015, D-026, D-051) with DO approval.
4. Drop the 12 `Metadata normalized` lines. For D-001..D-011, write `Timestamp: not recorded` (cannot be recovered). Convert D-019 and D-021 `approx.` to "not recorded" or keep with a note.
5. Verify: count of IDs before and after equals 63 (or 58 + archive 5); grep `^## D-` and `^### D-` counts; no ID lost.

Estimated result:
- Index: 63 rows + header ≈ 70 lines.
- Blocks: ~25 decisions × ~9 lines ≈ 225 lines.
- Header/intro + legend: ~15 lines.
- Total DECISIONS.md ≈ 300–330 lines (vs 1428; ~78% reduction). Conservative estimate 350–400 if more blocks are kept.
- `artifacts/archive/decisions-history.md`: ~5 decisions + LinkedIn block ≈ 120 lines.

## Questions for Decision Owner

1. Accept Layout B (index + slim blocks), or prefer A (single wide table) or C (topic groups)?
2. Archive only the 5 fully superseded decisions, or also amended ones (archive whole decision, leaving only current rule)?
3. For D-001..D-011 with no recorded timestamp: keep `not recorded`, or accept a single normalization date?
4. Approve fixing stale text (D-006, D-011, D-015, D-025 seed list, D-026, D-051), or leave with pointers only?
