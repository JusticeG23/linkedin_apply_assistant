"""Logged-in my.greenhouse.io search (SRCH-1a, D-031). Read-only.

A Playwright persistent Chrome profile supplies the session (the user logs in
in the open window; the agent never handles credentials). Results come from the
Inertia JSON endpoint ``/jobs/search?query=&location=&page=N``. Location is
filtered server-side (picker params, radius) and decided by fit on the listed
locations (``config/criteria.yaml``). Nothing here applies,
saves, likes, or submits.
"""

import json
import re
import sys
import time
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

from .client import GreenhouseJob
from .discovery import SearchResult

SEARCH_URL = "https://my.greenhouse.io/jobs/search"
PROFILE_DIR = Path.home() / ".config" / "greenhouse-assistant" / "chrome-profile"
REQUEST_GAP_SECONDS = 3.0
LOGIN_WAIT_SECONDS = 600.0
LOGIN_POLL_SECONDS = 5.0
# Location params the my.greenhouse.io location picker sends (captured live
# 2026-11-08: picked "Mountain View, California, United States" in the UI; the
# XHR was GET /jobs/search with these). Plain `location=` text is ignored by the
# server. lat/lon make the server filter (radius; neighbours come back and are
# judged by criteria.yaml allowed_locations).
_MOUNTAIN_VIEW_PARAMS = {
    "location": "Mountain View, California, United States",
    "lat": "37.413921",
    "lon": "-122.085078",
    "location_type": "locality",
    "country_short_name": "US",
    "state_short_name": "CA",
}
SUPPORTED_LOCATIONS = {"Mountain View, CA": _MOUNTAIN_VIEW_PARAMS}
_HOSTED_URL = re.compile(r"^https://job-boards\.greenhouse\.io/([^/?#]+)/jobs/(\d+)$")


class SearchError(ValueError):
    """Search could not run; message is safe to print."""


def _search_version(page: Any) -> Optional[str]:
    """Inertia asset version when the page is the signed-in search results page."""
    if "/jobs/search" not in page.url or page.locator("[data-page]").count() == 0:
        return None
    try:
        data = json.loads(page.get_attribute("[data-page]", "data-page") or "{}")
    except ValueError:
        return None
    if not isinstance(data, Mapping) or data.get("component") != "jobs":
        return None
    version = data.get("version")
    return version if isinstance(version, str) and version else None


def _wait_for_login(page: Any, search_url: str, login_wait: float = LOGIN_WAIT_SECONDS) -> str:
    """Poll the open window until the user has logged in (10 min max; 0 = no wait, unattended)."""
    if login_wait <= 0:
        raise SearchError("login needed: sign in to my.greenhouse.io in the search profile")
    print(
        "log in in the open window (up to 10 min); the agent does not enter credentials",
        flush=True,
    )
    start = time.monotonic()
    deadline = start + login_wait
    last_nav = float("-inf")
    last_status = start
    while time.monotonic() < deadline:
        time.sleep(LOGIN_POLL_SECONDS)
        now = time.monotonic()
        # Re-open the search page at most once a minute, so a login/2FA page is not reloaded every poll.
        if "my.greenhouse.io" in page.url and "sign_in" not in page.url and now - last_nav >= 60:
            last_nav = now
            try:
                page.goto(search_url, wait_until="domcontentloaded")
            except Exception:
                continue
        version = _search_version(page)
        if version:
            print("search window: signed in, results page found; reading results", file=sys.stderr, flush=True)
            return version
        if now - last_status >= 60:
            last_status = now
            print(
                f"search window: waiting for sign-in ({int(deadline - now)}s left); "
                f"now at {_page_hint(page)}",
                file=sys.stderr,
                flush=True,
            )
    raise SearchError("login not completed within 10 minutes")


def _page_hint(page: Any) -> str:
    """Path and Inertia component name only (no query string, no page data) for status lines."""
    try:
        path = urlsplit(page.url).path or "/"
        component = None
        if page.locator("[data-page]").count():
            data = json.loads(page.get_attribute("[data-page]", "data-page") or "{}")
            if isinstance(data, Mapping) and isinstance(data.get("component"), str):
                component = data["component"]
        return f"{path} (component {component or 'none'})"
    except Exception:
        return "unknown page"


def family_key(name: str) -> str:
    """Compare family names loosely: case, and "_" equals space ("data_platform" = "data platform")."""
    return " ".join(name.replace("_", " ").casefold().split())


def load_role_families(path: Path) -> Dict[str, str]:
    """``config/role_families.md`` table rows (``| family | keywords |``) as {family_key: keywords}."""
    if not path.is_file():
        return {}
    families: Dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if not line.strip().startswith("|") or len(cells) != 2 or not all(cells):
            continue
        if family_key(cells[0]) == "family" or set(cells[0]) <= {"-", ":"}:
            continue
        families[family_key(cells[0])] = cells[1]
    return families


def location_params(location: str) -> Dict[str, str]:
    """Server location params for a supported --location (only Mountain View, CA for now)."""
    key = " ".join(location.split())
    if key not in SUPPORTED_LOCATIONS:
        raise SearchError(
            f"--location {location!r} not supported; use 'Mountain View, CA' "
            "(other cities need the location-picker params, SRCH-1b)"
        )
    return dict(SUPPORTED_LOCATIONS[key])


def fetch_search_posts(
    query: str, location: Mapping[str, str], pages: int, login_wait: float = LOGIN_WAIT_SECONDS
) -> List[Dict[str, Any]]:
    """Up to ``pages`` search pages, deduped by job id, in result order."""
    from playwright.sync_api import sync_playwright

    params = {"query": query, **location}
    search_url = f"{SEARCH_URL}?" + urlencode(params)
    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    posts: List[Dict[str, Any]] = []
    seen = set()
    with sync_playwright() as playwright:
        try:
            context = playwright.chromium.launch_persistent_context(
                str(PROFILE_DIR),
                channel="chrome",
                headless=False,
                viewport={"width": 1280, "height": 900},
            )
        except Exception as exc:
            if "existing browser session" in str(exc):
                # Usually an earlier `search` still running or stopped (Ctrl-Z) holds this profile.
                raise SearchError(
                    "search profile in use by another Chrome (an earlier search is still open or "
                    "stopped; close its window or find it with ps and kill it)"
                ) from None
            raise
        try:
            page = context.pages[0] if context.pages else context.new_page()
            page.goto(search_url, wait_until="domcontentloaded")
            page.wait_for_load_state("networkidle")
            version = _search_version(page) or _wait_for_login(page, search_url, login_wait)
            headers = {
                "X-Inertia": "true",
                "X-Inertia-Version": version,
                "X-Requested-With": "XMLHttpRequest",
                "Accept": "text/html, application/xhtml+xml",
            }
            for number in range(1, pages + 1):
                if number > 1:
                    time.sleep(REQUEST_GAP_SECONDS)
                query_params = dict(params, page=number) if number > 1 else params
                response = context.request.get(
                    f"{SEARCH_URL}?" + urlencode(query_params), headers=headers
                )
                if response.status != 200:
                    raise SearchError(f"search page {number} returned HTTP {response.status}")
                payload = response.json()
                props = payload.get("props") if isinstance(payload, Mapping) else None
                if not isinstance(props, Mapping):
                    raise SearchError(f"search page {number} returned unexpected JSON (no props object)")
                job_posts = props.get("jobPosts") or []
                if not isinstance(job_posts, list):
                    raise SearchError(f"search page {number} returned unexpected jobPosts (not a list)")
                for post in job_posts:
                    if isinstance(post, Mapping) and post.get("id") not in seen:
                        seen.add(post.get("id"))
                        posts.append(dict(post))
                if not props.get("moreResultsAvailable"):
                    break
        finally:
            # Always close the search window, on success, login timeout, or error.
            print("search window: closing", file=sys.stderr, flush=True)
            context.close()
    return posts


def _job_id(value: Any) -> Optional[int]:
    if isinstance(value, bool) or not isinstance(value, (int, str)):
        return None
    text = str(value).strip()
    return int(text) if text.isdigit() and int(text) > 0 else None


def screen_posts(posts: Sequence[Mapping[str, Any]]) -> Tuple[List[SearchResult], int]:
    """Keep rows with a job-boards URL. Location is decided later by fit (criteria.yaml).

    Returns (one SearchResult per kept row, dropped not-hosted count).
    """
    results: List[SearchResult] = []
    not_hosted = 0
    for post in posts:
        url = str(post.get("publicUrl") or "").strip()
        match = _HOSTED_URL.match(url)
        job_id = _job_id(post.get("id"))
        if match is None or job_id is None or int(match.group(2)) != job_id:
            not_hosted += 1
            continue
        locations = [loc.strip() for loc in post.get("locations") or [] if isinstance(loc, str)]
        board = match.group(1)
        company = str(post.get("companyName") or "").strip() or None
        title = str(post.get("title") or "").strip()
        candidate = GreenhouseJob(
            board_token=board,
            job_id=job_id,
            job_url=url,
            questions=(),
            payload={
                "title": title,
                "company_name": company,
                "location": {"name": "; ".join(locations)},
            },
        )
        results.append(
            SearchResult(
                board_token=board,
                company=company,
                candidates=(candidate,),
                total=1,
                prospects=0,
                unclassified=0,
            )
        )
    return results, not_hosted
