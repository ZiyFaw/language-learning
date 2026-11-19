# language-learning

Private native iOS Mandarin learning application backed by FastAPI and PostgreSQL. The version 1.1 specifications are preserved in [docs/product](docs/product/specification-v1.1.md) and [docs/engineering](docs/engineering/implementation-plan-v1.1.md), with source links and hashes in [source-manifest.json](docs/engineering/source-manifest.json).

Listening, reading, speaking and writing can each be selected independently. Cycles retain their original module scope and exact score components. Exposure, immediate success, delayed retention, selected-skill mastery and all-four mastery remain distinct. AI returns evidence; backend domain rules commit progress.

## Personal practice on iPhone

The app opens an on-device Mandarin practice library without an account, development
server, or AI credentials. It bundles 50 draft entries and their synthetic listening
audio; 47 entries are available and three remain quarantined. Listening and reading
check answers locally. Speaking supports local recording and playback; speaking and
writing offer references followed by an explicit self-rating.

Today prioritizes due exercises and new practice within your chosen daily goal and
skills. Words supports Chinese, pinyin and English search. History keeps practice
counts and next review dates. Settings offers question language, history export,
local data deletion, and access to the separate connected learning system. Personal
practice is available in both Debug and Release builds. It records rehearsal, not
formal mastery or validated AI assessment. Draft content and synthetic audio have
not received qualified human approval.

Follow the [iPhone build and installation guide](docs/runbooks/starter-iphone-test.md).
The unsigned iPhone workflow supports a standalone Release build with no API address.
Installing still requires Apple signing or the user's sideloading method and successful
native CI. The source includes offline UI and unit tests; see [verification](apps/ios/VERIFICATION.md)
for checks actually executed.

The packaged catalog is generated from the existing source without network access:

```sh
uv run python scripts/content/build_personal_pack.py --check
```

## Connected development setup

Use this setup for the separate synced learning system, development API, or content
administration. Personal practice does not require these services.

Requires Python 3.12, uv 0.7.8, Docker Compose and Node 22 for administration. Native builds require macOS, Xcode 16.4 and XcodeGen 2.42.0.

```bash
cp .env.example .env
set -a
. ./.env
set +a
make bootstrap
make dev-up
make migrate
make seed-demo
make dev
```

Run `make worker` in another terminal with the same environment. The API listens at `http://127.0.0.1:8000`; OpenAPI documentation is at `/docs`. Use `Authorization: Bearer dev:alice` only in explicit development/test mode. Mutation requests require a stable `Idempotency-Key`, and updates require the acknowledged revision. Development credentials and demo curriculum are prohibited in deployed environments.

The checked-in demo is small, generated, unreviewed material for engineering exercises. It is not approved production curriculum. Deterministic mock assessments test software behavior and do not evaluate Mandarin knowledge.

```bash
cd apps/admin
npm ci
npm run dev -- --host 127.0.0.1
```

Use the admin's configured API origin and development token only for local tests; production uses OIDC roles. Configure `DEV_ADMIN_SUBJECTS` explicitly for local editorial tests.

On macOS, see [iOS instructions](apps/ios/README.md) and run `make ios`. Configure a development API address reachable from the simulator/device; loopback on a physical phone refers to the phone itself. Production identity and signing require the approved Apple team and OIDC deployment settings.

## Checks and evidence

```bash
make test-domain
# Use an isolated disposable database; system tests create unique schemas.
export SYSTEM_DATABASE_URL="postgresql+psycopg://learner:local-development-only@127.0.0.1:55432/language_learning"
export TEST_DATABASE_URL="$SYSTEM_DATABASE_URL"
make test-api
uv run pytest tests/system -q
make check
```

API and system tests require **both** `SYSTEM_DATABASE_URL` and `TEST_DATABASE_URL` pointing to a disposable PostgreSQL database. Without the required system variable, some local tests skip; a skipped suite is not successful API verification. CI rejects skipped required system journeys. Never point test/reset commands at learner data. See [the execution board](docs/engineering/board.md), [acceptance checklist](docs/engineering/acceptance-checklist.md), and [external blockers](docs/engineering/blockers.md) for actual status. A passing Python suite does not establish a native build, physical-device audio quality or real AI grading quality.

Integration source `d907289ee14271ea5ca96d91e2849e713d4eeac2` passed **246 Python tests with real PostgreSQL and zero skips in 45.737 seconds**, including the representative-data 0001→0004→0008 migration/backfill regression. Seven admin tests, TypeScript/Vite build, ten current-API browser checks, Terraform runtime/bootstrap validation and five mocked checks, a zero-known-vulnerability audit, and five HTTP storage-emulator checks passed. The built image ran as uid10001 with readiness ready. A populated 35-table local restore at migration 0008 passed with full-row fingerprints and an unchanged source.

Runtime-source macOS [run 41840732600](https://github.com/ZiyFaw/language-learning/actions/runs/41840732600) passed the native build, **27 unit tests and all 9 UI tests**, including interrupted speaking. Python, admin, infrastructure and the aggregate gate also passed. The [private PR #1](https://github.com/ZiyFaw/language-learning/pull/1) records the final-head checks and merge decision; all applicable jobs must pass before merge. Independent review found no unresolved source blockers. See [the evidence ledger](docs/engineering/board.md) and [handoff](docs/engineering/HANDOFF.md) for exact sources, artifacts, reproducible commands and remaining gates.

No public deployment is enabled by this repository. Infrastructure code prepares private staging and production; provisioning requires approved cloud access and budget. Human Mandarin review, held-out evaluation, accessibility/audio device checks and a delayed-retention pilot remain release gates.
