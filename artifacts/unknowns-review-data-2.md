# Unknowns review data 2 (loop iteration 1, for DO answers)

Why populated: review of the queue rows for the 5 jobs prefilled in this run (2026-11-09 21:07Z, `run --family data_platform --limit 5`). Rows stay `unanswered` in `data/unknowns.md`; nothing promoted. Never submitted. No form clicks.
Scope: 28 queued rows (L3-L30) + 3 `gender` mismatches (not queued). `L#` = line number in `data/unknowns.md` (line 1 = header).

Job key: **ITD** itD Tech, Data Engineer III-6377 (4482772009) · **EA** EarnIn, Senior Platform Engineer (8335327) · **BOX** Box, Senior Software Engineer, Omni (8351026) · **XA** SpaceXSI, Sr. Software Engineer, Data Engineering (X) (5286971007)
Note: EarnIn 8335328 (same title/company) prefilled with 0 required-empty and 0 unanswered; no rows.

## A. Short form (free response) — 2 entries, 2 rows

| # | rows | job(s) | question | req | proposed answer | conf / basis | default | destination | conflict |
|---|---|---|---|---|---|---|---|---|---|
| S1 | L26 | XA | What exceptional work have you done? | yes (textarea) | Header answer verbatim: "At Amazon, I turned a chaotic manual exception process ..." (full header text in short_form_answers.md) | high - exact `### Q:` header match | confirm | short_form `### Q: What exceptional work have you done?` (existing) | none |
| S2 | L27 | XA | What makes you the ideal candidate for this position? | no (textarea) | Header answer verbatim: "I bring hands-on backend and data engineering experience from Amazon: ..." | high - exact `### Q:` header match (header now exists; earlier review said no match) | confirm | short_form `### Q: What makes you the ideal candidate for this position?` (existing) | none; header fits XA data-engineering role |

## B. Bank / basic reusable facts — 12 entries (11 queued, 1 not queued)

| # | rows | job(s) | question | type / req | options (short) | proposed | conf / basis | default | destination key | conflict |
|---|---|---|---|---|---|---|---|---|---|---|
| B1 | L3 | ITD | Will you now or in the future require visa sponsorship? | select / yes | "Requires sponsorship for employment authorization" ; "Does not require sponsorship" | Does not require sponsorship | high - applicant needs_sponsorship false; bank No | confirm | existing `will you now or at any point in the future require employer visa sponsorship (e.g., h-1b, tn, o-1` (answer No) | Tool miss: bank No not matched to descriptive options |
| B2 | L4 | ITD | Portfolio URL (Github, Tableau, etc.) | text / no | - | https://justice-garner.com | high - bank portfolio website | confirm | existing `portfolio website` | Tool miss: label not matched to bank key |
| B3 | L9 | ITD | Are you a veteran or active member of the United States Armed Forces? | select / no | "Yes, I am a veteran or active member" ; "No, I am not a veteran or active member" ; "I prefer to self-describe" ; "I don't wish to answer" | I don't wish to answer | high - bank veteran status = decline | confirm | existing `veteran status` | none |
| B4 | L28, L29, L30 | ITD, EA, BOX | VeteranStatus (api `veteran_status`) | select / no | "I don't wish to answer" ; "I identify as one or more of the classifications of a protected veteran" ; "I am not a protected veteran" | I don't wish to answer | high - bank `are you a protected veteran` = I don't wish to answer | confirm | existing `are you a protected veteran` | Tool miss: key `veteran_status` not aliased |
| B5 | L10 | EA | Do you need, or will you need in the future, any immigration-related support or sponsorship from EarnIn ...? | select / yes | Yes ; No | No | high - bank sponsorship No; needs_sponsorship false | confirm | existing `will you now or at any point in the future require employer visa sponsorship (e.g., h-1b, tn, o-1` | Tool miss: differently worded label |
| B6 | L11 | EA | What is your preferred pronoun? | select / no | He/Him ; She/Her ; They/Them ; Prefer not to answer | Prefer not to answer | med - bank pronouns = I don't wish to answer; "Prefer not to answer" is the decline equivalent (D-037) | confirm | existing `what are your personal pronouns` | Tool miss: decline synonym not mapped |
| B7 | L18 | BOX | In what City, State and Zip are you currently residing? | text / yes | - | Mountain View, CA | med - bank current city Mountain View, state CA. ZIP not in profile: not proposed; DO adds ZIP if form rejects | confirm (DO adds ZIP if needed) | existing `current city` + `region (state/province)` | Tool miss: label not matched; ZIP missing from profile |
| B8 | L19 | BOX | Have you ever been employed at Box, including working as a contractor, intern, grad, or full-time employee? | select / yes | Yes ; No | No | high - applicant employers_ever_worked lists Amazon only | confirm | NEW `have you ever been employed at box` (same pattern as other "have you previously worked for X" keys) | none |
| B9 | L22 | BOX | Privacy Notice Acknowledgement | select / yes | "I Acknowledge" | I Acknowledge | high - bank personal information policy = Acknowledge | confirm | existing `personal information policy` | Tool miss: "Acknowledge" vs "I Acknowledge" not matched |
| B10 | L24 | BOX | I identify my ethnicity as: | select / yes | 13 options incl. "Two or More Races" and "I don't wish to answer" | Two or More Races | med - bank race (DO-stated Black/White mapped to multiracial, answers row 7). DO may pick "Black / of African descent" or "White" instead (exact DO fact), or decline | confirm (DO picks) | existing `race` | Tool miss: label not matched; DO fact vs bank mapping |
| B11 | L25 | BOX | I have a physical disability, or have a history/record of having a disability | select / yes | Yes ; No ; "I prefer to self-describe" ; "I don't wish to answer" | I don't wish to answer | high - bank do you have a disability = I don't wish to answer | confirm | existing `do you have a disability` | Tool miss: label not matched |
| B12 | (not queued: mismatch) | EA (8335327), BOX | gender (api `gender`) | select / no | EA/BOX: "Decline To Self Identify" ; "Female" ; "Male". ITD: options not printed by run | Decline To Self Identify (EA, BOX); ITD: DO check options | med - D-037: decline option exists; bank gender = I don't wish to answer | confirm | existing `gender` | Tool issue: mismatch (bank decline text vs "Decline To Self Identify"); row not written to queue |

## C. Job-specific — 9 entries

| # | rows | job(s) | question | type / req | options (short) | proposed | conf / basis | default | destination | conflict |
|---|---|---|---|---|---|---|---|---|---|---|
| J1 | L12 | EA | Have you previously applied to a role at EarnIn? | select / yes | Yes ; No | No | med - no prior EarnIn row in applications.md (only this run's 2 postings) | confirm | job-specific | none |
| J2 | L13 | EA | What is your primary mailing address? | text / yes | - | SKIP (PII: street/mailing address) | n/a - PII rule | skip (DO enters on page) | none | Required: blocks submit until DO fills it |
| J3 | L14 | EA | Interview may be recorded ... consent | select / yes | "I understand and provide consent." ; "I do not consent to a recorded interview." | I understand and provide consent. | low - consent choice needed to proceed; DO decides | DO decides | job-specific | none |
| J4 | L15 | EA | Do you have hands-on experience building and operating AI-driven systems in production, including agentic workflows ...? | select / yes | Yes ; No | Yes | med - short_form AI tools header (MeshClaw agent orchestration at work) + MCP server tooling for AI agents (resume data_platform) | confirm | job-specific | none |
| J5 | L16 | EA | Do you have 4+ years in cloud infrastructure, ... distributed systems? | select / no | Yes ; No | No | low - bank: AWS 3+ years; "3-4 years" in this role type (answers row 57). 4+ not supported | confirm (DO may flip) | job-specific | none |
| J6 | L17 | EA | Are you willing to come into our Mountain View office 2 days a week ...? | select / no | Yes ; No | Yes | med - bank Mountain View resident; bay-area Yes | confirm | job-specific | none |
| J7 | L20 | BOX | Boxers ... 3 days per week ... willing to relocate and commute to this position's designated office? | select / yes | Yes ; No | Yes | med - bank bay-area Yes; relocation assistance No. Box office location not in queue data | confirm (DO check office) | job-specific | none |
| J8 | L21 | BOX | If you select "Other," please provide details below. | text / no | - | SKIP | n/a - conditional on How did you hear = Other; not selected (LinkedIn) | skip | none | none |
| J9 | L23 | BOX | Consent To Process | select / yes | "I Agree" | I Agree | med - consent to process personal data; bank row 28 Yes (New Relic). DO should read the consent once | confirm | job-specific | none |

## D. Unclassified — 1 entry, 4 rows

| # | rows | job | question | req | proposed | default | note |
|---|---|---|---|---|---|---|---|
| U1 | L5, L6, L7, L8 | ITD | Education block index 0 (school/degree/discipline were filled): start month / start year / end month / end year | no | end: May / 2022; start: blank | confirm end; skip start | Resume (data_platform): California Baptist University, B.S. Software Engineering, May 2022. No start date found in resume; DO fill start if wanted |

## Counts

- Queued rows: 28 (ITD 8, EA 9, BOX 9, XA 2) = S 2 + B 13 (incl. B4 x3) + C 9 + D 4. Entries: S 2, B 12 (11 queued + 1 not queued), C 9, D 1 = 24.
- Defaults (24 entries): confirm 21 (S1, S2, B1-B12, J1, J4-J7, J9, U1 end date; U1 start skipped), skip 2 (J2 mailing address PII, J8 conditional), DO decides 1 (J3).
- Required rows among the queue: ITD L3; EA L10, L12, L13, L14, L15; BOX L18, L19, L20, L22, L23, L24, L25; XA L26. Blockers: L13 (mailing address, PII) cannot be proposed; the page stays unsubmittable until DO fills it.

## Conflicts

1. Gender: bank `gender` text "I don't wish to answer" vs EA/BOX option "Decline To Self Identify" (B12). Not in queue. Confirm the text to use.
2. Race (B10): bank "Two or More Races" (DO-stated Black/White mapped to multiracial). Box option list has both "Black / of African descent" and "White". DO picks.
3. Education dates (U1): end date from resume only (May 2022). No start.
4. S2 is stale in the earlier review (said "no short_form match"); header now exists in config/short_form_answers.md.

## Tool issues

1. `run --limit 10` exits 2 (max_prefill 5; no override flag exists). Run used `--limit 5` instead. The failed attempt still appended a runs.md row (prefilled 0, "open failed (10 of 10 not prefilled)"). Config unchanged.
2. Required-field label misses (bank value exists, not filled): ITD L3 (bank No vs descriptive option); ITD L4 (portfolio URL label); ITD L9 (veteran label); EA L10 (sponsorship label); EA L11 (pronoun "I don't wish" vs "Prefer not to answer"); BOX L18 (city/state/zip label); BOX L22 ("Acknowledge" vs "I Acknowledge"); BOX L24 (ethnicity label; "Two or More Races" option present); BOX L25 (disability label; "I don't wish to answer" option present). Evidence: unknowns.md rows status unanswered.
3. `veteran_status` api key (L28, L29, L30) not matched to bank `are you a protected veteran`; both option texts present.
4. `gender` mismatch on ITD, EA (8335327), BOX: bank "I don't wish to answer" vs "Decline To Self Identify" (EA, BOX). Mismatches are only in the run summary; no queue row, so DO cannot see them in unknowns.md.
5. `race: ok` on ITD: ITD options lack "Two or More Races" (bank value). The value filled is not printed; verify it is a decline option, not a wrong mapping.
6. Noise: `candidate-location: missing` and `country: missing` / `state: missing` printed on ITD and XA. Those jobs filled the same facts under other labels ("country of residence", "region (state/province)", "your location"). Looks like key-name noise, not missing fields.
7. Short-form textareas (XA L26, L27) are not filled by `run` (expected: loop worker step). Noted only.
8. `data/review-window.json` now lists only this run's window (5 tabs, user_data_dir 20261109-130835-bbclr8au). Earlier windows are not listed there; not verified in browser. Refill can reach only the listed window.
9. Possible duplicate posting: EarnIn 8335327 vs 8335328 (same title/company). 8335328 has fewer questions (0 queue rows). DO check whether both should stay open.

## Not changed

No edits to `data/unknowns.md`, `config/answers.md`, `config/short_form_answers.md`, or config. No submit. No form clicks. Only this artifact written. Chrome windows left open.
