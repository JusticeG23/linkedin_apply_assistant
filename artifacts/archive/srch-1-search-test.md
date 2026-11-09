Disposition: SRCH-1a/SRCH-1b outcome in TASKS.md Done. No promotion needed.

# SRCH-1 search test: Greenhouse keyword + location search

Date: 2026-11-08. Scope: research and test only. No source, TASKS, PLAN, or DECISIONS edits. No login, no CAPTCHA, no application forms touched. Requests few and spaced (3 s).

## Verdict

**No** for a logged-out Greenhouse-wide keyword + location search. **Works-with-limits** via the per-board public API, with client-side keyword and location filtering over a seed list of boards.

## 1. Greenhouse job-seeker search (`my.greenhouse.io`)

Request: `GET https://my.greenhouse.io/jobs?query=Software+Engineer&location=Mountain+View%2C+CA` (curl, UA set, no cookies)
- Response: `302` to `https://my.greenhouse.io/jobs/search?query=Software+Engineer&location=Mountain+View%2C+CA`
- Then `406` text/html, empty body, final URL `https://my.greenhouse.io/users/sign_in` (2 redirects).
- Reading: search needs a signed-in session. Logged out = login wall. Not circumvented (no retries with other headers or spoofing, no credentials).
- Browser path: the desktop browser tools were not connected (`browser.disconnected`), so no network inspection of XHR/JSON calls was possible. Unknown whether the search page calls an unauthenticated JSON endpoint. Not found in static HTML (not fetched successfully).
- Pagination, result fields, and rate limits: unverified (no result page reached).

## 2. Terms and robots

- `https://my.greenhouse.io/robots.txt`: `User-agent: *` / `Allow: /` (200).
- `https://job-boards.greenhouse.io/robots.txt`: all `Disallow` lines commented out (200).
- Greenhouse ToS not fetched in this run. Open item for Decision Owner before any scripted search on `my.greenhouse.io`.

## 3. Fallback: per-board public API (works)

Endpoint: `GET https://boards-api.greenhouse.io/v1/boards/{board}/jobs` (no auth, documented list-jobs API). Returns the full list in one response; no pagination observed (`meta.total` equals returned count in all 4 boards checked). No keyword search parameter.

| board | HTTP | total | returned | Mountain View hits | "Software Engineer" in title |
| --- | --- | --- | --- | --- | --- |
| verkada | 200 (286 KB) | 343 | 343 | (San Mateo, CA entries; 0 MV) | 30+ |
| purestorage | 200 (264 KB) | 357 | 357 | 0 | 28 |
| newrelic | 200 (46 KB) | 46 | 46 | 0 | 7 |

Location is free text in `location.name`, e.g. `San Mateo, CA United States`, `Admiralty, Hong Kong`, `Atlanta, Georgia, USA; Austin, Texas, USA; ...`. Match client-side with a case-insensitive substring/token rule (`mountain view`). Expect false negatives for "Bay Area" / "Remote, CA" wording. None of the three seed boards has a Mountain View job right now.

Result fields per job used: `id`, `internal_job_id`, `title`, `location.name`, `absolute_url` (`https://job-boards.greenhouse.io/{board}/jobs/{id}`).

## 4. Does it map to discover/open?

Yes. `absolute_url` is `job-boards.greenhouse.io/{board}/jobs/{id}`, the exact shape `discover` and `open` accept (D-005). `id` is the same numeric job id.

Sample run (one CLI call, output in a tmp dir outside repo):
```
.venv/bin/greenhouse-assistant discover 'https://job-boards.greenhouse.io/verkada/jobs/5215882007' --out <tmp>/discover-verkada.md
exit=0
"343 open jobs on board verkada (listing total 343; 0 prospect and 0 unclassified excluded)"
```
Sample accepted job URL: `https://job-boards.greenhouse.io/verkada/jobs/5215882007` (Senior Software Engineer, Data Platform, from the API list).

`discover` takes one seed URL and lists that board only. It has no keyword or location args. `--filter` applies fit criteria, not keyword/location search.

## Limits

- Logged-out search blocked by sign-in redirect (406). No public Greenhouse-wide search found.
- No cross-company query: each board needs its own API call; need a seed list of board tokens.
- Location is free text; keyword/location filter is client-side only.
- Board list is large (up to ~350 jobs/board); a 20-board sweep = 20 calls, each 50-300 KB. Keep spaced.
- `boards-api` has no documented rate limit in the page used here; 3 s spacing used.

## Recommendation for SRCH-1

1. Do not build against `my.greenhouse.io/jobs/search` (login wall).
2. Build the cheapest path: a seed list of board tokens (`config/seeds.md` has only 3: verkada, purestorage, newrelic), fetch `boards-api.greenhouse.io/v1/boards/{board}/jobs` per board (one request each), filter by title keyword ("Software Engineer") and location ("Mountain View"), emit `absolute_url` rows. Feeds `discover`/`open` unchanged.
3. Per-family presets (SRCH-1 acceptance: family-specific list on a real board) can run on the existing seed boards, but none of the three has a Mountain View SWE role today, so the result will be empty. Need Mountain View-based boards in the seed list before a positive proof.
4. Decision Owner: confirm the seed list (board tokens) and whether client-side location match on "Mountain View" text is enough, or also "Bay Area"/"Remote".

## Blockers / open questions

- Desktop browser not connected: network inspection of the search page's XHR/JSON calls not done. Re-run when browser is available if the search page has a public JSON endpoint worth using.
- Greenhouse ToS not read. Needed before any scripted use of `my.greenhouse.io`. The `boards-api` path is the documented public API.
- Seed board list for Mountain View not yet chosen (needs Decision Owner or a follow-up research task).

## Logged-in search (my.greenhouse.io)

Date: 2026-11-09 (UTC). Decision Owner logged in himself in headed Chrome (persistent profile `~/.config/greenhouse-assistant/chrome-profile`, outside repo). No credentials handled by the agent. Read-only: search and read only; no Apply, save, like, POST, or profile edits. About 12 requests total, 3 s spacing. No CAPTCHA or bot block seen.

### Login
- First attempt (10 min wait) timed out on URL check alone (`sign_in` never left in the poll loop). Retry: session already valid on relaunch; `/jobs` redirects to `/jobs/search`, title `MyGreenhouse`. Login detection now uses page signal (search box/user menu) plus URL, not URL alone.

### Endpoint (captured, XHR)
- `GET https://my.greenhouse.io/jobs/search?query=Software+Engineer&location=Mountain+View%2C+CA` (browser, HTML/Inertia page). Response `application/json`, Inertia payload: `{"component":"jobs","props":{"page","moreResultsAvailable","jobPosts":[...],"trackingData":{...}}}`.
- Pagination: `&page=N` (N = 2..5 tested). Same URL, same Inertia headers.
- Required request headers (tested): `X-Inertia: true`, `X-Inertia-Version: <version from data-page>`, `X-Requested-With: XMLHttpRequest`, `Accept: text/html, application/xhtml+xml`. Missing or stale version returns `409`. CSRF header sent by browser; test used empty value and still got `200`.
- Auth: session cookies only (`_session_id`, `MYGREENHOUSE-XSRF-TOKEN`, `_dd_s`); no bearer token. Browser replay needs cookie jar from the profile.
- HTTP replay without browser: possible only with the logged-in cookies copied out (not done; not recommended — session token handling, and the profile is the safer store).

### Result fields
`id`, `title`, `companyName`, `urlToken` (board token), `publicUrl` (`https://job-boards.greenhouse.io/{board}/jobs/{id}` or a company career domain), `viewJobPath`, `locations` (list), `workType`, `firstPublished`, `payRanges`, `saved`, `appliedAt`.

### Counts (pages 1-5, 5 requests, all 200)
- Results: 60 (5 × 12). Distinct job ids: 54 (5 duplicates across pages).
- Distinct companies: 42.
- Title contains "software engineer": 60 of 60.
- Location "Mountain View": 1 of 60 (EarnIn, Senior Staff Software Engineer, `job-boards.greenhouse.io/earnin/jobs/8348241`). Location is not enforced by the search: most hits are Utrecht, Hyderabad, Toronto, etc.
- `publicUrl` on `job-boards.greenhouse.io/{board}/jobs/{id}` (discover-ready): 43 of 60, 28 distinct boards. Others: EU host `job-boards.eu.greenhouse.io`, or company career domains (`www.pathai.com`, `www.kaseya.com`, etc.) not accepted by `discover`.
- Denylist (`config/denylist.md`, via `denied_by`): 0 hits.
- Sample `discover` (one run, once, no `--filter`): `discover https://job-boards.greenhouse.io/redwoodsoftware/jobs/4405789009` → exit 0, "33 open jobs on board redwoodsoftware". Output in `$TMPDIR/opencode/gh-search/` (outside repo).

### Session persistence
- Browser closed and relaunched with the same profile three times (local 16:32, 16:33 and the paginate run; all UTC 2026-11-09). Each launch reached search without sign-in.

### Verdict: works-with-limits
- Search results are real, paginate, and map to `discover` for ~72% of rows. Keyword works; location does not filter. Logged-in session required.

### Limits
- Location filter ignored: client-side match required on `locations`.
- Duplicates across pages: dedupe by `id`.
- Only 42 companies in 60 rows; still needs per-board `discover` calls for each board.
- Session cookie tied to the account; expires; re-login by Decision Owner when it does.
- Policy: ToS not fully read in this run (Decision Owner approved; read-only). Scripted use stays read-only.

### Recommendation for SRCH-1
1. Build against the Inertia JSON endpoint (`&page=N` with Inertia headers) using the persistent profile via Playwright; read `props.jobPosts`. No CSRF/token handling needed beyond the version header.
2. Client-side filter: title keyword and `locations` text; dedupe by `id`; keep `publicUrl` rows that match `job-boards.greenhouse.io/{board}/jobs/{id}`.
3. Keep `boards-api` seed route (`config/seeds.md`) as fallback if the session expires or Greenhouse blocks.
4. Keep 3 s spacing, cap pages (5), no CAPTCHA handling.
