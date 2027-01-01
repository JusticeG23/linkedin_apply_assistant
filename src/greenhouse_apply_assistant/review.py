"""Persistent local review server for the unknowns queue (D-065, D-047). stdlib only.

Binds 127.0.0.1 only. GET / renders the rows needing review (``open``, D-071: no answer, or a
medium/low answer) from
data/unknowns.md, re-read on every request, with a per-start random token embedded in the
page. POST /decisions requires Host and Origin = 127.0.0.1:<port> and the token in the
``X-Review-Token`` header; it saves the decisions to data/review/decisions-<ts>.json and calls
``promote``. The token lives only in memory (new token each start). Nothing is sent to a
hosted service; the page and decisions stay on this machine.
"""

import hmac
import html
import json
import secrets
import socketserver
import sys
import traceback
from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from .promote import PromoteError, promote
from .store import (
    U_ANSWER, U_JOB, U_KEY, U_LABEL, U_NOTE, U_OPTIONS, U_REQUIRED, U_SOURCE, U_STATUS,
    U_TYPE, Files, applications_lookup, confidence, needs_review, parse_rows, row_id, unescape,
)

DEFAULT_PORT = 8765
MAX_BODY = 1 << 20
# (key substring, bank-backed suggestion) for unanswered rows; pre-fills "Change to".
SUGGEST = (
    ("eligible to work in the location", "Yes"),
    ("require visa sponsorship to work in the location", "No"),
    ("expected to work from the office", "Yes"),
    ("do you have us work authorization", "Yes"),
    ("are you willing to work on site", "Yes"),
    ("where did you hear about this position", "LinkedIn"),
    ("your website url", "https://justice-garner.com"),
    ("what is your current location", "Mountain View, CA"),
)
CSP = "default-src 'none'; connect-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'"
CSS = """
body{font:15px/1.45 -apple-system,system-ui,sans-serif;margin:24px;max-width:1100px;color:#1d1d1f}
h1{font-size:22px;margin:0 0 4px}.sub{color:#666;margin-bottom:18px}
.job{border:1px solid #d6d6db;border-radius:8px;margin:0 0 18px;padding:12px 16px}
.job h2{font-size:16px;margin:0 0 4px}.job .url{font-size:12px;word-break:break-all;color:#555}
.tag{display:inline-block;font-size:11px;padding:1px 6px;border-radius:4px;background:#eee;margin-left:6px}
.warn{background:#fff4d6}
table{width:100%;border-collapse:collapse;margin-top:8px;font-size:13px}
th,td{text-align:left;vertical-align:top;border-top:1px solid #ececf0;padding:6px}
th{color:#555;font-weight:600;border-top:none}
td.q{width:30%}code{font-size:12px;background:#f4f4f6;padding:1px 4px;border-radius:3px;word-break:break-all}
.ans{width:24%}.choice label{display:block;white-space:nowrap}
input[type=text]{width:100%;box-sizing:border-box;padding:3px}
.note{color:#555;font-size:12px}
tr.conflict td{background:#ffe3e3}tr.conflict td.q{box-shadow:inset 4px 0 0 #c00}
button{font-size:15px;padding:8px 16px;margin-top:8px}
"""
JS = """
const TOKEN = __TOKEN__;
document.getElementById('queue').addEventListener('click', async function () {
  const items = [];
  // Edits stay on the page: no reload, no re-render. Only the conflict marks are reset per Apply.
  document.querySelectorAll('tr.conflict').forEach(function (tr) { tr.classList.remove('conflict'); });
  document.querySelectorAll('tr[data-id]').forEach(function (tr) {
    const id = tr.getAttribute('data-id');
    const pick = tr.querySelector('input[name="d-' + id + '"]:checked');
    const text = tr.querySelector('input[name="t-' + id + '"]').value.trim();
    let decision = pick ? pick.value : 'skip';
    if (decision === 'change' && !text) decision = 'skip-no-text';
    items.push({id: id, key: tr.getAttribute('data-key'), decision: decision,
                answer: decision === 'change' ? text : ''});
  });
  const status = document.getElementById('status');
  status.style.color = '';
  status.textContent = 'Sending ' + items.length + ' rows...';
  let reply;
  try {
    reply = await fetch('/decisions', {method: 'POST',
      headers: {'Content-Type': 'application/json', 'X-Review-Token': TOKEN},
      body: JSON.stringify({items: items})});
  } catch (err) {
    // No HTTP reply at all (server down, or the browser blocked the request, e.g. CSP).
    status.textContent = 'Not applied: no reply from the server (' + err.message + '); see the server terminal';
    return;
  }
  let data;
  try { data = await reply.json(); } catch (err) {
    status.textContent = 'Not applied: HTTP ' + reply.status + ' with a non-JSON reply';
    return;
  }
  if (!data.ok) {
    // Fail closed: nothing written. Mark the rows named by the server; the page keeps every edit.
    (data.ids || []).forEach(function (id) {
      const tr = document.querySelector('tr[data-id="' + id + '"]');
      if (tr) tr.classList.add('conflict');
    });
    const first = document.querySelector('tr.conflict');
    if (first) first.scrollIntoView({block: 'center'});
    status.style.color = '#a40000';
    status.textContent = 'Not applied: HTTP ' + reply.status + ': ' + data.error +
      ' (your edits are kept; fix the highlighted rows and Apply again)';
    return;
  }
  status.style.color = '';
  status.textContent = 'Applied: ' + JSON.stringify(data.counts) + '. Reloading...';
  setTimeout(function () { location.reload(); }, 2000);
});
"""


def _esc(value: str) -> str:
    return html.escape(value, quote=True)


def _log_exception(where: str, exc: BaseException) -> None:
    """stderr: exception type and innermost frame only (no message, no request body: may hold answers)."""
    frames = traceback.extract_tb(exc.__traceback__)
    loc = f"{Path(frames[-1].filename).name}:{frames[-1].lineno}" if frames else "?"
    sys.stderr.write(f"review: {where} failed: {type(exc).__name__} at {loc}\n")


def pending(files: Files) -> List[Tuple[int, List[str]]]:
    """Rows needing review as (file line, cells), re-read from disk each call."""
    if not files.unknowns.is_file():
        return []
    text = files.unknowns.read_text(encoding="utf-8")
    return [(no, cells) for no, cells in parse_rows(text) if needs_review(cells)]


def _row_html(no: int, cells: Sequence[str]) -> str:
    rid = row_id(no)
    key, label, kind = unescape(cells[U_KEY]), unescape(cells[U_LABEL]), cells[U_TYPE]
    answer, note = unescape(cells[U_ANSWER]), unescape(cells[U_NOTE])
    proposed = bool(answer)
    level = confidence(cells)
    suggestion = "" if proposed else next((a for k, a in SUGGEST if k in key), "")
    warn = " warn" if level != "high" else ""
    options = [o.strip() for o in unescape(cells[U_OPTIONS]).split(" ; ") if o.strip()]
    choices = []
    if proposed:
        choices.append(f'<label><input type="radio" name="d-{rid}" value="confirm" checked> '
                       f'Confirm: <code>{_esc(answer)}</code></label>')
    default_change = bool(suggestion)
    tag = f' <span class="note">(suggested: <code>{_esc(suggestion)}</code>)</span>' if suggestion else ""
    choices.append(f'<label><input type="radio" name="d-{rid}" value="change"'
                   f'{" checked" if default_change else ""}> Change to (text below){tag}</label>')
    choices.append(f'<label><input type="radio" name="d-{rid}" value="skip"'
                   f'{"" if (proposed or default_change) else " checked"}> Skip (stays open)</label>')
    choices.append(f'<label><input type="radio" name="d-{rid}" value="drop"> Drop (remove, not promoted)</label>')
    prefill = _esc(answer if proposed else suggestion)
    option_note = ""
    if options:
        shown = " / ".join(options[:12]) + (" ..." if len(options) > 12 else "")
        option_note = f"; options: {_esc(shown)}"
    return (
        f'<tr data-id="{rid}" data-key="{_esc(key)}">'
        f'<td class="q">{_esc(label)}<div class="note">{_esc(kind)}; required={_esc(cells[U_REQUIRED])}'
        f'{option_note}</div><div class="note">{rid} · key <code>{_esc(key)}</code></div></td>'
        f'<td class="ans">{_esc(answer) if answer else "<i>blank</i>"}'
        f'<div class="note">{_esc(cells[U_SOURCE])} · {_esc(cells[U_STATUS])} · confidence {_esc(level or "none")}</div></td>'
        f'<td class="note{warn}">{_esc(note)}</td>'
        f'<td class="choice">{"".join(choices)}'
        f'<input type="text" name="t-{rid}" value="{prefill}" placeholder="new answer (exact option text for selects)">'
        f"</td></tr>"
    )


def render_page(files: Files, token: str) -> str:
    rows = pending(files)
    groups: Dict[str, List[Tuple[int, List[str]]]] = {}
    for no, cells in rows:
        groups.setdefault(cells[U_JOB], []).append((no, cells))
    with_answer = sum(1 for _, c in rows if unescape(c[U_ANSWER]))
    parts = []
    for url, items in groups.items():
        company, title = applications_lookup(files.applications, url)
        known = (company, title) != ("unknown company", "unknown title")
        meta = (f"{_esc(company)} · {_esc(title)}" if known else
                '<i>not in tracker (title unknown)</i> <span class="tag warn">untracked</span>')
        body = "".join(_row_html(no, cells) for no, cells in items)
        parts.append(
            f'<section class="job"><h2>{meta}</h2><div class="url">{_esc(url)}</div>'
            "<table><thead><tr><th>Question</th><th>Answer</th><th>Source · note</th>"
            f"<th>Decision</th></tr></thead><tbody>{body}</tbody></table></section>"
        )
    if not rows:
        parts.append("<p>No rows need review.</p>")
    head = (
        f'<h1>Unknowns review</h1><div class="sub">{len(rows)} rows need review in data/unknowns.md '
        f"(with an answer {with_answer}, blank {len(rows) - with_answer}). Per row: Confirm, Change to, "
        "Skip (stays open) or Drop. Then Apply once.</div>"
    )
    button = '<button type="button" id="queue">Apply decisions</button> <span id="status"></span>'
    script = JS.replace("__TOKEN__", json.dumps(token))
    return (
        '<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
        f"<title>Unknowns review</title><style>{CSS}</style></head><body>{head}"
        + "".join(parts) + f"<div>{button}</div><script>{script}</script></body></html>\n"
    )


def _decisions_path(files: Files) -> Path:
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    return files.review / f"decisions-{stamp}.json"


class ReviewServer(HTTPServer):
    allow_reuse_address = True

    def __init__(self, port: int, files: Files):
        self.port = port
        self.files = files
        self.token = secrets.token_urlsafe(32)
        super().__init__(("127.0.0.1", port), ReviewHandler)
        self.port = self.server_address[1]  # port 0 = ephemeral (selftest)

    def server_bind(self) -> None:
        # HTTPServer.server_bind does a reverse DNS lookup of the bind address (getfqdn), which
        # can hang. The address is a literal 127.0.0.1, so skip it.
        socketserver.TCPServer.server_bind(self)
        self.server_name = "127.0.0.1"
        self.server_port = self.port


class ReviewHandler(BaseHTTPRequestHandler):
    server: ReviewServer

    def log_message(self, fmt: str, *args: Any) -> None:  # method and path only; never bodies
        sys.stderr.write(f"review: {self.command} {self.path.split('?')[0]}\n")

    def _reply(self, status: int, body: bytes, ctype: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        # connect-src 'self' is required: without it the page's fetch('/decisions') is refused by the browser.
        self.send_header("Content-Security-Policy", CSP)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, payload: Dict[str, Any]) -> None:
        self._reply(status, json.dumps(payload).encode("utf-8"), "application/json")

    def _host_ok(self) -> bool:
        return self.headers.get("Host") == f"127.0.0.1:{self.server.port}"

    def do_GET(self) -> None:
        try:
            if not self._host_ok():
                self._reply(403, b"forbidden", "text/plain; charset=utf-8")
                return
            if self.path.split("?")[0] != "/":
                self._reply(404, b"not found", "text/plain; charset=utf-8")
                return
            page = render_page(self.server.files, self.server.token)
            self._reply(200, page.encode("utf-8"), "text/html; charset=utf-8")
        except Exception as exc:
            _log_exception("GET /", exc)
            self._reply(500, b"internal error", "text/plain; charset=utf-8")

    def do_POST(self) -> None:
        try:
            self._post_decisions()
        except Exception as exc:  # every POST failure gets a JSON reason; the page shows it
            _log_exception("POST /decisions", exc)
            self._json(500, {"ok": False, "error": f"internal error ({type(exc).__name__}); see server log"})

    def _post_decisions(self) -> None:
        if not self._host_ok() or self.headers.get("Origin") != f"http://127.0.0.1:{self.server.port}":
            self._json(403, {"ok": False, "error": "host or origin rejected"})
            return
        if not hmac.compare_digest(self.headers.get("X-Review-Token", ""), self.server.token):
            self._json(403, {"ok": False, "error": "token rejected; reload the page"})
            return
        if self.path != "/decisions":
            self._json(404, {"ok": False, "error": "not found"})
            return
        if self.headers.get("Content-Type", "").split(";")[0].strip() != "application/json":
            self._json(415, {"ok": False, "error": "content type must be application/json"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = -1
        if length < 0 or length > MAX_BODY:
            self._json(413, {"ok": False, "error": "body missing or too large"})
            return
        try:
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            items = body["items"]
            if not isinstance(items, list) or not all(isinstance(i, dict) for i in items):
                raise ValueError("items must be a list of objects")
        except (ValueError, KeyError, TypeError):
            self._json(400, {"ok": False, "error": "bad decisions payload"})
            return
        files = self.server.files
        files.review.mkdir(parents=True, exist_ok=True)
        saved = _decisions_path(files)
        saved.write_text(json.dumps({"items": items}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        try:
            result = promote(items, files)
        except PromoteError as exc:
            self._json(422, {"ok": False, "error": str(exc), "ids": exc.ids, "decisions": saved.name})
            return
        except Exception as exc:  # no answer text in the message
            _log_exception("POST /decisions promote", exc)
            self._json(500, {"ok": False, "error": f"internal error ({type(exc).__name__}); see server log",
                             "decisions": saved.name})
            return
        self._json(200, {"ok": True, "counts": result["counts"], "receipt": result["receipt"],
                         "backup": result["backup"], "decisions": saved.name})


def serve(files: Files, port: int = DEFAULT_PORT, on_ready: Optional[Callable[[str], None]] = None) -> int:
    """Run until interrupted. Prints the URL only; the token is never printed. ``on_ready`` gets the URL once bound."""
    files.review.mkdir(parents=True, exist_ok=True)
    try:
        server = ReviewServer(port, files)
    except OSError as exc:
        print(f"review-server: fail - cannot bind 127.0.0.1:{port} ({type(exc).__name__})", file=sys.stderr)
        return 2
    print(f"review-server: http://127.0.0.1:{port}/ (queue {files.unknowns.name})", flush=True)
    if on_ready is not None:
        on_ready(f"http://127.0.0.1:{server.port}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0

