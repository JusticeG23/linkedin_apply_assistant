# Unanswered after answers.md cleanup (2026-11-14)

Scope: data/unknowns.md rows, status=unanswered, jobs OKX 8187582003, NinjaOne 4486231009, Box 8351026, Clockwork 6254176004, Globality 8935657002.
Method: offline `answers.bank_key` (src/greenhouse_apply_assistant/answers.py) with keys normalized as `_question`/`normalize_key`; backup bank = /private/var/folders/gg/6m80srtj76321mfpxhh6l8wc0000gn/T/opencode/answers-20261114.md (100 rows), current = config/answers.md (85 rows). Alias fixes verified by temporarily patching `_ALIASES` in-process only (no src/config edit).

Result: 21 rows. Globality 8935657002 has 0 rows in data/unknowns.md (only in unknowns-review-run3.html, not checked here). Counts: regression 1, never-matched (alias fix) 11, needs-DO 9.
Backup matched 1 row; current bank matched 0 of the 21 rows. Removed rows touching these jobs: backup line 91 only.

| label | job | class | fix |
|---|---|---|---|
| If you select "Other," please provide details below. (question_70436208) | Box 8351026 | needs-DO | optional conditional text; leave blank or DO decides |
| Boxers are expected to work from the office ... are you willing to relocate and commute to this position's designated office? | Box 8351026 | regression (exact key in backup, absent now) | restore backup line 91 to config/answers.md |
| I identify my gender as: | Box 8351026 | never-matched (EEO alias gap, D-061 pattern) | alias `i identify my gender as` -> `gender` (decline row) |
| I identify my sexual orientation as: | Box 8351026 | never-matched (EEO alias gap) | alias `i identify my sexual orientation as` -> `sexual orientation` |
| Current State | NinjaOne 4486231009 | never-matched (1-2 word label, no alias) | alias `current state` -> `region (state/province` |
| What is your expected yearly salary? | NinjaOne | needs-DO | DO salary figure |
| Are you legally allowed to work in the country where this job is located? | NinjaOne | never-matched | alias -> `are you authorized to work in the country you are applying to work in` (assumes US job location) |
| Now or in the future, will you need an employer to sponsor your visa ... | NinjaOne | never-matched | alias -> `will you now or at any point in the future require employer visa sponsorship (e.g., h-1b, tn, o-1` |
| Can you work in the location and workplace type (remote, hybrid, or onsite) ... | NinjaOne | needs-DO | DO input on onsite/remote answer |
| Can you perform the essential functions ... with reasonable accommodation? | NinjaOne | needs-DO | DO input (no bank row) |
| Do you have any agreement with a current or past employer that limits ... (non-compete) | NinjaOne | needs-DO | DO input (legal attestation; no bank row) |
| Can NinjaOne text you updates about your application? | NinjaOne | needs-DO | DO consent decision (SMS) |
| Are you eligible to work in the location this job post is posted in? | OKX 8187582003 | never-matched | alias -> `are you authorized to work in the country you are applying to work in` |
| Will you require visa sponsorship to work in the location now or in the future? | OKX 8187582003 | never-matched | alias -> `will you now or in the future require sponsorship for employment visa status` |
| Years of experience in the software industry, excluding education? | Clockwork 6254176004 | needs-DO | DO numeric answer (no bank row) |
| What is your current location? | Clockwork 6254176004 | never-matched (alias `current location` exists, not this wording) | alias `what is your current location` -> `your location` |
| Are you willing to work on site? | Clockwork 6254176004 | needs-DO | DO input (bank only has company-specific onsite rows) |
| Do you have US work authorization? | Clockwork 6254176004 | never-matched | alias `do you have us work authorization` -> `are you legally authorized to work in the united states` |
| Where did you hear about this position? | Clockwork 6254176004 | never-matched | alias `where did you hear about this position` -> `how did you hear about this job` |
| Your website URL | Clockwork 6254176004 | never-matched | alias `your website url` -> `website` |
| Comments? | Clockwork 6254176004 | needs-DO | DO input (free text; no bank row) |

Proposed minimal fix (not applied):
1. Restore backup line 91 (Box relocation row) into config/answers.md. Fixes the only regression.
2. Add 10 `_ALIASES` entries in src/greenhouse_apply_assistant/answers.py for the never-matched rows above (all targets exist and are non-empty in current bank; verified offline). Note: the two country-generic targets assume US job location; DO to confirm.
3. DO input for 9 needs-DO rows (salary, onsite/remote, accommodation, non-compete, SMS consent, years, on-site, comments, Box Other). Leave blank/skip if unanswered is acceptable.
Adjacent: removed backup line 85 (Box employment-history) is covered by the D-049 non-Amazon -> No rule, not a regression for this list.
