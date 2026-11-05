# Config history audit

Read-only audit of tracked `config/` blobs across all Git refs (`git log --all`). No values reproduced.

## Findings

- `config/applicant.example.yaml` — populated identifier-like fields: name, phone, location, and work-authorization data. Email field appears example/placeholder-format. Whether other populated fields are synthetic or real cannot be established from repository metadata. Added in `7ed97a3aca090755ae77779322266884f30a5066`.
- `config/criteria.yaml` — salary target, location preferences, and employer/role preferences in committed config. Affected revisions: `d9b7b17622bef90ff97efae026313d8445128a0c`, `2012395cbf7137f48a9349595a4255d73da44300`, `e326d7be22286b70b6cf5aac3310b35d76b44172`, `7ed97a3aca090755ae77779322266884f30a5066`.
- `config/searches.yaml` — location preference in committed config. Affected revisions: `d9b7b17622bef90ff97efae026313d8445128a0c`, `bc22f11212017fd4a63d94539e022b98b3fd9311`, `7ed97a3aca090755ae77779322266884f30a5066`.
- `config/context_rules.yaml` — no user-specific or sensitive fields detected.
- No credentials/secrets detected in tracked config history.

## Requested tracking checks

- `config/applicant.yaml`: never tracked.
- `config/short_answers.yaml`: never tracked.
- `data/`: never tracked.
- Tracked config paths: `config/applicant.example.yaml`, `config/context_rules.yaml`, `config/criteria.yaml`, `config/searches.yaml`.

## History rewrite assessment

Yes, recommend history rewrite before sharing/publishing this history: committed config includes a salary target and applicant-like personal fields. Treat populated applicant fields as sensitive until owner confirms they are synthetic. No rewrite, deletion, checkout, reset, or push was performed.

Disposition: promoted to TASKS.md SEC-1 (safe summary only, no values). Archived pending Decision Owner decision.
