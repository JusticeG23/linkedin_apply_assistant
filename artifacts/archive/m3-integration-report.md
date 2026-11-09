Disposition: corrections promoted to `config/worker-loop.md`; AGT-1 outcome in TASKS.md Done. No further promotion.

# M3 integration report: worker loop on two live jobs

Date: 2026-11-08. Runbook: `artifacts/worker-loop-runbook.md`. Rules: D-027, D-028.
Never submitted; no application POST. `open --headless` only. Answer values are
in `data/unknowns.md` (not repeated here).

## Per-job results

| Job | Resume | Runs (reruns) | Required-empty before → after | Unanswered before → after | Proposed rows | Filled by proposal | Low-confidence (key / label) | Unresolved |
|---|---|---|---|---|---|---|---|---|
| Sony Interactive, Senior Software Engineer (`sonyinteractiveentertainmentglobal/jobs/6226474004`) | backend_engineer | 4 (3 reruns; budget 2, **over by 1**) | 16 → 2 | 19 → 2 | 18 | 17 | 9: "Have you ever worked for a Sony company previously?"; "Will you need relocation assistance…?"; "Are you related to… SIE…?"; "If yes, please state…" (text); Gender Identity; personal pronouns; Sexual Orientation; protected veteran; disability | 1 required no-label checkbox (GDPR demographic consent): key blank, tool cannot match it, answer stored but unused. 1 `Gender` (bank key `gender`): bank answer not in page options, `mismatch` |
| Verkada, Software Engineer - Computer Vision (`verkada/jobs/5283644007`) | backend_engineer | 2 (1 rerun) | 5 → 0 | 5 → 0 | 5 | 5 | 2: CV/ML experience (≥1 yr); Python + ML framework | none |

Totals: 23 proposed rows written. Readback `ok` for all proposal fills.
`ok~` (fuzzy dropdown match): none. `missing`: none. `mismatch`: 1 (Sony `gender`).

Free response (class B): no `### Q:` header in `config/short_form_answers.md`
matched either job's questions. Only one conditional text field (Sony, "if
yes, please state…") was proposed as a fresh short answer, low confidence,
basis "no short_form match". No tailoring was exercised.

Cross-job reuse: no `confirmed` rows exist, and `proposed` rows are only read for
their own job (`_known_answers`). Verkada proposals cannot reach Sony. No cross-key test run.

## Verification

- Every proposed row has a `high`, `med`, or `low` prefix in the note.
- Note separator is ` - `; ` | ` breaks the table parser (escaped `\|` read as a
  broken cell). Fixed in the rows written.
- Pre-run backup of `data/unknowns.md` kept outside the repo (private tmp).
- `data/unknowns.md` rows are now in the 11-column AGT-3 format (CLI migrated the old file).

## Reruns used

- Sony: 3 reruns (runs 2, 3, 4). Budget is 2. Run 4 was my error: I reran
  after a gdpr-row fix that could not work. No extra side effects beyond
  another `data/applications.md` row update (same URL, updated in place).
- Verkada: 1 rerun (run 2). Also ran `inspect` on Verkada once by mistake,
  which refreshed its unknowns rows (no answer loss; rows kept).

## Runbook corrections needed

1. Budget wording: "3 runs total" is ambiguous. Say "1 first run + at most 2 reruns"
   and state the stop rule before any extra run.
2. Title/company: `open` prints them on the `job:` line. The runbook's
   "search table or board API" step is unnecessary for the loop.
3. Bank answer mismatch: `config/answers.md` `gender` bank value is not
   an option on Sony's `Gender` control (its options are Female, Male, and a
   decline option). The worker cannot fix it: bank outranks proposals in
   `_known_answers`. Needs a coordinator decision: edit the bank row, or let
   proposals override the bank for `mismatch` keys.
4. No-label checkbox (GDPR consent): key is blank, so no proposal can match. Add
   to the runbook's unsupported list. Report as unresolved; do not write a row
   that cannot be applied.
5. Page-only EEO questions use numeric ids as keys. Bank keys (`race`,
   `veteranstatus`, `are you hispanic/latino`) match only some controls, so the
   worker must propose on the rest. This works; document it.
6. Note separator: runbook should say to avoid `|` inside the note column.
7. Free response was not exercised; the short-form file has no header for these
   jobs. Keep AGT-4 as untested until a matching job is run.

## Blockers

- None that stopped the run. Open item: the Sony `gender` mismatch and the
  no-label GDPR checkbox both need coordinator decisions (see corrections 3-4).
  Sony is left with 2 required-empty fields for the human reviewer.
