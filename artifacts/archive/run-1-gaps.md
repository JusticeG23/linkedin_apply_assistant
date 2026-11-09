Disposition: RUN-1 outcome in TASKS.md Done; open per-board answers tracked in `data/unknowns.md`. No promotion needed.

# RUN-1 live gap run (2026-11-08)

Method: `discover --filter` (default cap 5) → pick 1 job per board → `inspect` → `open --resume data_platform --headless`. Never submitted. Gap evidence = `open` output lines (`missing`, `required-empty`, `unanswered`) plus `data/unknowns.md` rows (labels/types only).

Boards skipped (no live Greenhouse board; board API `Job board not found`, job URLs redirect to `?error=true`): appliedintuition, replit, onehouse.

## Jobs run

| board | job | URL | required-empty |
| --- | --- | --- | --- |
| verkada | Deputy / Associate General Counsel, Corporate | job-boards.greenhouse.io/verkada/jobs/5165396007 | 1 |
| purestorage (Everpure) | Consulting Field Solutions Architect, Cyber Resilience - SLED West | job-boards.greenhouse.io/purestorage/jobs/8315041 | 2 |
| newrelic | Desktop Support Technician | job-boards.greenhouse.io/newrelic/jobs/5444698008 | 14 |

## Gaps

| board | job | control / question | gap type | suggested fix |
| --- | --- | --- | --- | --- |
| all 3 | any | `race` (EEO "Please identify your race") | `missing` (planned control id `race` not on form; required-empty on verkada, newrelic; not in server HTML) | Match EEO race question by label or its `question_*` id in fill; bank row `race` already exists. FRM-1 / fill.py. |
| verkada | Deputy GC | "Are you willing to work onsite in San Mateo, CA?" | unanswered, optional text | Bank row (Decision Owner fact) or leave blank. |
| verkada | Deputy GC | "Do you have direct, hands-on experience taking a technology company through an IPO process? If so, where?" | unanswered, optional free-response | AGT-4 free-response path (`config/short_form_answers.md`). |
| purestorage | Consulting FSA | "Have you previously worked for Pure Storage?" (select, required) | required-empty; wording mismatch vs bank key `have you previously worked for everpure (formerly pure storage …)` | Add bank alias row for "pure storage" wording (Decision Owner fact). |
| purestorage | Consulting FSA | "Does the deemed export rule affect your employment by Pure?" (select, required) | required-empty; wording mismatch vs bank key `does the deemed export rule affect your employment by everpure` | Same: alias row. |
| newrelic | Desktop Support | `candidate-location` | `missing` (no candidate-location control; form uses `country` + state selects) | Location variant: fill `country` select and `State` select from profile. FRM-1 scope candidate. |
| newrelic | Desktop Support | "Preferred First Name" (text, required) | required-empty; no bank row | Bank row from profile first name (fact). |
| newrelic | Desktop Support | "Current country of residence" (select, required) | required-empty; select id `country` (not in bank) | Bank row `country` or fill by FRM-1 select handling. |
| newrelic | Desktop Support | "State" (select, required) | required-empty; no bank row | Bank row (state fact) or FRM-1 select handling. |
| newrelic | Desktop Support | "Have you ever been employed by New Relic?" (select, required) | required-empty; no bank row | Bank row (Decision Owner answer). |
| newrelic | Desktop Support | "Are you currently working at New Relic?" (select, required) | required-empty; no bank row | Bank row (Decision Owner answer). |
| newrelic | Desktop Support | "Are you now authorized to work for New Relic in the country where this position is located?" (select, required) | required-empty; bank has generic work-auth wording only | Alias row or fuzzy key match. |
| newrelic | Desktop Support | "Do you now or will you in the future require sponsorship … for New Relic …?" (select, required) | required-empty; bank has generic sponsorship wording only | Alias row or fuzzy key match. |
| newrelic | Desktop Support | "I agree to the processing of my personal data … New Relic's Applicant Privacy Policy." (select, required) | required-empty; consent select, no bank row | Bank row (Decision Owner confirm; similar to `personal information policy`). |
| newrelic | Desktop Support | "Do you have 5+ years of experience supporting Mac hardware" (select, required) | required-empty; job-specific, no bank row | Decision Owner answer per job (not a profile fact). |
| newrelic | Desktop Support | "Do you have deep expertise with SaaS applications (…)" (select, required) | required-empty; job-specific | Decision Owner answer per job. |
| newrelic | Desktop Support | "Do you have familiarity with generative copilot platforms (Moveworks)" (select, required) | required-empty; job-specific | Decision Owner answer per job. |
| newrelic | Desktop Support | "Do you live in the Bay area or would you relocate?" (select, required) | required-empty; no bank row | Bank row (Decision Owner fact). |
| newrelic | Desktop Support | "How did you hear about this opportunity?" (select, required) | required-empty; bank has `how did you hear about this job` (wording differs) | Alias row. |

## Gap counts

| type | count |
| --- | --- |
| `missing` (control not found) | 4: race ×3 (verkada, purestorage, newrelic), candidate-location ×1 (newrelic) |
| `required-empty` (required, blank) | 17: verkada 1 (race), purestorage 2 (wording mismatch), newrelic 14 (incl. race) |
| unanswered optional | 2 (verkada, both free-response text) |
| mismatch | 0 |
| unsupported control type | 0 seen (all controls select or text) |

Note: `race` appears as `missing` and as `required-empty`; it is one gap counted in both rows.

Note: radio, native-select, and multi-select were not observed in these three forms. FRM-1 still needs its own test board.

## Unrelated observation

`data/unknowns.md` contained stale Airbnb rows before this run (from an earlier inspect). Each `inspect` rewrites the file, so the file now holds only the last job (Verkada). Not a gap in the tool, but `unknowns.md` is per-run, not cumulative.

## Fixes and re-run (2026-11-08)

Fixes:
- `race` (EEOC question, `race` control): renders only after Hispanic/Latino is answered, so the first bank pass saw no control. `cli._open` now retries bank misses after the live scan. Race fills `ok` on verkada, purestorage, newrelic.
- `candidate-location` on New Relic: form has no such control. `fill.fill_profile` falls back to `Current country of residence` and `State` comboboxes (label match) from profile `country` / `state`. Both `ok`; `candidate-location` stays `missing` by design.
- `data/unknowns.md` is merged across runs by job URL + question key (status column; new rows `unanswered`). `proposed`/`confirmed` reading is still AGT-3.

Required-empty before → after (`open --headless`):

| board | before | after | remaining (labels) |
| --- | --- | --- | --- |
| verkada | 1 | 0 | none |
| purestorage | 2 | 2 | Have you previously worked for Pure Storage? ; Does the deemed export rule affect your employment by Pure? |
| newrelic | 14 | 11 | see Needs answers |

Residual notes: New Relic `Current country of residence` and `State` are filled by the fallback but still listed in `data/unknowns.md` as `unanswered` (bank has no rows for them). Stale pre-merge Twilio rows removed on first merge.

## Needs answers (Decision Owner)

Labels only; add answers to `config/answers.md` by hand. Config not edited by the worker.

- purestorage: "Have you previously worked for Pure Storage?" (wording mismatch vs bank key `have you previously worked for everpure ...`)
- purestorage: "Does the deemed export rule affect your employment by Pure?" (mismatch vs `does the deemed export rule affect your employment by everpure`)
- newrelic: "Preferred First Name"
- newrelic: "Have you ever been employed by New Relic?"
- newrelic: "Are you currently working at New Relic?"
- newrelic: "Are you now authorized to work for New Relic in the country where this position is located?"
- newrelic: "Do you now or will you in the future require sponsorship for or assistance with an employment visa ... for New Relic ...?"
- newrelic: "I agree to the processing of my personal data in accordance with New Relic's Applicant Privacy Policy."
- newrelic: "Do you have 5+ years of experience supporting Mac hardware"
- newrelic: "Do you have deep expertise with SaaS applications (eg. Google Workspace, Okta, Slack, JSM)"
- newrelic: "Do you have familiarity with generative copilot platforms (Moveworks)"
- newrelic: "Do you live in the Bay area or would you relocate?"
- newrelic: "How did you hear about this opportunity?" (bank has `how did you hear about this job`)
- verkada (optional, unanswered): "Are you willing to work onsite in San Mateo, CA?"; "Do you have direct, hands-on experience taking a technology company through an IPO process? ..." (free-response, AGT-4)
