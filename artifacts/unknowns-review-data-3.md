# Unknowns review data 3 (loop iteration 2, for DO answers)

Why populated: review of the queue rows for the 10 jobs prefilled in this run (2026-11-10 05:12Z, `run --family data_platform --limit 10`, exit 0). Rows stay `unanswered` in `data/unknowns.md`; nothing promoted. Never submitted. No form clicks. Chrome windows left open.
Scope: 10 queued rows (L7-L16). `L#` = line number in `data/unknowns.md` (line 1 = header). Stale ITD rows L3-L6 (job 4482772009, not in this run) excluded.

Job key: **EA1** EarnIn, Senior Platform Engineer (8335327) · **EA2** EarnIn, Senior Platform Engineer (8335328) · **BOX1** Box, Senior SW Eng, Omni (8351026) · **BOX2** Box, Senior SW Eng, Reliability (8318473) · **BOX3** Box, Senior SW Eng, Application Security (8318858) · **GLB** Globality, Sr. SW Eng, Agents (8935657002) · **XA1** SpaceXSI, Sr. SW Eng, Ads Product (5286968007)

## Jobs in this run

| # | company | title | URL | required-empty | unanswered |
|---|---|---|---|---|---|
| 1 | EarnIn | Senior Platform Engineer | job-boards.greenhouse.io/earnin/jobs/8335328 | 0 | 0 |
| 2 | EarnIn | Senior Platform Engineer | job-boards.greenhouse.io/earnin/jobs/8335327 | 1 | 1 |
| 3 | BitGo | Senior Data Engineer | job-boards.greenhouse.io/bitgo/jobs/8880855002 | 0 | 0 |
| 4 | Box | Senior Software Engineer, Omni | job-boards.greenhouse.io/boxinc/jobs/8351026 | 1 | 2 |
| 5 | SpaceXSI | Sr. Software Engineer, Data Engineering (X) | job-boards.greenhouse.io/xai/jobs/5286971007 | 0 | 0 |
| 6 | Globality, Inc. | Sr. Software Engineer, Agents | job-boards.greenhouse.io/globalityinc/jobs/8935657002 | 1 | 1 |
| 7 | PlayStation Global | Staff Software Engineer, Data Governance & Trust | job-boards.greenhouse.io/sonyinteractiveentertainmentglobal/jobs/6233298004 | 0 | 0 |
| 8 | SpaceXSI | Sr. Software Engineer, Ads Product | job-boards.greenhouse.io/xai/jobs/5286968007 | 0 | 2 |
| 9 | Box | Senior Software Engineer, Reliability | job-boards.greenhouse.io/boxinc/jobs/8318473 | 1 | 2 |
| 10 | Box | Senior Software Engineer, Application Security | job-boards.greenhouse.io/boxinc/jobs/8318858 | 1 | 2 |

Totals: required-empty 5, unanswered 10 (matches run summary). Queue rows: 10 (L7-L16).

## A. Short form (free response) — 0 entries, 0 rows

No unanswered free-response rows this run. Textareas were filled by `run` (incl. XA1 "What exceptional work" and "What makes you the ideal candidate").

## B. Bank / basic reusable facts — 4 entries, 6 rows (all tool misses)

| # | rows | job(s) | question | type / req | options (short) | proposed | conf / basis | default | destination key | conflict |
|---|---|---|---|---|---|---|---|---|---|---|
| B1 | L10 | GLB | California Consumer Privacy Act (CCPA) | multi / yes | "Acknowledge" | Acknowledge | high - bank `personal information policy` = Acknowledge (source you); tool miss | confirm | existing `personal information policy` | Tool miss: label not matched |
| B2 | L11 | XA1 | Current company | text / no | - | Amazon | high - bank `who is your current (or most recent) employer` = Amazon; tool miss | confirm | existing `who is your current (or most recent) employer` | Tool miss: label not matched. D-049 n/a (current-employer question, not employment-history) |
| B3 | L12 | XA1 | Current title | text / no | - | Software Development Engineer | high - bank `what is your current (or most recent) title`; tool miss | confirm | existing `what is your current (or most recent) title` | Tool miss: label not matched |
| B4 | L8, L13, L15 | BOX1, BOX2, BOX3 | In what City, State and Zip are you currently residing? | text / yes | - | Mountain View, CA (no ZIP) | med - bank `current city` Mountain View + `region (state/province)` California tool miss; ZIP not in profile, not invented | confirm (DO adds ZIP on page) | existing `current city` + `region (state/province)` | Tool miss: label not matched; ZIP missing from profile (required) |

## C. Job-specific — 2 entries, 4 rows

| # | rows | job(s) | question | type / req | options (short) | proposed | conf / basis | default | destination | conflict |
|---|---|---|---|---|---|---|---|---|---|---|
| J1 | L7 | EA1 | What is your primary mailing address? | text / yes | - | SKIP (PII: street/mailing address) | n/a - PII rule | skip (DO enters on page) | none | Required: blocks submit until DO fills it |
| J2 | L9, L14, L16 | BOX1, BOX2, BOX3 | If you select "Other," please provide details below. | text / no | - | SKIP | n/a - conditional on How did you hear = Other; bank = LinkedIn | skip | none | none |

## D. Unclassified — 0 entries

None.

## Counts

- Queued rows: 10 (EA 1, BOX 6, GLB 1, XA 2). Entries: S 0, B 4 (6 rows), C 2 (4 rows), D 0 = 6 entries.
- Defaults: confirm 4 (B1-B4), skip 2 (J1 mailing address PII, J2 conditional Other).
- Required rows: L7, L8, L10, L13, L15. Blockers: L7 (PII, cannot propose); L8/L13/L15 need ZIP from DO.
- Duplicates merged: L8/L13/L15 (city/state/zip); L9/L14/L16 (Other).

## Needs-your-eyes candidates

1. EarnIn 8335327 L7: primary mailing address (required, PII). DO enters on page; submit blocked until filled.
2. Box 8351026 / 8318473 / 8318858 (L8, L13, L15): ZIP required, not in profile. DO adds ZIP (not invented here).
3. Globality L10: CCPA acknowledgment required; bank value Acknowledge. Confirm.
4. Overlap with previous 5-job window (artifact `unknowns-review-data-2.md`): EarnIn 8335327, EarnIn 8335328, Box 8351026, SpaceXSI 5286971007 repeat. ITD 4482772009 from prior run is not in this run. Previous window tabs still open, not in state file.
5. Possible duplicate postings: EarnIn 8335327 vs 8335328 (same title/company; 8335328 has 0 queue rows); Box 8351026 / 8318473 / 8318858 (same company, different reqs); SpaceXSI 5286968007 vs 5286971007 (different titles).
6. Box "have you ever been employed at Box" filled by tool (`ok`). D-049 expects No; verify on page.

## Tool issues

1. Required-field label misses (bank value exists, row unanswered): GLB L10 (CCPA vs `personal information policy`); XA1 L11 (`Current company` vs employer key); XA1 L12 (`Current title` vs title key); BOX L8/L13/L15 (city/state/zip label vs `current city` + `region`). Evidence: `data/unknowns.md` rows status unanswered.
2. ZIP not in profile: Box city/state/zip required. Tool cannot fill; DO supplies ZIP. Profile has no ZIP (intentional).
3. Stale rows: ITD 4482772009 rows L3-L6 still in `data/unknowns.md` from the earlier run; not part of this run.
4. Run summary: `stopped max_prefill` at 10; `--limit 10` exit 0 this time (prior run `--limit 10` exited 2 at max_prefill 5). Note only.

## Not changed

No edits to `data/unknowns.md`, `config/answers.md`, `config/short_form_answers.md`, or config. No submit. No form clicks. Only this artifact written. No commit. Chrome windows left open.
