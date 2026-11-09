Disposition: SRCH-1a outcome in TASKS.md Done. No promotion needed.

# SRCH-1a: `search` baseline and live result

Date: 2026-11-08 (local). Owner: Worker (SRCH-1a). Scope: `search` command, README, TASKS/PLAN state. No apply, save, like, POST, or submit. Browser closed after each run.

## Baseline: location filter on live results (before code change)

Live Inertia JSON, query "Software Engineer", location "Mountain View, CA", pages 1-5 (60 rows, 59 distinct ids). Scratch copy outside repo.

Filter rule: keep when any `locations` string contains the city words "Mountain View" (case-insensitive, word boundary, whitespace tolerant). Neighbours (Palo Alto, Sunnyvale, Santa Clara, Cupertino, San Jose, Menlo Park, Redwood City, San Mateo) never match alone.

| included | neighbour hit | locations (real) | id | company |
|---|---|---|---|---|
| YES | - | Mountain View, CA | 8348241 | EarnIn |
| no | Santa Clara | Bellevue, WA; Santa Clara, CA | 8325960 | Everpure |
| no | Santa Clara | Santa Clara, CA | 8350702 | Everpure |

Other 56 distinct jobs: no Mountain View, no listed neighbour (for example Utrecht, San Francisco, Chicago, Long Beach, New York).

Check over real strings (`at_city`): included `Mountain View, CA`; True for `Mountain View, CA, US`, `Mountain View, California`, `CA, US; Mountain View, CA`. False for `Palo Alto, CA`, `Sunnyvale, CA, US`, `Santa Clara, CA`, `Cupertino, CA`, `San Jose, CA`, `Menlo Park, CA`, `Redwood City, CA`, `San Mateo, CA`, `Remote, CA`, `Bay Area, CA`. `Mountainview, CA` (no space) is False (strict; not seen in live data).

## Live `search` run (default args)

Command: `greenhouse-assistant search --out <tmp>/search-default.md`. Exit 0.

```
| # | Board | Job id | Company | Title | Location | URL | Fit |
(no rows)

0 matched, 1 rejected of 1 screened 'Software Engineer' rows at Mountain View (49 unique results over up to 5 pages; 34 off-city and 14 not on job-boards dropped); rejection reasons: criteria_rejected:max_required_yoe=1, criteria_rejected:target_min_base=1
```

Reading: the one Mountain View row (EarnIn, Senior Staff Software Engineer, job 8348241) is real and on job-boards, but fails fit (`max_required_yoe`, `target_min_base`). So the default run reports no match with evidence. This run returned 49 unique results (baseline run 59), so result sets vary by session/time.

## Fit path check (synthetic, offline)

One post with job-boards URL, Mountain View plus Palo Alto, content with 3+ years and salary: kept, fit `pass`. One Google post: `company_denylisted`. One non-job-boards URL: dropped (`not_hosted`). Same `filter_board` path as `discover --filter`.

## Sample URL through inspect

`greenhouse-assistant inspect https://job-boards.greenhouse.io/earnin/jobs/8348241` → exit 0 (JSON, 16 application questions). Note: `inspect` writes its unanswered rows to `data/unknowns.md` (existing behaviour, git-ignored).

## Disposition

Baseline and verdict feed TASKS.md SRCH-1a and README. Promotion: README command docs; no DECISIONS edit (coordinator).

## Location fix (2026-11-08, follow-up): server ignored `location` text

Decision Owner saw the headed page show query "Software Engineer" but no location. Yes, a bug.

### Root cause
`location=Mountain View, CA` is not a server filter. The site's location picker (react-select, geocode autocomplete via `api-geocode-earth-proxy.greenhouse.io`) sends a different XHR. Captured by picking "Mountain View, California, United States" in the headed UI and clicking Search (URL bar stayed the same; Inertia XHR carried the params):

`GET /jobs/search?query=Software%20Engineer&location=Mountain%20View%2C%20California%2C%20United%20States&lat=37.413921&lon=-122.085078&location_type=locality&country_short_name=US&state_short_name=CA`

Same Inertia headers as before. Variants (2 pages each):
- full UI params: 4 Mountain View of 24 rows (server radius returns neighbours too: 16 of 24).
- without `lat`/`lon`: 0 Mountain View, 0 neighbours (server ignores the location, results worldwide).
- `location` text only: 0 Mountain View, 1 neighbour (same as the original bug).

So `lat`/`lon` (with the picker's location fields) drive the server filter.

### Fix
- `search.py`: `SUPPORTED_LOCATIONS` maps "Mountain View, CA" to the captured picker params; sent with the page URL and every page request. Other `--location` values exit with an error (need a geocode step, SRCH-1b).
- Client check unchanged (`at_city`, "Mountain View" text) as safety net; it also drops server-radius neighbours.

### Before / after (pages 1-5, live)

| run | rows | distinct ids | contains "Mountain View" | neighbour-only | kept (job-boards + MV) | not-hosted | other-city |
|---|---|---|---|---|---|---|---|
| before (`location` text) | 60 | 59 | 1 | 2 | 1 | 19 | 39 |
| after (picker params) | 60 | 58 | 12 | 42 | 7 | 16 | 35 |

After neighbour-only rows by city (dropped client-side): San Mateo 10, Santa Clara 9, Palo Alto 8, San Jose 7, Sunnyvale 3, Fremont 2, Redwood City 2, San Bruno 1. Other 4 rows: no MV, no listed neighbour.

Included (location contains "Mountain View"; all 12 shown, hosted-URL check applied after):

| included | locations (real) | id | company |
|---|---|---|---|
| YES | Mountain View, CA | 8263454 | Nuro |
| YES | Mountain View, CA; San Francisco, CA | 8319432 | Juul Labs |
| YES | Mountain View, CA; San Francisco, CA | 8324974 | Nuro |
| YES | Mountain View, CA | 8335461 | EarnIn |
| YES | Mountain View, CA | 8348241 | EarnIn |
| YES | Mountain View, CA; New Chicago, IN; Jersey City, NJ | 4719536006 | SageSure |
| YES | Mountain View, CA | 5460633008 | 1 Arc Power |
| YES | Mountain View, CA | 8015881003 | Otter.ai |
| YES | Mountain View, CA; Mclean, VA | 8039469003 | IDMe |
| YES | Mountain View, CA; Mclean, VA | 8047263003 | IDMe |
| YES | Mountain View, CA | 8195534003 | Otter.ai |
| YES | Mountain View, CA; San Francisco, CA | 8927086002 | Tapestry |

Neighbour-only rows (excluded): Santa Clara, San Mateo, Palo Alto, San Jose, Sunnyvale, Fremont, Redwood City, San Bruno (all listed above in the counts). Mountain View rows with a non-job-boards `publicUrl` are dropped by the hosted-URL check (`screen_posts`); 7 of the 12 pass that check.

### Live `search` after fix
Default run: 60 unique results over 5 pages; 7 screened at Mountain View; 2 matched (1 Arc Power, Senior Test Engineer; Tapestry, Senior Staff Backend Software Engineer, Grid Applications). Fit rejects: `max_required_yoe`=4, `target_min_base`=2, `context_rules:rejected`=1, `criteria_unmatched:location.include`=1 (detail location string; not investigated). `inspect` on 1stavenuepower/5460633008 exit 0. Headed page screenshot shows "Mountain View, California..." in the location field. Browser closed after each run.

## Location via fit (D-031, 2026-11-09): client city drop removed

Decision Owner approved. Reverses the "exclude neighbours" rule above. `search` keeps the server Mountain View picker params (radius) and job-boards filter, dedupe, denylist, fit and `--limit` (default 5) unchanged. Client `at_city` removed. Location decided by `config/criteria.yaml` (`allowed_locations`, `hybrid_allowed_locations`) through fit. For search rows, fit sees the listed locations joined with the board primary location (`discovery._judge`), so EarnIn 8335461/8348241 (list "Mountain View, CA", primary "Remote, US") pass `location.include` on the list location. Offline check (stubbed detail): search path `pass`; discover path (no list location) still `criteria_unmatched:location.include`. `DEFAULT_SEARCH_PAGES` 5 -> 8. Spacing 3 s unchanged.

Current `allowed_locations` (DO may trim): Mountain View, Palo Alto, Sunnyvale, Santa Clara, Menlo Park, Redwood City, San Mateo, Saratoga, Los Gatos. `hybrid_allowed_locations`: San Francisco, San Jose, San Francisco Bay Area.

### Before / after (live, 2026-11-09)

| run | pages | unique results | screened | matched | rejects by reason |
| before (client `at_city`, `--limit 5`, 2026-11-08 fix) | 5 | 60 | 7 (Mountain View only) | 2 | max_required_yoe=4, target_min_base=2, context_rules:rejected=1, location.include=1 |
| after, default (`--limit 5`) | 8 | 95 | 12 (cap reached) | 5 (cap) | criteria_matched_exclusion:title=1, max_required_yoe=1, target_min_base=6, location.include=1 (7 rejected) |
| after, `--limit 50` | 8 | 93 | 65 | 28 | context_rules:rejected=2, criteria_matched_exclusion:title=4, max_required_yoe=13, target_min_base=22, location.include=9 (37 rejected); 28 not on job-boards dropped |

Default run (cap 5) hid Verkada 5283655007 (row 10 of the `--limit 50` table); with `--limit 50` it appears: `Software Engineer, Cloud Infrastructure`, San Mateo, CA United States; San Mateo, CA, fit `pass`.

Verification (`--limit 50` run): 28 rows, all `job-boards.greenhouse.io`, none denylisted (`denied_by` check). Every row also passes `discover <url> --filter` on its board (URL present in that output; all 28 PASS). Table has Location column; rejects summary by reason printed.

Sample (`--limit 50`, first 12 of 28; full table in run output):

| # | Board | Job id | Company | Title | Location | Fit |
|---|---|---|---|---|---|---|
| 1 | purestorage | 8325960 | Everpure | Principal Software Engineer | Bellevue, Washington; Santa Clara, California; ... | pass |
| 2 | vailexa | 4478375009 | Vailexa | IT Engineer | Santa Clara, CA | pass |
| 6 | 1stavenuepower | 5460633008 | 1 Arc Power | Senior Test Engineer | Mountain View, CA | pass |
| 8 | verkada | 5283644007 | Verkada | Software Engineer - Computer Vision | San Mateo, CA United States; San Mateo, CA | pass_with_notes: informational_match:hard_gap_terms:responsibilities |
| 10 | verkada | 5283655007 | Verkada | Software Engineer, Cloud Infrastructure | San Mateo, CA United States; San Mateo, CA | pass |
| 11 | xai | 5286968007 | SpaceXSI | Sr. Software Engineer, Ads Product | Palo Alto, CA | pass |
| 13 | boxinc | 8318473 | Box | Senior Software Engineer, Reliability | Redwood City, CA, United States; Redwood City, CA | pass |
| 20 | nex | 5421056008 | Nex | Summer 2027 \| Software Engineer Intern (Sports & Fitness) | San Jose, California (Hybrid); San Jose, CA | pass |
| 21 | tapestryenergy | 8927086002 | Tapestry | Senior Staff Backend Software Engineer, Grid Applications | Mountain View, California (HQ), San Francisco California; Mountain View, CA; San Francisco, CA | pass |
| 23 | skildai-careers | 5465556008 | Skild AI | Software Engineer, Robot Integration and Test | San Mateo, CA | pass |
| 27 | purestorage | 8268406 | Everpure | Senior Software Engineer, Hyperscale Build Infrastructure | Santa Clara, California; Santa Clara, CA | pass |
| 28 | gleanwork | 4742953005 | Glean | Software Engineer, Agentic Runtime | Mountain View, CA | pass |

Observation (not changed): `IT Engineer` (Vailexa) passes fit; role terms are score-only in fit (`allowed_role_terms` not a gate), so D-029 gate is not active in the search path. Out of scope here; DO/R1 follow-up.

### UI vs our request (one headed capture, 2026-11-09)

Picked "Mountain View" in the headed location picker, clicked Search. UI XHR:
`GET /jobs/search?query=Software%20Engineer&location=Mountain%20View%2C%20California%2C%20United%20States&lat=37.413921&lon=-122.085078&location_type=locality&country_short_name=US&state_short_name=CA`, headers `X-Inertia: true`, same `X-Inertia-Version`, `X-Requested-With`, `Accept`.

- Params and order: identical to ours (`query`, `location`, `lat`, `lon`, `location_type`, `country_short_name`, `state_short_name`). Only encoding differs (`%20` vs `+`); same server behaviour.
- Page param: UI page 2 not captured (no pagination control found; scroll did not fire an XHR). Ours uses `page=N`; unverified against UI.
- UI response body not captured in time; UI row order not compared.
- Verkada position: ours page 2 raw row 9 (raw row 21 overall). No param difference found that explains the DO's "5th in UI". Result sets vary per run (unique 49, 59, 60, 93, 95), so position likely session/time-dependent. No code change for ordering (no one-liner found).

### Disposition

Verified, durable conclusions for README and DECISIONS D-031; TASKS.md SRCH-1a note. Raw run outputs kept in scratch outside repo (not promoted).
