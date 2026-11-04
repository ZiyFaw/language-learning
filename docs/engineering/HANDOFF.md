# Engineering continuation and acceptance handoff

Updated 2026-11-04. This replaces the obsolete status snapshot preserved at
`44e271cb34893e1a8d71ef4e12c93c47a53c6d19`; the full original continuation context
remains in Git history. Read the full product specification, implementation plan,
AGENTS.md, board, traceability, acceptance checklist, contracts, assignments,
blockers, ADRs and apps/ios/VERIFICATION.md before changing source. Product v1.1
remains authoritative; both imported document hashes still match source-manifest.json.

## Authorization and repository

Continue the existing private project, never scaffold over or replace it. The owner
authorizes implementation, tests, issue/PR updates and merging after applicable
checks and review. Keep ZiyFaw/language-learning private (repository ID 1445234196).
Do not add collaborators, publish publicly, purchase services, increase budgets,
commit secrets/learner data, force-push, discard unrelated history, deploy cloud
resources or run real Terraform apply for verification. Initial remote README
`1dbbe580eb8cf49cff46862cb600c1c966b5ad0f` remains an ancestor.

- Repository: https://github.com/ZiyFaw/language-learning
- Implementation PR: https://github.com/ZiyFaw/language-learning/pull/1
- Integration branch: `feat/core-application`; use current remote refs, not this
  document's historical evidence SHA, as the starting point.
- Historical handoff branch remains preserved. All six prepared `resume/*` heads
  were reviewed and integrated; do not reapply their eleven original commits.
- Other remote content branches were left untouched. They are outside this integration.
- GitHub reviews and threads were empty when inspected. Agent reviews are code
  review, not independent GitHub approvals or qualified Mandarin review. The
  documented sole-owner merge arrangement applies; do not bypass enforced rules.
- Reading main protection still returns HTTP403 `Resource not accessible by
  integration`. Earlier settings/protection writes also returned403. Enforcement
  is not established; owner controls remain an external action.

## Integrated changes in this continuation

Original prepared branches: backend `e95a230`, learning `527ec8c`, iOS `eaf4e6e`,
content `915da8e`, AI `0cd3d34`, delivery `015bfd9`. These include productive evidence
allowlists, parent-cycle activation on first speaking/writing, free-conversation
formal-credit isolation, introduction metadata, checksum-bound admin confirmation,
retry-key retention, provider protocol-disconnect handling, deterministic replay
through quote expiry, populated restore fingerprints and scheduled-worker drift guards.

Independent review then found and fixed:

- Late corrections and recent idempotency responses could duplicate source quotes
  beyond their original retention deadline. Expiry now follows the source and
  preserves each correction's minimal outcome and version references.
- Support inspection/resolution now locks the learner before accessing reports,
  serializing with account erasure. Retention takes account locks before reading
  state, using SKIP LOCKED to avoid deadlocks; a busy account is retried at a later
  scheduled sweep. Concurrency regressions use real PostgreSQL.
- Conversation creation is durably discoverable after a lost response. Expired
  creation receipts preserve a content-free ID; native recovery fetches canonical
  state and requires explicit resume. Legacy receipts without IDs have an explicit
  recovery action. Paused sessions cannot upload a recording.
- Direct and automatic application rollback validate both worker schedules before
  changing either service. No AWS deployment occurred.
- Speaking prompt provenance and both assessment pipeline references were missing.
  ADR0005 adds optional backward-compatible fields. Legacy unknowns remain null;
  the adapter assigns prompt/model/rubric/pipeline versions rather than trusting
  provider strings. Mock provenance is distinct. Generated artifacts come only
  from scripts/generate_contracts.py; wire1.0.1 and policy1.1.0 remain unchanged.
- Introduction import serializes immutable sense/version creation and returns a
  structured conflict. Fixture collisions and leftover queued jobs were corrected
  without weakening privacy or lifecycle assertions.

## Evidence and current gate

Runtime evidence base: `0badeaa469ad689e10a297191b745d2fedcde488`.
Final local suite source: `d907289ee14271ea5ca96d91e2849e713d4eeac2`.
Subsequent helper/docs/test-only commits must be named separately; use final PR
checks to establish acceptance of the final head. Local artifacts are ignored and
may not survive a new environment. Reproduce them; do not invent results from job
success or project historical green runs onto later changes.

- Full Linux Python3.12.14/PostgreSQL16.8 run: **246 passed, 0 skipped**,45.73s;
  artifacts/python-tests.xml. verify_junit.py confirmed25 required PostgreSQL system
  cases. Fresh/repeated head migrations, populated0001→0004→0008 upgrades
  with preserved data/backfills, and one Alembic head0008 passed.
- Ruff check/format, contract and learning mypy, secret scan, pinned certificate
  checksum and generated drift checks passed. Dependency audit:0 known vulnerabilities.
- Admin:7 Vitest tests and TypeScript/Vite build passed. Reproducible browser helper
  passed10 actual-API checks, including A-confirm/B-review isolation, real403 for
  unqualified review, real422 demo publication, metadata/audio and cleared fields.
  Only the displayed session role was augmented for the client confirmation test;
  server authorization was unchanged and no qualified review was performed.
- Moto5.1.4 HTTP storage: all5 checks passed, including repeated erasure leaving
  no versions/delete markers. This is SDK/HTTP behavior, not AWS IAM/KMS evidence.
- Terraform1.10.5/AWS6.20.0: runtime and bootstrap validation, formatting, all5 mocked
  tests passed. The mock-only apply assertion contacts no AWS resources.
- Container built from runtime `714c201`, digest
  `sha256:8fdb448ee04ec2c565520cabce0fc4c95d5823da3100c10406e9a4ff8ca99d72`;
  uid10001 and `/health/ready` returned ready against disposable PostgreSQL. Later
  changes at the evidence base affect tests/browser tooling, not image inputs.
  The scoped smoke container was stopped/removed.
- Populated local restore:35tables, revision0008,19.239s; full-row fingerprints,
  counts and unchanged source verified. Includes1 all-four cycle,6attempts,
  4assessments,4review events,4progress,3opportunities,1writing submission. Target
  and temporary dump removed. This is logical local restore, not staging PITR/RPO/RTO.
- Old run41837509029 at5b613e4 failed only the parent-cycle ready/active assertion:
 21 native units passed,8/9UI passed. That defect is fixed in current source.
- Run41840732600 at0badeaa: https://github.com/ZiyFaw/language-learning/actions/runs/41840732600
  passed all jobs, including native build,27 unit tests and all9 UI tests.
  Native artifact: https://github.com/ZiyFaw/language-learning/actions/runs/41840732600/artifacts/13329492063
  Interrupted speaking retained the active-cycle and explicit-resume assertions.
  Final PR-head CI must also pass before marking ready/merging; the PR is the
  canonical record of that final run and merge commit.

Independent review passes covered privacy/data-loss, scoring/replay, authentication,
migrations/source boundaries and deployment. No unresolved introduced code blocker
remained in the reviewed changes. Native runtime-source execution passed. The
  board records40 completed engineering packages and15 externally gated packages;
  issue closure follows the final successful CI and merge, not a mock-quality claim.

## Reproduce local checks

Fresh managed environments must read the cloud runtime skill, inspect network policy
and credential readiness, and preserve inherited proxies/CA trust. Centralize ALL
network, localhost PostgreSQL/HTTP, Docker, browser, Terraform RPC and GitHub execution
to the coordinator; agent network calls previously hung. Use writable caches under
/tmp, never repurpose HOME or disable TLS. Do not pull large LocalStack images.

```bash
cd /workspace/language-learning
UV_CACHE_DIR=/tmp/uv-cache uv sync --frozen --python 3.12.14
# Disposable local fixture credentials only; start postgres:16.8 on loopback55432.
export DATABASE_URL='postgresql+psycopg://learner:local-development-only@127.0.0.1:55432/backend_test'
export SYSTEM_DATABASE_URL="$DATABASE_URL" TEST_DATABASE_URL="$DATABASE_URL"
.venv/bin/python -m alembic -c services/api/alembic.ini upgrade head
.venv/bin/python -m alembic -c services/api/alembic.ini upgrade head
.venv/bin/python scripts/generate_contracts.py
git diff --exit-code -- contracts apps/ios/Generated
.venv/bin/ruff check packages services tests content evals scripts
.venv/bin/ruff format --check packages services tests content evals scripts
.venv/bin/mypy packages/contracts/models.py --follow-imports=silent
.venv/bin/mypy packages/learning --follow-imports=silent
.venv/bin/python scripts/ops/secret_scan.py
sha256sum --check scripts/ops/certificates/SHA256SUMS
.venv/bin/python -m pytest -q --junitxml=artifacts/python-tests.xml
.venv/bin/python scripts/ops/verify_junit.py artifacts/python-tests.xml
```

Admin install/check: `cd apps/admin && npm ci --ignore-scripts --cache /tmp/language-npm-cache && npm test && npm run build`.
Browser from repository root: `node apps/admin/scripts/verify-browser.cjs`; see
apps/admin/README.md for local API/Vite/storage requirements and UI-only role fixture.

```bash
APP_ENV=test AUTH_MODE=development AI_PROVIDER=mock DEMO_CONTENT=true \
  .venv/bin/python scripts/ops/seed_restore_fixture.py --execute-local-fixture-seed
# Finish fixture writes before the drill; never use real learner data.
.venv/bin/python scripts/ops/local_restore_drill.py --container language-learning-postgres \
  --source backend_test --execute-local-fixture-drill --require-learner-state \
  --report artifacts/local-restore.json
```

Use Moto5.1.4 with a disposable versioned bucket and test/test credentials to run
`verify_storage.py --endpoint http://127.0.0.1:4566 --report artifacts/storage-contract.json`.
Container build requires `docker build --secret id=proxy_ca,src="$CODEX_PROXY_CERT" -t language-learning:local .`.
Do not weaken production OIDC defaults; smoke tests use explicit test/development settings.
Terraform archive is hash pinned in CI; init with `-backend=false -lockfile=readonly`,
validate runtime/bootstrap and run `terraform test`, never a real apply.

Native CI pins Xcode16.4/iOS18.5/XcodeGen2.42.0 and GRDB7.0.0. Simulator signing:
`CODE_SIGN_IDENTITY=- CODE_SIGNING_ALLOWED=YES DEVELOPMENT_TEAM=''`.
macOS mock backend uses Python3.12.10 as documented runner exception; Linux/container
stay3.12.14. Structural audio requires BOTH APP_ENV=test and ENABLE_STRUCTURAL_AUDIO=true.
Synthetic tones/mock AI establish transport/lifecycle behavior only.

## Ownership and resumption

Coordinator owns integration, remote actions, root dependencies, packages/contracts,
generated schemas/OpenAPI/Swift, scripts/ops/verify_storage.py and this handoff.
Backend owns services/api, tests/backend and the single migration chain. Learning
owns packages/learning and learning/system tests. iOS owns apps/ios except Generated.
Content owns content, language packs, admin and content tests. AI owns AI adapters,
workers, evals, AI tests, infra and infrastructure docs (explicit transfer supersedes
old AGENTS wording). Delivery owns CI, container/Compose/Makefile, other ops scripts,
delivery tests and assigned status/runbook docs. Use isolated worktrees; no concurrent
writers for a path. Up to6 subagents; use separate implementation/review passes.
Require clean committed handoffs and root integrated acceptance.

At resumption: inspect current PR/main/resume refs and worktree status first; fetch
without overwriting newer work. Read final CI logs/artifacts and unresolved review
threads. Fix actual failures, update evidence and package/issue states, recheck private
visibility and merge only after applicable final-head checks/review pass. If merged,
continue only independent remaining engineering; external gates below stay open.

## External gates — not engineering passes

Approved live AI resources/processing terms; qualified Mandarin reviewers and held-out
judgments; licensed lexical/frequency/HSK sources; approved AWS account/resource/budget/
secrets/private DNS/TLS bindings; real IAM/KMS/RDS TLS/PITR/load/SLO/alert/backup-erasure
checks; physical iPhone microphone/Bluetooth/VoiceOver checks; Apple signing/App Store
Connect access; approved private pilot participants and human owners; multi-week delayed
retention; owner-applied repository controls. No cloud deployment, human language
approval, signed distribution, learning pilot or public release is claimed.
