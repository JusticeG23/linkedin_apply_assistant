# Discovery runbook

Find jobs: `discover` (seed board, public API, no login), `search` (logged-in my.greenhouse.io, read-only), and the families, gates, caps and lists they use. Decisions: D-029, D-031, D-032, D-033, D-038, D-060. Prefill after discovery: `prefill.md`.

## 1. Commands

```sh
# Public board listing from a seed URL (no login). Plain form lists denylisted boards (D-038).
.venv/bin/greenhouse-assistant discover 'https://boards.greenhouse.io/{board}/jobs/{id}' [--out data/discover-{board}.md]

# Same, keeping only fit-passing, non-denylisted jobs, at most --limit N matches
.venv/bin/greenhouse-assistant discover 'https://boards.greenhouse.io/{board}/jobs/{id}' --filter [--limit N] [--max-read N] [--out PATH]

# Logged-in search on my.greenhouse.io (read-only; needs your login once)
.venv/bin/greenhouse-assistant search [--query Q] [--family NAME] [--location "Mountain View, CA"] \
  [--pages N] [--limit N] [--max-read N] [--out PATH] [--resume-root PATH]

# Unattended: search (as above), then headed prefill of the matches. Never submits. See prefill.md.
.venv/bin/greenhouse-assistant run --family data_platform [--resume NAME] [--limit N] [--max-read N] [--pages N]
```

`discover --filter` and `search` apply the same fit path. `discover` (plain) is listing only and applies nothing.

## 2. Search query and family

- Default query "Software Engineer". `--query` overrides the keywords.
- `--family NAME`: a subdirectory of the resume root (`~/Documents/resume/role_family_build`, or `--resume-root` / `$RESUME_ROOT`). Keywords come from `config/role_families.md` (one row per family). A family with no row is refused; add the row, do not guess.
- `--family list` prints the families and their rows. The run prints which PDF `open --resume NAME` would use.
- `run --resume NAME` defaults to the family name.

## 3. Gates

- Role gate (D-032): title must contain an `allowed_role_terms` entry (casefold; punctuation and `_` as spaces; substring) and no `reject_role_terms` entry. Misses show `criteria_unmatched:role.include`; missing title shows `metadata_missing:role.include`. With `--family`, that family's keywords count as extra allowed title terms for that run only.
- Location (D-031): `search` uses the server's radius search around Mountain View; the client does not drop rows by city. `config/criteria.yaml` `allowed_locations` and `hybrid_allowed_locations` decide location through fit. For `search` rows, fit sees the listed locations together with the board's primary location. `discover --filter` uses the board API location only.
- Only "Mountain View, CA" is supported. The server ignores plain `location=` text; the site's picker sends `location` plus `lat`, `lon`, `location_type`, `country_short_name`, `state_short_name` (captured 2026-11-08). Other cities need the same params from a geocode lookup (SRCH-1b, not built).
- Denylist (D-060): `config/denylist.md`. `discover --filter` rejects denylisted boards; `search` refuses denylisted companies without a read; `open` refuses before any browser action. A missing company name is refused, not skipped.
- Fit rules: `config/criteria.yaml` (git-excluded locally, `.git/info/exclude`), `config/context_rules.yaml`. Unknown active filters fail closed (D-009).

## 4. Caps and summary

Caps and their defaults: `config/guardrails.yaml` (`max_read`, `max_prefill`, `max_pages`; comments there). CLI flags `--max-read`, `--limit`, `--pages` override one run.

- Reading stops at `max_read` or as soon as `max_prefill` matches are found, whichever first. Denylisted postings are not read.
- `search` paces requests about 3 s apart; `max_pages` pages of about 12 jobs each.
- Each run ends with a summary such as `read 10/10 (max_read), matched 2, shown 2 (max_prefill 5), stopped: max_read`. `stopped` is `max_read`, `max_prefill`, or `exhausted`.

## 5. Login (search)

- Uses a persistent Chrome profile at `~/.config/greenhouse-assistant/chrome-profile` (outside repo; never DO's normal profile). If the window shows sign-in, DO logs in there; the tool waits up to 10 minutes, then closes the window and stops with `login not completed` (it does not continue without results). Status lines on stderr show `waiting for sign-in` / `results page found` / `closing`.
- The tool never reads or stores the password or email code. No CAPTCHA or bot-block circumvention; stop and report (D-031).
- `search` never applies, saves or submits. Fallback when login fails: `discover` (seed board, public API).
- `run` with login needed: no wait; prints `login needed`, exit 2, row note `login needed`.

## 6. Config files (data only)

- `config/guardrails.yaml`: caps (tracked).
- `config/role_families.md`: family search keywords (tracked; no personal data).
- `config/denylist.md`: one `- Company` line each; optional `(alias)`.
- `config/seeds.md`: seed board URLs for `discover` (canonical `job-boards.greenhouse.io`; `my.greenhouse.io` links are normalized).
- `config/criteria.yaml`, `config/context_rules.yaml`: fit rules.
