Disposition: SRCH-1b outcome in TASKS.md Done; location note in README. No further promotion.

# SRCH-1b: role-family presets for `search`

Date: 2026-11-08 (local). Owner: Worker (SRCH-1b). Scope: `search --family`, `config/role_families.md`, README, TASKS/PLAN state. Read-only; no apply, save, like, POST, or submit. Browser closed after each run. `config/criteria.yaml` not edited.

## Families found (subdirs of resume root `~/Documents/resume/role_family_build`)

applied_ai_eval_platform, backend_engineer, data_engineer, data_platform, distributed_systems, full_stack_engineer, infrastructure, reliability_engineer. None has a row yet except the seeded `software engineer` row (no dir of that name; key matching ignores `_` vs space, so a dir `software_engineer` would match it). Rows for the others: DO to add.

## Behaviour

- `search --family list`: prints each dir and its row (or "(no row ...)"). No network.
- `search --family NAME`: NAME must be a dir under the resume root (`--resume-root` > `$RESUME_ROOT` > default). Keywords = row in `config/role_families.md`. Missing dir or missing row: error before any browser. The first output line states the query and the PDF `open --resume NAME` would pick (error if the family has no or several PDFs).
- No `--family`: query "Software Engineer" (unchanged). `--query` overrides keywords.
- Everything else unchanged: MV location only, denylist, fit, cap 5, read-only.

## Validation

- `pytest -q`: 92 passed.
- `search --family list`: 8 dirs, all "(no row)" (rc 0).
- `search --family data_platform` with no row: error "no keywords for family 'data_platform'; add a row ...".
- `search --family nope`: error listing the 8 valid dirs.
- `search --family "software engineer"`: error (no such dir; seeded row kept).
- Live, temp row `| data_platform | Data Platform |` (added, run, removed; file restored): output line `family data_platform: query 'Data Platform'; open --resume data_platform would use data_platform/Justice_Garner_Data_Platform_Engineer_2026.pdf`; 0 matched, 0 MV rows kept of 59 unique results. Family-specific query confirmed; no matches for Data Platform in MV today.
- Live default `search` (no args): 2 matched (1 Arc Power, Tapestry); reasons `context_rules:rejected=1, max_required_yoe=4, target_min_base=2, location.include=1`. Same as SRCH-1a baseline.

## Why one Mountain View row fails `location.include` (EarnIn 8335461)

- Search list location for 8335461 contains "Mountain View, CA", so `screen_posts` keeps it.
- `filter_board` → `_judge` fetches the job detail (search rows carry no `content`), then fit uses the detail's `location.name` (board API single field).
- Public board API (`boards-api.greenhouse.io/v1/boards/earnin/jobs/8335461`): `location.name` = "Remote, US". No "Mountain View" → `criteria_unmatched:location.include`.
- Other MV rows checked: detail strings all contain "Mountain View" (EarnIn 8348241 "Mountain View, US"; Juul Labs; IDMe; Nuro; SageSure; Otter; 1 Arc Power; Tapestry). So the mismatch is specific to 8335461.
- Real MV jobs dropped? Yes, in principle: a posting whose list shows Mountain View as an office but whose primary API location is "Remote, US" is dropped. Whether that is a "real Mountain View job" is a judgement: it is remote-eligible per the primary field. Not fixed (investigation only). Option for DO: accept a row when either the list or the detail location names the city (one-line change in `search.py`/`cli.py` path), or keep as is (safer; fewer false positives).

## Disposition

Feeds TASKS.md SRCH-1b (Done), PLAN.md M2 row, README. No DECISIONS edit (coordinator); candidate decision: role-family keyword table is config, not code (D-0xx for Decision Owner to record if wanted).
