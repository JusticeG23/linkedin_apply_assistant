"""Build the Lavish review page for pending rows in data/unknowns.md (stdlib only).

Usage: python3 scripts/unknowns_review.py [out.html] [--only U-022,U-023]
       (default data/unknowns-review.html; --only limits rows to the listed IDs)

Reads data/unknowns.md (source of truth) and data/applications.md (job titles). Writes one
HTML page: pending rows (status proposed or unanswered) grouped by job, with per-row
confirm / change / skip controls. Reads and writes no other file. Opens nothing; open the
page with `npx -y lavish-axi <out.html>` (DO side). Promotion is a separate step (runbook 4).
"""
import argparse
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UNKNOWNS = ROOT / "data" / "unknowns.md"
TRACKER = ROOT / "data" / "applications.md"
PENDING = ("proposed", "unanswered")


def split_row(line):
    return [c.strip() for c in re.split(r"(?<!\\)\|", line.strip())][1:-1]


def load_pending():
    """(line_no, cells) for pending rows; line_no is the file line, used as the stable row ID."""
    rows = []
    for no, line in enumerate(UNKNOWNS.read_text(encoding="utf-8").splitlines(), 1):
        cells = split_row(line)
        if len(cells) == 11 and cells[1].startswith("https://") and cells[0] in PENDING:
            rows.append((no, cells))
    return rows


def tracker_jobs():
    """job URL -> 'Company | Title | status' from the tracker, or {} when absent."""
    jobs = {}
    if not TRACKER.is_file():
        return jobs
    for line in TRACKER.read_text(encoding="utf-8").splitlines():
        cells = split_row(line)
        if len(cells) == 7 and cells[3].startswith("https://"):
            jobs[cells[3]] = (cells[1], cells[2], cells[6])
    return jobs


def company_from_url(url):
    m = re.search(r"job-boards\.greenhouse\.io/([^/]+)/", url)
    return m.group(1) if m else "unknown board"


def esc(value):
    return html.escape(value, quote=True)


CSS = """
html,body{background:#fff;color:#1d1d1f}
body{font:15px/1.45 -apple-system,system-ui,sans-serif;margin:24px;max-width:1100px}
h1{font-size:22px;margin:0 0 4px}.sub{color:#666;margin-bottom:18px}
.job{border:1px solid #d6d6db;border-radius:8px;margin:0 0 18px;padding:12px 16px}
.job h2{font-size:16px;margin:0 0 4px}.job .url{font-size:12px;word-break:break-all;color:#555}
.tag{display:inline-block;font-size:11px;padding:1px 6px;border-radius:4px;background:#eee;margin-left:6px}
.warn{background:#fff4d6}
table{width:100%;border-collapse:collapse;margin-top:8px;font-size:13px}
th,td{text-align:left;vertical-align:top;border-top:1px solid #ececf0;padding:6px 6px}
th{color:#555;font-weight:600;border-top:none}
td.q{width:30%}code{font-size:12px;background:#f4f4f6;padding:1px 4px;border-radius:3px;word-break:break-all}
.ans{width:24%}.choice label{display:block;white-space:nowrap}
input[type=text]{width:100%;box-sizing:border-box;padding:3px}
.note{color:#555;font-size:12px}
button{font-size:15px;padding:8px 16px;margin-top:8px}
"""

JS = """
document.querySelector('form').addEventListener('submit', function (ev) {
  ev.preventDefault();
  var items = [];
  document.querySelectorAll('tr[data-id]').forEach(function (tr) {
    var id = tr.getAttribute('data-id');
    var pick = tr.querySelector('input[name="d-' + id + '"]:checked');
    var text = tr.querySelector('input[name="t-' + id + '"]').value.trim();
    var decision = pick ? pick.value : 'skip';
    if (decision === 'change' && !text) decision = 'skip-no-text';
    items.push({id: id, key: tr.getAttribute('data-key'), landing: tr.getAttribute('data-landing'),
                decision: decision, answer: decision === 'change' ? text : ''});
  });
  var summary = {confirm: 0, change: 0, skip: 0, 'skip-no-text': 0};
  items.forEach(function (i) { summary[i.decision] = (summary[i.decision] || 0) + 1; });
  if (window.lavish && window.lavish.queuePrompt) {
    window.lavish.queuePrompt('Apply these unknowns decisions: promote confirm and change rows to config/answers.md (basic) or config/short_form_answers.md (free response) per the answer-bank runbook; delete promoted and skipped rows from data/unknowns.md; account for every ID in the receipt.',
      {tag: 'unknowns-review', text: 'Unknowns review: ' + JSON.stringify(summary), element: ev.target, data: {items: items}});
  }
  document.getElementById('status').textContent = 'Queued ' + items.length + ' rows: ' + JSON.stringify(summary);
});
"""


# (key substring, bank-backed suggestion) for unanswered rows; pre-fills "Change to" so DO only confirms.
SUGGEST = (
    ("eligible to work in the location", "Yes"),
    ("require visa sponsorship to work in the location", "No"),
    ("expected to work from the office", "Yes"),
    ("i identify my gender as", "I don't wish to answer"),
    ("i identify my sexual orientation as", "I don't wish to answer"),
    ("do you have us work authorization", "Yes"),
    ("are you willing to work on site", "Yes"),
    ("where did you hear about this position", "LinkedIn"),
    ("your website url", "https://justice-garner.com"),
    ("what is your current location", "Mountain View, CA"),
)


def row_html(no, cells):
    _, job, _id, key, label, kind, required, options, answer, source, note = cells
    rid = f"U-{no:03d}"
    proposed = cells[0] == "proposed" and bool(answer)
    sug = "" if proposed else next((a for k, a in SUGGEST if k in key), "")
    warn = " warn" if ("low" in note.lower() or "validator=" in note) else ""
    choices = []
    if proposed:
        choices.append(f'<label><input type="radio" name="d-{rid}" value="confirm" checked> Confirm: <code>{esc(answer)}</code></label>')
    default = "" if (proposed or sug) else " checked"
    sug_tag = f' <span class="note">(suggested from bank: <code>{esc(sug)}</code>)</span>' if sug else ""
    choices.append(f'<label><input type="radio" name="d-{rid}" value="change"{" checked" if sug else ""}> Change to (text below){sug_tag}</label>')
    choices.append(f'<label><input type="radio" name="d-{rid}" value="skip"{default}> Skip (not promoted)</label>')
    opts = [o.strip() for o in options.split(";") if o.strip()] if options else []
    dl = ""
    if opts:
        dl = f'<datalist id="opt-{rid}">' + "".join(f'<option value="{esc(o)}">' for o in opts) + "</datalist>"
    prefill = esc(answer) if proposed else esc(sug)
    return (
        f'<tr data-id="{rid}" data-key="{esc(key)}" data-landing="answers.md: {esc(key)}">'
        f'<td class="q">{esc(label)}<div class="note">{esc(kind)}; required={esc(required)}'
        f'{"; options: " + esc(" / ".join(opts[:12])) + (" ..." if len(opts) > 12 else "") if opts else ""}</div>'
        f'<div class="note">{rid} · key <code>{esc(key)}</code></div></td>'
        f'<td class="ans">{esc(answer) if answer else "<i>blank</i>"}'
        f'<div class="note">{esc(source)} · {esc(cells[0])}</div></td>'
        f'<td class="note{warn}">{esc(note)}</td>'
        f'<td class="choice">{"".join(choices)}'
        f'<input type="text" name="t-{rid}" value="{prefill}" list="opt-{rid}" placeholder="new answer (exact option text for selects)">'
        f'{dl}</td></tr>'
    )


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?", default=str(ROOT / "data" / "unknowns-review.html"))
    ap.add_argument("--only", default="", help="comma list of row IDs (U-<line>) to include")
    args = ap.parse_args(argv[1:])
    out = Path(args.out)
    rows = load_pending()
    if args.only:
        wanted = {x.strip() for x in args.only.split(",") if x.strip()}
        rows = [(no, c) for no, c in rows if f"U-{no:03d}" in wanted]
    tracked = tracker_jobs()
    groups = {}
    for no, cells in rows:
        groups.setdefault(cells[1], []).append((no, cells))
    counts = {s: sum(1 for _, c in rows if c[0] == s) for s in PENDING}
    parts = []
    for url, items in groups.items():
        if url in tracked:
            company, title, status = tracked[url]
            meta = f'{esc(company)} · {esc(title)} <span class="tag">tracker: {esc(status)}</span>'
        else:
            meta = f'{esc(company_from_url(url))} · <i>not in tracker (title unknown)</i> <span class="tag warn">untracked</span>'
        body = "".join(row_html(no, c) for no, c in items)
        parts.append(
            f'<section class="job"><h2>{meta}</h2><div class="url"><a href="{esc(url)}">{esc(url)}</a></div>'
            f'<table><thead><tr><th>Question</th><th>Proposed / answer</th><th>Source · note</th>'
            f'<th>Decision</th></tr></thead><tbody>{body}</tbody></table></section>'
        )
    head = (
        f'<h1>Unknowns review</h1><div class="sub">{len(rows)} pending rows from data/unknowns.md '
        f'(proposed {counts["proposed"]}, unanswered {counts["unanswered"]}). '
        'Per row: Confirm (proposals), Change to (text), or Skip. Then Queue decisions once.</div>'
    )
    form = (
        '<form data-lavish-question="unknowns-review">' + "".join(parts)
        + '<button type="submit">Queue decisions</button> <span id="status"></span></form>'
    )
    doc = (
        '<!doctype html><html data-lavish-annotate="off"><head><meta charset="utf-8">'
        f'<title>Unknowns review</title><style>{CSS}</style></head><body>{head}{form}'
        f'<script>{JS}</script></body></html>\n'
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    print(f"wrote {out} ({len(rows)} pending: proposed {counts['proposed']}, unanswered {counts['unanswered']})")


if __name__ == "__main__":
    main(sys.argv)
