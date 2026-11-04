# Operational recovery and release gates

These procedures are executable handoffs. A prepared procedure is not a completed staging drill. Record commit, UTC times, environment, operator, outcome and sanitized artifact references for every drill.

## Provider outage and queue recovery

Disable affected provider capability through its configured kill switch; keep submitted work pending. Preserve job IDs and payload hashes. Inspect counts/state/error codes only; do not export learner submissions to logs. Restore credentials/configuration through secret manager. A replacement model requires the held-out regression report before routing production work.

Writing workers use PostgreSQL leases and bounded retry state. Start `make worker` after migration. A terminated worker's expired lease can be reclaimed; canonical job/submission uniqueness prevents duplicate effects. The SQS transport adapter and local emulator are separately testable infrastructure; deploying SQS does not prove the database job store is wired to that transport. Investigate permanently failed jobs and replay only after correcting the cause. Never delete a failed learner opportunity to improve the score.

## Content defects and inflated mastery

Authorized publisher withdraws the exact immutable asset version. New selection must exclude it immediately; preserve historical attempts. Open an assessment dispute for affected evidence, correct it through the audited endpoint, and deterministically rebuild projections. Never alter historical answer keys or use bulk SQL to grant mastery. Re-enable only a new reviewed content version. AI or agent review does not satisfy Mandarin human approval.

## Database recovery

RDS must have encrypted automated backups and PITR enabled before staging use. For a drill, restore to a NEW isolated database instance at the selected timestamp. Restrict network access to the operator/validation task; never restore over the active instance. Apply the matching release binary, verify migration head, row relationships, outbox/job leases, representative synthetic accounts, privacy erasure ledger, and content-version references. Compare last recovered committed event with the incident cutoff for the 15-minute proposed RPO. Measure restoration through readiness and functional checks for the four-hour proposed RTO. Targets remain unverified until measured.

For disposable local fixture-only data, use the guarded populated seeder and unique-target restore helper below. Do not put dumps, recordings, or learner submissions in Git or CI artifacts. Fresh/repeated migration to0008 and the representative-data 0001→0004→0008 regression, backfill checks and another upgrade to head passed in the full 246-test PostgreSQL run at d907289; this is separate from the local backup/restore result.

After disaster recovery, apply erasure tombstones before reconnecting clients so backups cannot resurrect deleted personal data. Reconcile leased/pending jobs with current deletion state before processing.

## Privacy incidents and retention

Revoke compromised provider/identity credentials at their issuer, rotate secrets, stop affected workers, and preserve non-content audit evidence. General telemetry must omit token headers, signed URLs, text and audio. Verify deletion across relational rows, object storage versions, queued payloads, retained assessment quotations, identity provider, and local caches. Backup expiration and provider deletion limits require documented deployment policy. Retention cleanup must have a monitored scheduled invocation; a standalone function alone is not an operating retention guarantee.

## Sync conflicts

Replay the identical operation ID only with the identical payload. A revision conflict requires acknowledged state refresh; never silently union module preferences. Preserve offline attempts as extra practice when another device already finalized the canonical episode. Existing cycle snapshots and failed results remain immutable.

## Native distribution and accessibility

CI macOS artifacts use ad-hoc simulator signing to exercise native Keychain behavior; they are simulator test evidence. TestFlight requires an Apple team, signed archive, app identifiers, processing disclosures and App Store Connect credentials. Before pilot delivery validate VoiceOver, Dynamic Type, Chinese selection alternatives, IME composition, microphone denial, phone interruptions, Bluetooth/headphone changes, low storage, connectivity loss and timezone/quiet-hour reminders on a physical device. No simulator result substitutes for audio quality evidence.

Do not publish publicly. Require private-pilot content, reviewed real-provider evaluation, privacy, restore and accessibility gates before any ordinary learner pilot. Delayed retention requires the multi-week observation period.

## Executable isolated local fixture restore

Use only a migrated disposable database; the seeder does not run migrations, clear tables or delete existing accounts. It requires explicit test/mock/demo settings, accepts only loopback PostgreSQL `backend_test`/`language_learning` URLs without query connection overrides, and rejects libpq host-address/service overrides. Each run creates a unique synthetic account. It imports the existing labeled demo catalog, completes the all-four API cycle and uses the actual durable writing worker with job queries scoped to that new account. It prints only metadata/counts; no submission text or connection credentials enter the result.

For the root-managed disposable container/database used during this implementation, first seed:

```bash
APP_ENV=test AUTH_MODE=development AI_PROVIDER=mock DEMO_CONTENT=true \
DATABASE_URL='postgresql+psycopg://learner:local-development-only@127.0.0.1:55432/backend_test' \
uv run python scripts/ops/seed_restore_fixture.py --execute-local-fixture-seed
```

Quiesce local fixture writers and workers for the duration of the snapshot/dump/restore comparison, then run:

```bash
python scripts/ops/local_restore_drill.py \
  --container language-learning-postgres \
  --source backend_test \
  --execute-local-fixture-drill \
  --require-learner-state \
  --report artifacts/local-restore.json
```

The script uses PostgreSQL's `pg_dump` and `pg_restore` inside the explicitly named local container. It creates a unique `ll_restore_<uuid>` database, verifies public table counts, deterministic full-row fingerprints and Alembic revision, drops only that generated database, and removes the temporary dump. It never drops or writes the source and verifies that its rows remain unchanged. The learner-state flag rejects missing/empty accounts, cycles, attempts, assessments, review events, progress, opportunities or writing submissions; the seeder above supplies all eight. The report contains counts/version/timing, not learner text. Only synthetic fixture databases are allowed. A successful logical restore does not establish RDS PITR, backup-erasure behavior or the proposed production RPO/RTO.

Recorded local result: `artifacts/local-restore.json` passed 35 tables at head 0008 in 19.239 seconds, with source/restored full-row fingerprints and counts equal and source rows unchanged. The source contained 2 synthetic accounts, 1 cycle, 6 attempts, 4 assessments, 4 review events, 4 progress rows, 3 opportunities and 1 writing submission. The generated target and temporary dump were removed. This is local synthetic logical-restore evidence; cloud PITR, backup erasure and measured RPO/RTO remain B03/B09 in the engineering blockers.

Storage erasure interoperability is recorded separately in `artifacts/storage-contract.json`: all five Moto5.1.4 HTTP checks passed, including repeated erasure leaving no delete markers and adjacent-prefix protection. The current PostgreSQL suite also covers quoted-evidence expiry in duplicate ledgers/receipts, source-age-aware corrections, cross-actor support-note erasure and retention/deletion concurrency. Live provider-held data, backup expiration and cloud IAM/KMS behavior still require the deployed policy and staging checks.

## Reproduce the local HTTP storage check

In a separate terminal, start the small emulator on loopback; do not run this alongside another service on port4566:

```bash
UV_CACHE_DIR=/tmp/uv-cache uv tool run --from 'moto[server]==5.1.4' \
  moto_server -H 127.0.0.1 -p 4566
```

From the repository root with the frozen environment installed, configure only the disposable emulator bucket and run the probe:

```bash
export AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test AWS_DEFAULT_REGION=us-east-1
.venv/bin/python - <<'PY'
import boto3
s3 = boto3.client('s3', endpoint_url='http://127.0.0.1:4566')
bucket = 'language-learning-development'
s3.create_bucket(Bucket=bucket)
s3.put_bucket_versioning(Bucket=bucket, VersioningConfiguration={'Status': 'Enabled'})
PY
.venv/bin/python scripts/ops/verify_storage.py \
  --endpoint http://127.0.0.1:4566 --report artifacts/storage-contract.json
```

Require five passed checks. The probe removes only its unique synthetic learner objects and verifies that repeated erasure leaves no versions or delete markers. Stop the emulator process after local checks; this procedure neither uses live AWS nor establishes cloud deletion guarantees.
