# Proposal: config/answers.md cleanup (keys only; for DO approval)

Date: 2026-11-13. Status: proposal only. `config/answers.md` NOT edited (git-ignored; values never echoed here). Row numbers = file line numbers (line 1 header, line 2 separator). Keys only; check the answer and source of each row before approving.

Rules for any removal: back up `config/answers.md` outside the repo first; count check (rows before minus removed); only remove after DO approval (D-047, D-064). Removing a key can change a live tab's fill on refill, so do it between runs.

## A. One-off company rows (candidates for removal)

Company-named keys for a single job or employer. Removal is safe only if the question no longer appears on an open or future form, or a generic key covers it.

| line | key (as stored) | note |
| --- | --- | --- |
| 12 | have you previously worked for everpure (formerly pure storage | employment-history rule D-049 covers "previously worked for X" |
| 23 | have you previously worked for pure storage | same; D-049 covers |
| 15 | does the deemed export rule affect your employment by everpure | not in D-049 pattern; keep unless generic key exists |
| 24 | does the deemed export rule affect your employment by pure | same as 15 |
| 66 | are you physically located in california? are you able to work onsite at the everpure santa clara office | office-specific |
| 26 | are you now authorized to work for new relic in the country where this position is located | company-specific; generic work-auth key covers |
| 27 | do you now or will you in the future require sponsorship ... for new relic in this role | company-specific; generic sponsorship key covers |
| 28 | i agree to the processing of my personal data in accordance with new relic's applicant privacy policy | company-specific consent |
| 31 | have you ever worked for a sony company previously | D-049 covers "worked for X" only for named company; keep unless covered |
| 36 | are you related to, or in a close personal relationship with, anyone who currently works for sie ... | company-specific |
| 56 | have you ever worked for figma before, as an employee or a contractor/consultant | D-049 pattern may cover; verify phrasing |
| 79 | by clicking the "acknowledge" button, you acknowledge that twilio processes data ... | company-specific consent |
| 82 | do you authorize itd to represent you for this specific role with our client | company-specific |
| 84 | please indicate your spacexsi employment history | not in D-049 pattern; keep unless DO confirms |
| 85 | have you ever been employed at box, including working as a contractor, intern, grad, or full-time employee | D-049 covers |
| 86 | have you previously applied to a role at earnin | company-specific |
| 87 | the interview may be recorded ... earnin's hiring team ... | company-specific consent |
| 91 | boxers are expected to work from the office a minimum of 3 days per week ... | company-specific |
| 98 | are you willing and able to work onsite five days per week at our san mateo, ca office | Verkada; D-059 confirmed this row |

Keep (not one-off company rows): D-059 confirmed rows (Verkada onsite five days; SpaceXSI sponsorship; SpaceXSI "how did you hear about us"; Atomic "legally allowed"); D-056 rows; "Full legal name in native language" rows (see section C).

## B. Job-specific rows (DO decides keep or remove)

Role or job text, no company name. Keep while the job is open.

| line | key (as stored) |
| --- | --- |
| 47 | do you have a master's degree or higher in computer science, engineering, or a closely related field |
| 48 | do you have at least one year of professional work experience in computer vision and machine learning |
| 49 | do you have professional experience with python and at least one of the following machine learning frameworks: tensorflow, pytorch, keras, or caffe |
| 50 | are you willing and able to work onsite at verkada's san mateo, ca office five days per week |
| 59 | our distributed systems engineer role can lead to opportunities ... do you have experience with any of the following areas |
| 62 | this is a technical support role. how many years of enterprise technical support experience do you have ... |
| 63 | do you have kubernetes hands on experience working with enterprise customers? how many years of experience do you have |
| 64 | do you have any experience with cloud environments such as gcp, azure or aws? how many years of experience do you have for each |
| 65 | how many years of professional linux experience do you currently have |
| 81 | this role is onsite (monday - friday) in our palo alto, ca office. are you willing to work onsite from palo alto full time |
| 88 | do you have hands-on experience building and operating ai-driven systems in production ... |
| 89 | do you have 4+ years in cloud infrastructure ... |
| 90 | are you willing to come into our mountain view office 2 days a week as required for the role |
| 97 | do you have a master's degree in computer science, electrical engineering, or a closely related field, or a bachelor's degree ... |

Note: 47-50 and 97 look like one Verkada job set; 62-65 look like one job set. Check before removing.

## C. Duplicate or alias keys (same question, different key)

Exact duplicate keys: none (checked). Alias or near-duplicate groups (keep one, remove the rest; DO picks the keeper):

| group | lines | suggested keeper |
| --- | --- | --- |
| work authorization (US) | 3, 13, 32, 51, 55, 101 | line 3 (match the most common live label) |
| sponsorship (US, now or future) | 4, 14, 27, 33, 99 | line 33 (generic); 4 has a truncated key (section D) |
| LinkedIn profile | 5, 38 | line 38 (`linkedin profile url`; D-048 alias target) |
| how did you hear | 18, 30, 100 | line 30 (`how did you hear about this opportunity`); 18 and 100 are variants |
| race or ethnicity | 7, 44, 76 | line 44 (`please identify your race/ethnicity`) |
| veteran status | 6, 45 | line 45 (`are you a protected veteran`) |
| hispanic or latino | 10, 43 | line 43 (`are you hispanic/latinx`) |
| website | 9, 39, 53 | line 39 (`portfolio website`); 9 and 53 are variants |
| everpure vs pure storage | 12/23, 15/24 | keep one name only after section A decision |
| full legal name in native language | 72, 102 | line 72; 102 is a truncated duplicate (section D) |

Keeper choice is DO judgement: the keeper must match the live label, or the fill falls to fuzzy matching.

## D. Keys with missing closing parenthesis (truncated)

Keys cut before `)`: lines 4, 27, 36, 57, 78, 102. Check the live label before editing; a truncated key may still match by fuzzy rule, and a corrected key may stop matching the existing row. Fix only in the same pass as section C.

## Expected result if all A and C removals approved

Current: 100 data rows (lines 3-102). Rows removed depend on DO's choices. Count check after edit: 100 - removed = rows after.
