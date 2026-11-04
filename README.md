# language-learning

Private native iOS Mandarin learning application backed by FastAPI and PostgreSQL. The version 1.1 specifications are preserved in [docs/product](docs/product/specification-v1.1.md) and [docs/engineering](docs/engineering/implementation-plan-v1.1.md), with source links and hashes in [source-manifest.json](docs/engineering/source-manifest.json).

Listening, reading, speaking and writing can each be selected independently. Cycles retain their original module scope and exact score components. Exposure, immediate success, delayed retention, selected-skill mastery and all-four mastery remain distinct. AI returns evidence; backend domain rules commit progress.

## Local setup

Requires Python 3.12, uv 0.7.8, Docker Compose and Node 22 for administration. Native builds require macOS, Xcode 16.2 and XcodeGen 2.42.0.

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
make test-api
make check
```

API tests require `TEST_DATABASE_URL` pointing to a disposable PostgreSQL database. Never point test/reset commands at learner data. See [the execution board](docs/engineering/board.md), [acceptance checklist](docs/engineering/acceptance-checklist.md), and [external blockers](docs/engineering/blockers.md) for actual status. A passing Python suite does not establish a native build, physical-device audio quality or real AI grading quality.

No public deployment is enabled by this repository. Infrastructure code prepares private staging and production; provisioning requires approved cloud access and budget. Human Mandarin review, held-out evaluation, accessibility/audio device checks and a delayed-retention pilot remain release gates.
