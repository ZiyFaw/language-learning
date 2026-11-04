# API and canonical state

Run from repository root with Python3.12 and the committed uv lock:

```sh
uv sync --frozen
# Start PostgreSQL and local object storage using repository compose instructions.
uv run alembic -c services/api/alembic.ini upgrade head
uv run python -m services.api.app.seed --demo
uv run uvicorn services.api.app.main:app --host 127.0.0.1 --port 8000
uv run python -m services.workers
```

Configuration: `DATABASE_URL`, `APP_ENV`, `AUTH_MODE`, `DEMO_CONTENT`, `OIDC_ISSUER`, `OIDC_AUDIENCE`, `OIDC_JWKS_URL`, `MEDIA_BUCKET`, optional `OBJECT_ENDPOINT`; SDK AWS identity and endpoint configuration also apply. Development identity uses `Authorization: Bearer dev:<subject>`. `DEV_ADMIN_SUBJECTS` explicitly allows local editor/reviewer/publisher/support roles; it never grants qualified Mandarin reviewer status. Staging/production forbid development authentication, demo content and mock AI. OIDC is RS256 with issuer/audience/expiry checks; Cognito ID tokens use the native app audience. Actual Cognito configuration and Sign in with Apple require the selected cloud/Apple account.

Every ordinary mutation requires `Idempotency-Key`. The server locks the learner account, checks payload hash and expected revision, and commits domain evidence, projections, outbox and cached response together. Reusing a key with different content returns409. Clients submit observations, never scores. Immutable cycle scope is independent of current preferences. `continue_original=true` is required to resume a mismatched cycle. `review_skill` creates an eligible due skill episode without changing preferences.

SQLAlchemy tables hold identities, relationships and transactional constraints. JSONB stores bounded versioned linguistic attributes, provider evidence, and scheduler cards. Alembic migrations are explicit snapshots; production replicas never auto-create schema. PostgreSQL unique partial indexes enforce canonical receptive slots; row locks and assessment identities prevent duplicate logical learning effects.

The durable queue source is PostgreSQL, with expiring leases, bounded retries and auditable failed states. Writing worker polling does not depend on SQS delivery; optional SQS messages are wakeups carrying IDs only. This keeps enqueue and learning submissions atomic and avoids a false exactly-once transport promise. ECS worker scaling can use queue depth after an outbox dispatcher is configured; database recovery alone restores queued grading. Content generation has its own approval and lease ledger:

```sh
uv run python -m content.worker --repository services.api.app.content_jobs:create_store --once
```

Generation requires configured live provider credentials, a stored publisher-approved brief, and a valid lexical inventory. It creates drafts/needs-review records only. Publication revalidates dependencies, binds an immutable checksum to a stored qualified human review, and rejects demo material.

Run privacy maintenance hourly using the scheduled container command:

```sh
uv run python -m services.api.app.privacy
```

It expires raw audio after processing or at24h, scrubs retained submissions and quoted feedback after30days, and retains minimal idempotency receipts. Media must be available for deletion; failures are retried, never declared successful. Account deletion erases application data and retains a one-way subject tombstone to reject still-valid tokens. In OIDC mode, managed identity erasure remains `identity_pending` until maintenance has `COGNITO_USER_POOL_ID` and scoped Cognito admin capabilities. Provider requests do not retain provider object IDs; provider-side retention remains governed by the configured processing agreement and must be verified before pilot. Proposed backup expiration is35days; deployed backup lifecycle and restore evidence remain external operational gates.

The diagnostic records estimates only. `POST /v1/diagnostic` returns selected-modality assets; `/v1/diagnostic/{id}/responses` accepts receptive answers or productive text, stores first evidence and never updates mastery. `/v1/conversations/{id}/speech` synthesizes the validated stored tutor prompt. Raw audio accepts8MiB maximum and120seconds verified from container metadata, not trusted headers. Mock speech never claims recognition or synthesis success.

Validation:

```sh
SYSTEM_DATABASE_URL='postgresql+psycopg://...' uv run pytest tests/backend tests/system
uv run ruff check services/api tests/backend
```

The PostgreSQL harness creates a unique temporary schema, applies the actual migrations, loads explicit demo fixtures, and drops only that schema. Missing PostgreSQL causes an explicit skip rather than a SQLite success claim. Integration evidence must report skips separately.

Offline downloads reserve immutable assets with `POST /v1/attempts` and `reserve_only: true`. A reservation has no question-language snapshot. Starting it uses `POST /v1/attempts/{id}/activate` with its expected revision; online activation uses current preferences. Offline activation includes the acknowledged `preference_revision` and `question_language`, verified against immutable preference history. Pending local preference changes must synchronize before a new offline item begins. Answering an already started item never changes its language or scoring denominator.

Diagnostic responses return a conservative `starting_estimate`, including uncertainty and scaffolding recommendations. These estimates never create review events, grant mastery, satisfy untested prerequisites, or skip frequency-ranked vocabulary. Speaking diagnostics require consented audio references and treat unusable transcription as uncertain.

Editorial audio upload is `POST /v1/admin/media` with authenticated editor role and raw supported audio bytes. The server validates container duration and stores a checksum-addressed `content/` object. Draft playback uses `GET /v1/admin/media/{key}` with editorial authorization and an existing asset/introduction reference. Editorial content cannot refer to learner recordings. Catalog imports accept explicit `frequency_datasets` and `frameworks`; deployed environments enforce reviewed redistribution rights, and source manifests cannot be replaced in place. Withdrawal releases unsubmitted reservations without assistance penalties and sends affected completed assessments to the support investigation queue.

Deployed database URLs must specify `sslmode=verify-full`; supply the trusted CA through `PGSSLROOTCERT`. Local development and isolated PostgreSQL tests retain their local connection settings.

An interrupted active conversation can be recovered with `POST /v1/conversations/{id}/recover` and its current revision after pending turns synchronize. Recovery pauses at the last acknowledged observation; absence does not become a failure or consume unobserved active time. Resume requests a fresh opportunity while retaining every committed success, failure and assistance outcome.

Conversation text retention follows each turn's timestamp, including new turns in an older resumed session. After 30 days, raw utterances, corrections and quoted evidence are removed; minimal formal outcomes and one-way normalized utterance/correction fingerprints remain with learning history until account deletion. These fingerprints are derived learner data, used only to prevent repeated or copied responses from receiving independent credit. Collected conversation quotes expire from the originating turn's timestamp. Retention never resets a scoring denominator or erases failures.

Support audit notes follow the same 30-day free-text retention window. Account deletion redacts notes written by other operators about the learner's reports or assessment resources before deleting those resources; only non-content action, operator and timestamp metadata remains. Versioned audio erasure deletes every exact-key version and marker, and repeated erasure leaves the key absent without creating a new deletion marker.

Expired productive assessments use a minimal field allowlist in each evidence ledger: writing scores/validity and speaking outcomes retain their identifiers and version references, while freeform error categories, uncertainty reasons, quoted spans, feedback and unknown provider fields are removed. Canonical review observations remain intact for deterministic replay; account deletion removes those observations too.
