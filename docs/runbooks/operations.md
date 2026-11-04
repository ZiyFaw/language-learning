# Operational recovery and release gates

These procedures are executable handoffs. A prepared procedure is not a completed staging drill. Record commit, UTC times, environment, operator, outcome and sanitized artifact references for every drill.

## Provider outage and queue recovery

Disable affected provider capability through its configured kill switch; keep submitted work pending. Preserve job IDs and payload hashes. Inspect counts/state/error codes only; do not export learner submissions to logs. Restore credentials/configuration through secret manager. A replacement model requires the held-out regression report before routing production work.

Writing workers use PostgreSQL leases and bounded retry state. Start `make worker` after migration. A terminated worker's expired lease can be reclaimed; canonical job/submission uniqueness prevents duplicate effects. The SQS transport adapter and local emulator are separately testable infrastructure; deploying SQS does not prove the database job store is wired to that transport. Investigate permanently failed jobs and replay only after correcting the cause. Never delete a failed learner opportunity to improve the score.

## Content defects and inflated mastery

Authorized publisher withdraws the exact immutable asset version. New selection must exclude it immediately; preserve historical attempts. Open an assessment dispute for affected evidence, correct it through the audited endpoint, and deterministically rebuild projections. Never alter historical answer keys or use bulk SQL to grant mastery. Re-enable only a new reviewed content version. AI or agent review does not satisfy Mandarin human approval.

## Database recovery

RDS must have encrypted automated backups and PITR enabled before staging use. For a drill, restore to a NEW isolated database instance at the selected timestamp. Restrict network access to the operator/validation task; never restore over the active instance. Apply the matching release binary, verify migration head, row relationships, outbox/job leases, representative synthetic accounts, privacy erasure ledger, and content-version references. Compare last recovered committed event with the incident cutoff for the 15-minute proposed RPO. Measure restoration through readiness and functional checks for the four-hour proposed RTO. Targets remain unverified until measured.

For disposable local fixture-only data: `docker compose exec -T postgres pg_dump -U learner -d language_learning -Fc > /tmp/language-learning-fixture.dump`; create a distinct `restore_test` database; stream the dump to `pg_restore -U learner -d restore_test --exit-on-error`; run migrations and acceptance checks using its URL. Delete only that disposable database afterward. Do not put dumps, recordings, or learner submissions in Git or CI artifacts.

After disaster recovery, apply erasure tombstones before reconnecting clients so backups cannot resurrect deleted personal data. Reconcile leased/pending jobs with current deletion state before processing.

## Privacy incidents and retention

Revoke compromised provider/identity credentials at their issuer, rotate secrets, stop affected workers, and preserve non-content audit evidence. General telemetry must omit token headers, signed URLs, text and audio. Verify deletion across relational rows, object storage versions, queued payloads, retained assessment quotations, identity provider, and local caches. Backup expiration and provider deletion limits require documented deployment policy. Retention cleanup must have a monitored scheduled invocation; a standalone function alone is not an operating retention guarantee.

## Sync conflicts

Replay the identical operation ID only with the identical payload. A revision conflict requires acknowledged state refresh; never silently union module preferences. Preserve offline attempts as extra practice when another device already finalized the canonical episode. Existing cycle snapshots and failed results remain immutable.

## Native distribution and accessibility

CI macOS build artifacts are unsigned simulator test evidence. TestFlight requires an Apple team, signed archive, app identifiers, processing disclosures and App Store Connect credentials. Before pilot delivery validate VoiceOver, Dynamic Type, Chinese selection alternatives, IME composition, microphone denial, phone interruptions, Bluetooth/headphone changes, low storage, connectivity loss and timezone/quiet-hour reminders on a physical device. No simulator result substitutes for audio quality evidence.

Do not publish publicly. Require private-pilot content, reviewed real-provider evaluation, privacy, restore and accessibility gates before any ordinary learner pilot. Delayed retention requires the multi-week observation period.

## Executable isolated local fixture restore

Quiesce any local fixture writers for the duration of the comparison. For the root-managed disposable container/database used during this implementation, run:

```bash
python scripts/ops/local_restore_drill.py \
  --container language-learning-postgres \
  --source backend_test \
  --execute-local-fixture-drill \
  --require-learner-state \
  --report artifacts/local-restore.json
```

The script uses PostgreSQL's `pg_dump` and `pg_restore` inside the explicitly named local container. It creates a unique `ll_restore_<uuid>` database, verifies public table counts, deterministic full-row fingerprints and Alembic revision, drops only that generated database, and removes the temporary dump. It never drops or writes the source and verifies that its rows remain unchanged. The learner-state flag rejects an empty learner fixture: seed a synthetic four-skill cycle through the development API first, including canonical assessments, review events and progress. The report contains counts/version/timing, not learner text. Only synthetic fixture databases are allowed. A successful logical restore does not establish RDS PITR, backup-erasure behavior or the proposed production RPO/RTO.
