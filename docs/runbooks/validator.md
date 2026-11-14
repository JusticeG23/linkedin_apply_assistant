# Validator runbook

Quality pass on agent proposals, free-response substitution marks, and the submit-gate pointer. Decisions: D-041 (folded into D-044), D-044, D-045, D-050, D-055 (folded into D-045). Answer sources and queue: `answer-bank.md`.

## 1. Quality pass (D-044, D-045)

- When: after the loop's last `open` run for a job. Scope: every `proposed` row for that job URL with no `validator=` mark. Re-run only for new `proposed` rows.
- Not a submit gate (D-045). Result never decides submit.
- Model: `opencode/claude-sonnet-5-5`, set explicitly on the subagent call (subagents default to Haiku). One validator per job. Text reply only; the orchestrator writes `data/unknowns.md`.
- Input: sanitized resume only, plus the job title and company from this job's row in `data/applications.md` (not the URL slug). No profile facts, no `config/applicant.yaml`, no other jobs' rows. Never send IDs, payment details or passwords.
- Conditional question (answer depends on an earlier question on the same form): give `depends=<earlier question label>: <its answer>`; `none` if not conditional.

Sanitizer (resume text; contact lines dropped; street and suite/apt lines kept per D-050; prints counts only). Source: family `resume.md` (no PDF text extractor installed). Output is outside the repo; delete after the run.

```sh
python3 - ~/Documents/resume/role_family_build/<family>/resume.md "${TMPDIR%/}/opencode/resume-sanitized.md" <<'PY'
import re, sys
P = [r"[\w.+-]+@[\w-]+(\.[\w-]+)+", r"(\+\d{1,3}[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}",
     r"https?://|www\.|\b[\w-]+\.(com|io|dev|net|org|ai)\b"]
kept = []; drop = 0
for line in open(sys.argv[1], encoding="utf-8"):
    if any(re.search(p, line) for p in P): drop += 1
    else: kept.append(line)
open(sys.argv[2], "w", encoding="utf-8").writelines(kept)
print(f"kept {len(kept)} dropped {drop}", file=sys.stderr)
PY
```

Brief (fill `<...>`):

```
Validate proposed form answers for one job. Read the resume at <sanitized path>; it is the only background. Do not edit files. Do not ask questions.
Job: <title> at <company>, <job url>.
Per row: result accept (correct, supported by resume or basis), revise (fixable: wording, option text, or fact from resume; give full revised answer), or flag (unsupported, contradicted, or sensitive with no fact).
Rows:
- id=<id> | question=<label> | type=<type> | options=<options or none> | answer=<answer> | basis=<note> | depends=<earlier question: answer, or none>
Reply one line per row: <id> | accept|revise|flag | <reason, no pipes, max 15 words> | <revised answer, or -, no pipes>
```

Recording (orchestrator, `data/unknowns.md` rows only):
- Notes separate fields with `;`, never `|` (table delimiter). Reasons: no `|`.
- Append to `note`: `; validator=accept - <reason>`, `; validator=revised - <reason>` or `; validator=flag - <reason>`.
- `revise`: replace `answer` with the revised answer; mark `validator=revised`. `status` stays `proposed`.
- `flag`: `answer` unchanged; `status` stays `proposed`.
- Counts (accept, revised, flag per job) in chat only.

## 2. Free-response substitution review (D-055, folded into D-045 cond. 3)

- When: before the submit gate, for each tailored free-response row (`source=agent`, from a `### Q:` header match, no `validator=` mark). Marked rows are skipped.
- Reviewer: the Coordinator, or a validator subagent with explicit model `opencode/claude-sonnet-5-5`. Input per row only: question, source answer (matched header, from `config/short_form_answers.md`), tailored answer, job title and company. Returns text only; the orchestrator writes the mark. The reviewer never edits `config/short_form_answers.md`.
- Output per row:
  - `substitution`: the tailored answer differs from the source only by company name, job title or role name, team or product name, or a role field swap (e.g. "full stack" to "data engineering").
  - `generated`: any other change, including added, removed or reworded claims or sentences, or no header match. Unsure: `generated`.
- Recording: append `; validator=substitution - <swap, max 10 words>` or `; validator=generated - <reason, max 10 words>` to `note`. No `|`. A row with no mark counts as generated.
- Fuzzy bank fills (`ok~bank`, D-045 cond. 4(i), amended by D-064): a reviewer `validator=substitution` mark also clears the fuzzy fill, so it counts as bank. A `generated` mark, or no mark, does not. DO can also clear it by making the question an exact key or alias in `config/answers.md` (cond. 4(ii)). Open: where the mark is written for a fuzzy fill that has no `unknowns.md` row (see report).

## 3. Submit gate (pointer)

Submit is not implemented (D-017, SUB-1). The conditions are in D-045 (as amended by D-064) only; do not restate them here. Validator marks feed them: `validator=generated` or an unmarked tailored row, a `proposed` row, or an uncleared fuzzy fill blocks submit. The quality pass result does not decide submit.
