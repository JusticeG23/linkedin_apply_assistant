Disposition: FRM-1 outcome in TASKS.md Done. No promotion needed.

# FRM-1 findings (2026-11-08)

Status: Done (2026-11-08). Multi-select proven live; radio and native-select not observed on any Greenhouse hosted form, not implemented; reopen if one appears.

## Per type

| type | result | evidence |
| --- | --- | --- |
| multi-select (`multi_value_multi_select`, rendered as checkbox group `name="question_N[]"`) | Fills and reads back: `how did you hear about twilio: ok`; required-empty drops by one | Twilio 8249615 (`open --headless`, temp bank row, removed) |
| radio (`multi_value_single_select` rendered as `input[type=radio]`) | Not found | Playwright DOM sweep of ~150 live hosted forms (first 2-4 jobs each, ~60 boards: verkada, figma, vercel, duolingo, lyft, twilio, robinhood, gusto, reddit, cloudflare, discord, zscaler, ...). Every single-select rendered as react-select combobox (`role=combobox`). Server HTML sweep (job-boards and boards domains, 200 jobs) found no radio/select markup. |
| native select (`<select>`) | Not found | Same sweeps; `country`/`State` on newrelic are comboboxes, not `<select>`. |

Single-selects (sponsorship, EEO) render as comboboxes; code handles them already.

## Code change

- `fill.py::_single`: numeric DOM ids (Twilio combobox ids `75375` etc.) made `page.locator('#75375')` throw SyntaxError and abort `open`. Now uses `[id="..."]` for ids starting with a digit. Verified: Twilio run completes.

## Notes

- Greenhouse boards.greenhouse.io / job-boards rate-limit (CloudFront "ERROR: request could not be satisfied") after bursts; sleep ~2 min and retry.
- Airbnb, Samsara, Mongo, Elastic, Okta, Cockroach, Instacart, Asana, Brex, Coinbase, Lyft redirect off-Greenhouse or no form; Lyft/Brex/Coinbase timed out.
- `data/applications.md` and `data/unknowns.md` got test rows (gitignored).
- Next: find a Greenhouse form with radio or `<select>` (Decision Owner test case), then add radio and native-select branches in `fill.py` (`_write`/`_read`, `page_question` kinds).
