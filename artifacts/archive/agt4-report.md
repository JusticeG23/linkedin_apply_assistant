Disposition: corrections promoted to `config/worker-loop.md`; AGT-4 outcome in TASKS.md Done. No further promotion.

# AGT-4 report: free-response tailoring, two live jobs

Date: 2026-11-09 (UTC). Runbook: `artifacts/worker-loop-runbook.md`. Rules: D-027, D-028, D-036.
`open --headless` only; never submitted; no application POST. Answer text is in
`data/unknowns.md` (not repeated here).

## Jobs

| Job | Title / company (from `open` job line) | Class B question | Header matched | Result |
|---|---|---|---|---|
| Figma `figma/jobs/5552549004` (`job-boards.greenhouse.io`) | Software Engineer - Distributed Systems / Figma | "Why do you want to join Figma?" (textarea, required) | Yes: `### Q: Why Applied Intuition? - Remote Assistance / Backend Infrastructure` (header text OK, body not repeated) | Tailored to Figma and the role; required-empty 5 → 0 |
| Everpure (Pure Storage) `purestorage/jobs/8306078` | Technical Services Engineer, Portworx / Everpure | Five required textareas: Enterprise Technical Support years, Kubernetes, cloud (GCP/Azure/AWS), Linux (input), California location / Santa Clara onsite | No header matched any of the five | Fresh low-confidence proposals; required-empty 5 → 0 |

Header match was semantic only. The header title names Applied Intuition, so the
company name was swapped to Figma in the tailored text.

## Results

| Metric | Before | After |
|---|---|---|
| Figma `required-empty` | 5 (run 1) | 0 |
| Figma `unanswered` rows | 11 (run 1) | 4 (optional: pronouns, primary expertise, distributed-systems areas, languages; no profile fact and no decline option, left blank on purpose) |
| Purestorage `required-empty` | 5 (run 1) | 0 |
| Purestorage `unanswered` rows | 5 (run 1) | 0 |
| `data/unknowns.md` rows (all jobs) | 23 (all `proposed`) | 41 rows: 36 `proposed` (12 new from this run, 24 other) and 5 `unanswered` (4 Figma, 1 Sony) |

Other-job drift: one extra `proposed` row and one `unanswered` row (Sony, `checkbox:gdpr_retention_consent_given`)
appeared during this session. Not written by this worker; origin is outside this run.

Tailored / fresh text lengths (characters, report only):
- Figma "Why" textarea: 590 (mentions "Figma": yes; mentions "Software Engineer - Distributed Systems": yes).
- Figma "Additional Information" textarea: 121 (fresh, low).
- Purestorage textareas: 199, 166, 108, 92 (fresh, low / med). Linux years is a text input: 1.

Readback: rerun `open` on Figma → why / additional information / other website / location / authorization / Figma-prior / years all `ok`; `required-empty: 0`. Purestorage rerun → all five `ok`; `required-empty: 0`.

Source file `config/short_form_answers.md`: sha256 `c63c9794…6118a3` before and after (unchanged).

## Proposals written (confidence / basis, no answer text)

Figma:
- other website: med, fact `answers.md website`
- why do you want to join figma: med, short_form `Why Applied Intuition? - Remote Assistance / Backend Infrastructure`, tailored
- additional information: low, no short_form match
- from where do you intend to work: med, fact `applicant.yaml city`
- authorized to work (country applied): high, fact `work_authorized_us`
- ever worked for Figma: low, guess (employers list: Amazon only)
- years in this role: low, guess (graduated 2022, Amazon since)

Purestorage:
- Technical Support years: low, no short_form match; resume facts only
- Kubernetes: low, no short_form match; no Kubernetes on resume
- cloud (GCP/Azure/AWS): med, fact infrastructure `resume.md` cloud section
- Linux years: low, guess (not on resume)
- California / Santa Clara onsite: low, fact city; onsite willingness guessed

## Runbook corrections

1. Budget wording: "max 2 reruns" was exceeded on Purestorage: 4 `open` runs
   total (1 first + 3 reruns), because I ran an extra verification `open` after
   the readback run. Same error class as M3 Sony. Runbook should say verification
   runs count against the budget.
2. Header matching: a header whose title names another company is still a
   valid match. Rule: match on question semantics; swap company/title in the
   body; report the header title.
3. Optional multi-selects and pronoun selects with no profile fact and no
   decline option: leave `unanswered` and report. Runbook has no rule for this.
4. Company name differs from URL slug (`purestorage` → "Everpure"). Use the
   `open` job line for company.
5. No code-level issue found: `open` read/write worked; no import errors
   during this run.

## Blockers / open questions

- None blocking AGT-4. Free-response tailoring path works end to end (matched
  header → tailored answer → readback ok).
- Decision needed: rule for optional fields with no profile fact (leave blank
  vs guess), and whether verification reruns count toward the budget.

## Files

- Changed: `data/unknowns.md` (rows edited in place for the two job URLs only),
  `artifacts/agt4-report.md` (new).
- CLI-written (expected): `data/applications.md` (one row per `open`, from the
  CLI, not the worker).
- Outside repo: before-snapshot copy of `data/unknowns.md` in the
  private temp directory (`unknowns.agt4-before.md`), plus a scan helper.
