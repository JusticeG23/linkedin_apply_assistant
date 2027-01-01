# Unknowns review data (for one-page DO approval)

Why populated: `data/unknowns.md` is the per-job queue of questions `inspect`/`open`/worker loop could not answer from `config/answers.md`.
Rows stay `unanswered`/`proposed` until DO confirms; nothing promotes automatically yet.
Scope: 55 rows (L3-L57). Status: 1 confirmed (L4, move), 2 proposed (L3, L6), 52 unanswered.
`L#` = line number in `data/unknowns.md`; `id` in parens where it differs.

Job key: **PS-A** PlayStation Global, Senior Software Engineer (6226474004) · **PS-B** PlayStation Global, Staff Software Engineer, Data Governance & Trust (6233298004) · **FIG** Figma, Software Engineer - Distributed Systems (5552549004) · **TWI** Twilio, Account Executive 4 (8249615) · **ITD** itD Tech, Data Engineer III-6377 (4482772009) · **XA** SpaceXSI, Sr. Software Engineer, Data Engineering (X) (5286971007) · **XB** SpaceXSI, Sr. Software Engineer, Ads Product (5286968007) · **BIT** BitGo, Senior Data Engineer (8880855002)

## A. Short form (free response) — 3 entries, 4 rows

| # | rows | job(s) | question | req | proposed answer | conf / basis | default | destination | conflict |
|---|---|---|---|---|---|---|---|---|---|
| S1 | L41, L56 | XA, XB | What exceptional work have you done? | yes (textarea) | Header answer verbatim: Amazon exception-process automation (58K of 88K targets auto-approved; ~2.3% compute released). | high - exact header match | confirm | short_form `### Q: What exceptional work have you done?` | none |
| S2 | L42 | XA | What makes you the ideal candidate for this position? | no (textarea) | "I bring hands-on backend and data engineering experience from Amazon: a Java service-graph metrics job processing 13M metrics/hour, and pipelines on S3, Redshift, Spark/EMR, and Airflow. I combine implementation with ownership: I turn ambiguous requirements into clear system boundaries, debug through the actual data path, and make outputs trustworthy for downstream teams. That is the work this data engineering role describes." | low - no short_form match; fresh from resume facts | confirm | new `### Q: What makes you the ideal candidate for this position?` | none |
| S3 | L6 | FIG | Additional Information | no (textarea) | I am based in Mountain View, CA. | low - existing agent proposal, validator=revised (location only; no willingness claim) | confirm | new `### Q: Additional Information` (or leave as job-specific) | none |

## B. Bank (basic reusable facts) — 24 entries

| # | rows | job(s) | question | type / req | options (short) | proposed | conf / basis | default | destination key | conflict |
|---|---|---|---|---|---|---|---|---|---|---|
| B1 | L8, L19, L39, L54 | TWI, ITD, XA, XB | Will you now or in future require visa sponsorship (H-1B etc.)? | select / yes | Yes/No (ITD: Requires / "Does not require sponsorship") | No (ITD: "Does not require sponsorship") | high - applicant.yaml needs_sponsorship false | confirm | existing `will you now or in the future require sponsorship for employment visa status` (answers row 14) | none |
| B2 | L9 | TWI | Citizen or resident of Cuba, Iran, North Korea, Syria, or Crimea region of Ukraine? | select / yes | Yes/No | No | high - citizenship and country US | confirm | NEW `citizen or resident of cuba iran north korea syria or crimea` | none |
| B3 | L16 | ITD | Country of residence? | select / yes | long country list | United States | high - applicant.yaml country | confirm | existing `country` | none |
| B4 | L17 | ITD | Region (State/Province)? | select / yes | "United States: <state>" list | United States: California | high - applicant.yaml state CA | confirm | NEW `region (state/province)` = California | none |
| B5 | L18 | ITD | Current city? | text / yes | - | Mountain View | high - applicant.yaml city | confirm | NEW `current city` | none |
| B6 | L38, L53 | XA, XB | Your location? | text / yes | - | Mountain View, CA | high - applicant.yaml city/state | confirm | NEW `your location` | none |
| B7 | L20 | ITD | Portfolio URL (GitHub, Tableau, etc.) | text / no | - | https://justice-garner.com | high - bank portfolio website | confirm | existing `portfolio website` | none |
| B8 | L21 | ITD | LinkedIn URL | text / no | - | https://linkedin.com/in/justice-garner | high - applicant.yaml | confirm | existing `linkedin profile url` | none |
| B9 | L48 | XB | Current company | text / no | - | Amazon | high - applicant.yaml current_employer | confirm | existing `who is your current (or most recent) employer` | none |
| B10 | L49 | XB | Current title | text / no | - | Software Development Engineer | high - DO instruction (bank row 17) | confirm | existing `what is your current (or most recent) title` | none |
| B11 | L33, L46 | XA, XB | Full legal name | text / yes | - | Justice Garner | high - applicant.yaml full_name | confirm | NEW `full legal name` | none |
| B12 | L34, L47 | XA, XB | Full legal name in native language | text / yes | - | Justice Garner | low - no native-script name in profile; Latin script used; DO may supply | confirm (DO to check) | NEW `full legal name in native language` | none |
| B13 | L35, L52 | XA, XB | Google Scholar | text / no | - | N/A | low - no profile fact | confirm | NEW `google scholar` | none |
| B14 | L36, L51 | XA, XB | GitHub profile | text / no | - | N/A | low - no profile fact; DO may supply URL | confirm | NEW `github profile` | none |
| B15 | L37, L50 | XA, XB | X profile | text / no | - | N/A | low - no profile fact | confirm | NEW `x profile` | none |
| B16 | L12, L27 (+ L4 confirmed) | TWI, ITD, PS-B (L4 is PS-A) | Gender (EEO / gender identity) | select / yes (TWI) or no (ITD) | Male/Female/Transgender/Gender Nonconforming/"I don't wish to answer" (TWI); Man/Woman/... "I don't wish to answer" (ITD) | I don't wish to answer | high - D-037 decline option exists; L4 already confirmed with this value | confirm (L4: move) | existing `gender` (and `gender identity`, answers row 40) | YES - `gender` = "Decline To Self Identify" in answers row 8 (not a page option); L4 confirmed value replaces it |
| B17 | L13 | TWI | Voluntary self-ID race/ethnicity | select / yes | includes "Two or More Races" | Two or More Races | high - existing bank race | confirm | existing `race` | none |
| B18 | L14 | TWI | Protected veteran status | select / yes | includes "I don't wish to answer" | I don't wish to answer | high - existing bank | confirm | existing `are you a protected veteran` | none |
| B19 | L15, L29 | TWI, ITD | Sexual orientation | select / yes (TWI), no (ITD) | includes "I don't wish to answer" | I don't wish to answer | high - existing bank | confirm | existing `sexual orientation` | none |
| B20 | L28 | ITD | Racial/ethnic background | select / no | no "Two or More Races"; has "I don't wish to answer"; "Black or of African descent"; "White or European" | I don't wish to answer (DO alt: Black or of African descent / White or European, matching DO fact) | med - D-037 decline; DO-stated fact (Black/White) has no exact option | confirm (DO picks if not decline) | existing `race` (option mismatch) | YES - bank `race` = "Two or More Races" not in ITD options |
| B21 | L30 | ITD | Do you identify as transgender? | select / no | Yes/No/self-describe/"I don't wish to answer" | I don't wish to answer | med - D-037 decline; no bank key | confirm | NEW `do you identify as transgender` | none |
| B22 | L31 | ITD | Disability or chronic condition? | select / no | includes "I don't wish to answer" | I don't wish to answer | high - existing bank | confirm | existing `do you have a disability` | none |
| B23 | L32 | ITD | Veteran or active member of US Armed Forces? | select / no | includes "I don't wish to answer" | I don't wish to answer | high - existing bank veteranstatus | confirm | existing `veteranstatus` | none |
| B24 | L5 | FIG | Pronouns | select / no | she/he/they/self-describe (NO decline option) | SKIP (leave blank) | D-037: no profile fact to use, no decline option | skip | existing `what are your personal pronouns` (bank says decline; not applicable here) | none |

## C. Job-specific — 6 entries

| # | rows | job(s) | question | type / req | options (short) | proposed | conf / basis | default | destination | conflict |
|---|---|---|---|---|---|---|---|---|---|---|
| J1 | L3 (proposed), L44 | PS-A, PS-B | If yes, state their name, department, job title (relative at Sony) | text / no | - | N/A | high - bank `are you related to ... sie` = No (answers row 36) | confirm | job-specific (no key) | none |
| J2 | L7, L43, L57 | TWI, XA, XB | How did you hear about <company>? | multi (TWI) / select (XA, XB) / yes | TWI: Careers Website; LinkedIn; ... XA/XB: LinkedIn, ... | LinkedIn | high - bank `how did you hear about this job` = LinkedIn; option exists in all three | confirm | bank key `how did you hear about this job` (job-specific use) | minor - bank `how did you hear about this opportunity` = "LinkedIn (Job Posting)"; option "LinkedIn" is the exact match |
| J3 | L10, L11 | TWI | Acknowledge: applicant privacy policy (L10); AI Responsible Use Policy + "I affirm work is my own" (L11) | multi / yes | "Acknowledge" | Acknowledge (both) | med - bank `personal information policy` = "Acknowledge/Confirm"; option text is "Acknowledge". L11 is an attestation: DO read before confirm | confirm (DO reads L11) | job-specific | minor - bank value "Acknowledge/Confirm" vs option "Acknowledge" |
| J4 | L40, L55 | XA, XB | Have you worked with SpaceX/xAI/X/Twitter before? (employment history) | select / yes | "I have never worked for SpaceXSI, SpaceX, SpaceXAI, xAI, X, or Twitter" (+ others) | I have never worked for SpaceXSI, SpaceX, SpaceXAI, xAI, X, or Twitter | high - applicant.yaml employers_ever_worked = Amazon only | confirm | job-specific | none |
| J5 | L45 | BIT | Willing to work onsite (Mon-Fri) in Palo Alto, CA full time? | select / yes | Yes/No | Yes | med - applicant.yaml relocation California; bank onsite Yes (Verkada row 50); Mountain View commute | confirm | job-specific (or new bank `willing to work onsite`) | none |
| J6 | L22 | ITD | Authorize itD to represent you for this role with their client? | select / yes | Yes/No | Yes | low - consent decision for DO; staffing-firm submission to client | confirm only if DO consents to representation | job-specific | none |

## D. Unclassified — 1 entry, 4 rows

| # | rows | job | question | req | proposed | default | note |
|---|---|---|---|---|---|---|---|
| U1 | L23, L24, L25, L26 | ITD | start-month--0 / start-year--0 / end-month--0 / end-year--0 ("Start date month/year", "End date month/year") | no | SKIP | skip | Context unclear (`--0` index suggests a repeated employment/education block). No date facts in applicant.yaml. DO: state what block this is; if work history, fill from resume dates. |

## Counts

- Rows: 55 (L3-L57). Entries: 34. By class: short_form 3 entries / 4 rows; bank 24 entries / 36 rows (incl. L4 confirmed move); job_specific 6 entries / 11 rows (incl. L3 proposed); unclassified 1 entry / 4 rows. Row-entry mapping complete.
- L4 is confirmed (PS-A gender = "I don't wish to answer"); moves to answers.md as `gender` (changes existing value; see conflict 1).
- Defaults: confirm 32 entries, skip 2 entries (B24 pronouns, U1 dates).

## Conflicts (4 + 2 notes)

1. `gender` bank value "Decline To Self Identify" (answers row 8) vs confirmed L4 and proposed L12/L27 "I don't wish to answer". Confirmed wins on move: replace and report "changed". Recommend DO confirm.
2. Bank `race` "Two or More Races" not an ITD option (L28). DO picks decline or a listed option (B20).
3. `how did you hear` values: "LinkedIn" (answers row 18) vs "LinkedIn (Job Posting)" (answers row 30). Recommend LinkedIn for all.
4. Bank `personal information policy` "Acknowledge/Confirm" vs option text "Acknowledge" (J3). Use "Acknowledge".
- Note A: TWI job is **Account Executive 4**, but applications.md resume = backend_engineer. Fit problem, not an answer conflict. DO should decide whether to keep this job in queue.
- Note B: answers.md row 54 has free-response "why do you want to join figma" filed as a bank key. Should move to short_form_answers.md (not in this queue, no action here).

## Not changed

No edits to `data/unknowns.md`, `config/answers.md`, or `config/short_form_answers.md`. No `open` runs. No submit. Only `artifacts/unknowns-review-data.md` written.
