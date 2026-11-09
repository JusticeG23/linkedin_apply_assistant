# SUB-2: Greenhouse security code via Gmail (`one`)

Status: PARTIAL (retry 2026-11-09). Node and connection now OK. Action IDs and sender/subject patterns found. Regex test NOT run: no recent security-code email (freshness window 1 h empty). Code-extraction pass/fail pending a real submit-triggered email.

Refs: D-042 (approval, restrictions), D-040 (submit gate), D-026 (assumption), TASKS.md SUB-2.

## Availability (checked 2026-11-09, retry)

- Node: `v26.13.0` (meets `>=26.12.1`). `one` at `/opt/homebrew/bin/one`.
- `one --agent connection list`: gmail `state: operational`, `access: {policy: "full", level: "full"}`, `accessSource: "server"`.
  - Connection key: `live::gmail::default::eaff0c42e9464af3a8bb52de3784192d`
  - Note: server access is FULL, not read-only. D-042 read-only limit is enforced by worker discipline only (use list/get actions only). Decision Owner may want a read-only connection or `one config` limit.

## Actions (from `one --agent actions find gmail "list messages" gmail "get message" --task "read a verification email code" --ai-model claude-haiku-5-5`)

- List: `conn_mod_def::GGSNOTZxFUU::ZWXBuJboTpS3Q_U06pF8gA` "List and View Read or Unread Emails", `POST /v1/gmail/get-emails`. Body: `connectionKey` (required), `query`, `numberOfEmails` (1-100), `format` (`full`|`metadata`|`minimal`), `label`, `includeSpamTrash`. Response: `response.emails[]` with `sender`, `subject`, `time`, `internalDate`, `messageId`, `body`, `snippet`.
- Get (alternative, not used): `conn_mod_def::GJ3ocvMGOS8::D__3BgQSSzWtDUoOqLuX2A` "Get a User's Gmail Message", `GET /gmail/v1/users/{userId}/messages/{id}`. Only needed if list action returns no body; the list action already includes body.
- Runner-up for list not used: `conn_mod_def::GGSNlnppgZ0::qk3CudDWTVKPY7hpPVCqLQ` (threads).

## Commands (exact, as run)

```bash
CK=live::gmail::default::eaff0c42e9464af3a8bb52de3784192d
one --agent actions execute gmail conn_mod_def::GGSNOTZxFUU::ZWXBuJboTpS3Q_U06pF8gA $CK \
  -d "{\"connectionKey\":\"$CK\",\"query\":\"from:greenhouse newer_than:14d\",\"numberOfEmails\":10,\"format\":\"metadata\"}"
```
Note: `connectionKey` must be in `-d` body too; omitting it returns `Validation failed: missing required parameters`. Response JSON is under `.response`.

Freshness probe (target query, metadata only):
```bash
one --agent actions execute gmail conn_mod_def::GGSNOTZxFUU::ZWXBuJboTpS3Q_U06pF8gA $CK \
  -d "{\"connectionKey\":\"$CK\",\"query\":\"from:greenhouse-mail.io subject:\\\"Security code\\\" newer_than:1h\",\"numberOfEmails\":1,\"format\":\"metadata\"}"
```
Result: `totalFound: 0`.

Temp outputs deleted after reading. Only metadata fields (sender, subject, time) were printed; bodies never printed or stored.

## Sender / subject patterns (metadata only, last 14 d, 2 hits)

- Sender: `Greenhouse <no-reply@us.greenhouse-mail.io>`. Subject: `Security code for your application to <Company>`. Date: `Thu, 05 Nov 2026 21:56:07 +0000` (4 days old, outside 1 h window).
- Other Greenhouse sender seen (not security code): `MyGreenhouse <notifications@us.greenhouse-jobs.com>`.
- Query therefore: `from:greenhouse-mail.io subject:"Security code"`. Query `from:greenhouse` alone also matches both senders.

## Query, freshness, retry (for submit step)

- Query: `from:greenhouse-mail.io subject:"Security code for your application" newer_than:1h`, `numberOfEmails: 1`, `format: "metadata"` for id lookup, then `format: "full"` for the single `messageId` (or use the list action `body` if it includes it; verify on first real run without printing).
- Freshness: `internalDate` (ms) within 1 h of submit start. Reject older.
- Retry: every 5 s, up to 90 s total. No match after 90 s -> fail closed (no submit). Multiple matches -> newest only (`newer_than` plus `numberOfEmails:1` returns newest first).

## Regex (CANDIDATE, unverified)

Code shape unknown (no body read). Candidate, applied in-process only, scoped after a "security code" phrase:
`/security code[\s\S]{0,200}?\b([A-Za-z0-9]{6,10})\b/i`
Verify on a real message: print length only (`match[1].length`), pass if match found and length in 6-10. Adjust regex after one real sample (length/shape only).

## Test (pending)

Not run: no security-code email in the last 1 h, and the only one in 14 d is 4 days old (outside freshness window; not read for body, per D-042 "newest matching" and freshness).
Steps to test when a submit triggers one (only when D-040 gate passes, or with DO approval for a test send):
1. Trigger Greenhouse security code (start an application on a test job form, submit to trigger the email). Note time T.
2. Within 90 s of T, run the freshness probe above; expect `totalFound: 1`.
3. Fetch the message (`format: "full"`), apply candidate regex in a `node -e` one-liner that prints ONLY `code length` and `PASS|FAIL`. Do not echo the code or the body. Discard the in-memory value.
4. Record: date, length, PASS/FAIL, regex version. Delete any temp files.

## Scopes and safety (D-042)

- Read actions only (list / get). No send, delete, label, modify, or other mailbox reads.
- Server reports `full` access on this connection; the constraint is procedural, not enforced by One. Flag to DO.
- Code never stored, logged, or printed; used once, then discarded.

## Blockers / open items

1. No recent security-code email to test extraction; regex unverified until a real trigger (see Test steps).
2. Connection access is `full`; D-042 read-only limit is not server-enforced. DO decision: keep as is, or restrict via `one config` / reconnect read-only.
3. Code shape (length, charset) unknown until first real sample.

## Next steps

1. DO: decide on connection access (item 2).
2. At next real Greenhouse submit trigger (or DO-approved test send), run Test steps; record length-only PASS/FAIL here.
3. Coordinator: mark SUB-2 Done in TASKS.md only after step 2 passes.
