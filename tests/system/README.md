# Integrated acceptance suite

This suite runs the real FastAPI routes, explicit Alembic migrations, PostgreSQL constraints/transactions, published development content adapter, deterministic AI provider, and durable writing worker together. It does not assert live Mandarin quality, real audio playback, iOS builds or human language review.

Set `SYSTEM_DATABASE_URL` to a disposable PostgreSQL database whose user can create schemas, then run:

```sh
SYSTEM_DATABASE_URL=postgresql+psycopg://learning:learning@127.0.0.1:55432/learning uv run pytest tests/system -q
```

The suite creates a unique `ll_system_<UUID>` schema and removes only that schema in cleanup. It uses explicit migrations, never `metadata.create_all`. Each test uses a unique learner identity; no other agent's schema/database rows are reset. No connection string is printed. Without the variable, tests skip with a clear unmet prerequisite; skipped tests are not verification evidence.

Acceptance scenarios:

- All 15 nonempty module sets complete the selected modules in order and commit one correctly scoped score. Empty selection creates no cycle or score while free conversation remains available.
- All four modules complete through nine listening answers, nine reading answers, three independent mock speaking opportunities, and the actual leased writing worker.
- Mid-cycle preference changes cannot remove a failed result or rewrite its denominator. Original-scope resume requires confirmation.
- Post-submission assistance preserves the committed low score; fresh replacement is extra practice for that slot.
- Offline operation replay acknowledges one logical effect; same-key/different-payload and stale module preferences conflict.
- Concurrent devices do not produce two canonical results for one slot or two scheduler effects for one episode.
- Disabling and re-enabling skills preserves all history and original due dates.
- Cross-user reads fail. Account export/deletion and queue retries are covered where their integrated endpoints are ready.

Test implementation is independent of backend unit tests. Any failure is reported to the backend owner; this suite must not adapt assertions to excuse a product-policy defect.
