# Resume prompt: language-learning implementation

You are taking over as lead engineer and autonomous implementation coordinator. Continue the existing implementation; do not restart or replace it with scaffolding. The user asked for this handoff because the project is not finished. They authorized implementation, repository changes, tests, issues, PRs and merging after applicable checks/review pass. They dislike repeated permission requests for routine authorized work. Work until engineering is complete or every remaining task genuinely requires unavailable external access or human action. Keep reports precise: implemented source, passing checks, live verification and qualified human review are different things.

## Authoritative requirements and authorization

Read the FULL imported documents, not just this handoff:

- Product/system v1.1: `docs/product/specification-v1.1.md`, source https://chatgpt.com/space/page_63fd7472194c819183b5c0473e283f09
- Repository plan v1.1: `docs/engineering/implementation-plan-v1.1.md`, source https://chatgpt.com/space/page_1904752210408191a9e41a88e1fb9742
- Both were read fully and imported verbatim earlier. Source URLs/hashes are in `docs/engineering/source-manifest.json`. Reconcile newer authoritative changes if discovered; never invent absent specifications.
- Read `AGENTS.md`, `docs/engineering/{board,traceability,acceptance-checklist,assignments,contracts,blockers}.md`, `docs/decisions/`, and `apps/ios/VERIFICATION.md`. The board covers all 55 implementation packages and corresponding GitHub issues. Some status/count text lags newer commits; use actual artifacts and CI, then update it.

Required stack: native Swift/SwiftUI iOS18+, GRDB/SQLite, Python3.12/FastAPI/Pydantic, PostgreSQL/Alembic, durable workers/object storage, replaceable AI adapters, React/TypeScript admin, Terraform/GitHub Actions. Canonical learning rules are deterministic and separate from network services; backend owns progress. AI supplies structured evidence only.

Core scope includes shared lexical entries/senses/usage patterns/versioned frequency and HSK, introduction, all four practice modules, comprehension, assistance/selection/collection/replacements, guided and free AI conversation, writing's two 0/1/2 dimensions, exact scoring, FSRS scheduling, contextual reuse, diagnostics/onboarding/settings/progress/reminders, accounts/privacy/offline persistence/sync, content/editorial publication/withdrawal, disputes and operational tooling. Handwriting, subscriptions and a large multilingual catalog are deferred.

Critical v1.1 invariants: all four skills initially enabled; independently selectable, fixed listening→reading→speaking→writing order; every cycle freezes required modules and preference revision; average only that snapshot's required modules; changing preferences cannot erase failures/change an existing denominator; disabled histories/due states persist without failure or credit; reactivation respects the time budget; empty selection pauses new structured work/reminders while free conversation remains available; selected-skill and all-four mastery stay distinct. Exposure, valid assessment, immediate success and delayed retention are distinct. Missing/technical/uncertain work remains pending, never an invented zero. User explicitly authorized a SMALL labeled generated development dataset; production publication still requires source rights and qualified HUMAN Mandarin review. Agent/model agreement is not that review.

Target owner is **ZiyFaw**, repository **language-learning**, required **private**. Do not purchase services, increase budgets, add collaborators, or publish publicly. Do not commit secrets/private learner data. User authorization does not bypass environment/tool/repository permission rules.

## Repository and precise snapshot

- Private repository: https://github.com/ZiyFaw/language-learning
- Draft implementation PR #1: https://github.com/ZiyFaw/language-learning/pull/1 — OPEN, not merged.
- Connected GitHub identity was verified as ZiyFaw. Repository ownership/private=true verified repeatedly, including immediately before this handoff. Repository ID1445234196, nodeR_kgDOViSGFA.
- Initial creation was rejected by the integration; user manually created the private repository. The original remote README commit `1dbbe580eb8cf49cff46862cb600c1c966b5ad0f` was preserved via merge. Do not overwrite unrelated history.
- Repository/settings and branch-protection API writes returned403 `Resource not accessible by integration`. CI exists, but enforcement remains an owner action; do not claim protections were applied.
- Local integration checkout: `/workspace/language-learning`, branch `feat/core-application`.
- Implementation HEAD immediately before this handoff document: **`5f74476dbbe54ff73264ea994e93fabb0725ae57`**; working tree clean then.
- Remote PR branch at handoff inspection: **`25d978cdd6293573b8eb6c525fe5578872d0e862`**. Local implementation was six commits ahead. The handoff document adds another commit.
- A private snapshot branch **`handoff/2026-11-04-implementation`** was published to preserve the full local integration HEAD plus this document without cancelling PR CI. All six agent branches were also pushed and verified. Use the snapshot commit in the outgoing agent's final response / `git ls-remote`.
- Local `main` is stale (`0ae062a`); remote `main` still contains the initial repository state. **Do not reset the integration branch to local main.**
- On a fresh machine: clone the PRIVATE repository, fetch all branches, start from the handoff snapshot, inspect the draft PR branch and merge the snapshot into `feat/core-application` after reading current CI. Preserve all history; no force push is needed.

Only two backend commits are not yet merged into the integration snapshot:

1. `fce9aeb` — repeat-safe S3 version/delete-marker erasure and cross-actor audit-note erasure/expiry, with tests.
2. `ff46781` — documentation for those privacy fixes.

Use `git log feat/core-application..feat/backend` to confirm. Other six-lane changes described below are already integrated through their listed heads. Review these backend changes before merging, then execute real PostgreSQL and HTTP storage tests. They have only agent-local lint/unit evidence so far.

## Subagents: ownership and how to resume

There are seven concurrency slots total: coordinator plus up to SIX agents, including nested agents. All share the filesystem. Separate worktrees are mandatory. Existing agents have been stopped/completed for this handoff and worktrees are clean. If the same collaboration session survives, use `collaboration.followup_task` to wake a completed agent; `send_message` alone DOES NOT start a completed agent. If agents are unavailable in a new session, spawn replacements with these existing clean worktrees/branches or make new isolated worktrees. Never have two agents own the same checkout/file simultaneously.

| Canonical agent | Worktree | Branch/head | Exclusive responsibility |
|---|---|---|---|
| `/root/repository_access` (name historical; now BACKEND owner) | `/workspace/language-learning-worktrees/backend` | `feat/backend` / `ff46781` | `services/api/**`, single migration chain, backend tests; identity/persistence/sync/media/privacy/route integration |
| `/root/learning` | `/workspace/language-learning-worktrees/learning` | `feat/learning` / `24c1e4c` | `packages/learning/**`, learning/system tests; deterministic rules/planning/diagnostic/replay |
| `/root/ios` | `/workspace/language-learning-worktrees/ios` | `feat/ios` / `be389b1` | `apps/ios/**` EXCEPT Generated; Xcode configuration/SPM lock, Swift/native tests |
| `/root/content` | `/workspace/language-learning-worktrees/content` | `feat/content` / `6460deb` | `content/**`, `packages/language_packs/**`, `apps/admin/**`, content/admin tests; telemetry module was assigned here then backend wired it |
| `/root/ai` | `/workspace/language-learning-worktrees/ai` | `feat/ai` / `bb7c5d4` | `packages/ai_adapters/**`, workers/evals tests; subsequently reassigned exclusive `infra/**` and infrastructure docs |
| `/root/delivery` | `/workspace/language-learning-worktrees/delivery` | `feat/delivery` / `55a376b` | `.github/**`, Dockerfile/Compose/Makefile, deployment/runbook scripts, engineering status docs, delivery tests |

Coordinator alone owns `packages/contracts/**`, generated OpenAPI/schema/Swift artifacts, root Python dependency manifest/lock, integration merges and final verification. Backend owns ALL Alembic migrations. iOS owns Xcode/SPM configuration. Infrastructure source belongs to AI now (early AGENTS.md says delivery; assignments and this explicit reassignment supersede that old ownership). Coordinator regenerated Terraform locks with the AI owner's source upgrade. Root additionally owns the new `scripts/ops/verify_storage.py`.

Every assignment should give: concrete outcome, relevant spec sections, integration base commit, contract version (wire1.0.1 / policy1.1.0), isolated branch/worktree, exact owned paths, dependencies/exclusions, required checks and handoff format. Handoff format: branch/commit, paths/behavior, commands and ACTUAL results, unresolved dependencies, next integration action. Do not count agent assurances as integrated acceptance.

Suggested final-phase assignments: backend finishes the known privacy gaps; iOS fixes only actual current CI failures; learning independently reviews/runs canonical regressions; content reviews final admin workflows; AI reviews recovery and infrastructure/delivery; delivery updates traceability and reviews privacy/operations. Root handles merges/generated contracts, actual PostgreSQL/storage/browser/macOS evidence, PR review and eventual merge.

**Important environment lesson:** agent network/additional-permission calls repeatedly hung for 10–45 minutes (one psycopg probe blocked2749.8s). All network, localhost database/HTTP, Terraform provider RPC, Docker, GitHub and browser commands were centralized to ROOT. Agents do local edits, lint and pure tests, and send root exact commands. Do not repeat those hangs. If an agent is stuck waiting in a tool, interrupt it, preserve its checkout, then follow up with a no-network task. Root network commands use sandboxed `with_additional_permissions` and `network.enabled=true`; this includes localhost/PostgreSQL/provider sockets. Never bypass policy.

## What has been implemented

This is a substantial integrated application, not a skeleton. Key paths and behavior:

- `packages/contracts/models.py` + `scripts/{generate_contracts,export_openapi}.py`: Pydantic contracts and runtime OpenAPI; generated JSON schemas and Swift Codable models with unknown enum support and legal normalized identifiers. English/Chinese question variants preserve answer positions. Attempt reservation differs from activation; acknowledged preference snapshots support offline language selection. Replay count/speed are recorded without scoring penalties.
- `packages/learning`: exact rational receptive/speaking/writing/aggregate scores, immutable cycle scope, assistance/replacement rules, deterministic FSRS6.1.1 with pinned parameters/no fuzz, initial1/3/7-day defaults distinct from later FSRS, correction/invalidation replay, delayed confirmation, selected/all-four/common-sense mastery, budgeted frequency/collection/maintenance planning, reminders, conservative diagnostic estimates. Repeated valid Again outcomes trigger a one-day floor/easier intervention after three consecutive lapses; uncertain/disabled/passive events do not create lapses. Technical-only speaking timeout pauses instead of scoring zero.
- `services/api`: FastAPI, SQLAlchemy/PostgreSQL, explicit migrations through **0008**. OIDC RS256 issuer/audience/JWKS/role checks; explicit dev/test auth only; deployed configs require verify-full PostgreSQL TLS and prohibit demo/mock. Tenant locks, operation hashes/revisions/idempotency, durable jobs/leases/retries, canonical scoring/projections, offline sync, first submissions, assisted replacements, withdrawals/investigations, disputes and concurrent corrections.
- Backend vocabulary normalized relations, immutable dedicated introduction records, learner-aware asset eligibility (known support/prerequisites/frequency/scaffolding/neglected mastery), exact planned sense IDs, frequency/HSK/sense/exposure coverage, deduplicated collections which still reopen later unknown mastered objectives.
- Backend privacy: immediate account tombstone/access revocation, export/erasure, per-turn30-day quote retention, uploaded audio deletion after processing/within24h, precise content versus learner media namespaces, request body limits before parsing/mutations, redacted metrics. Known remaining privacy issues are listed below; do not assume all privacy work passed.
- `packages/ai_adapters`, `services/workers`, `evals`: replaceable real HTTP provider adapters plus explicitly mock test provider; schema/evidence/UTF16 validation; guided opportunity counting/corrections/proactive prompts/termination, unique fresh opportunity IDs after outages, active-clock interruption recovery, attributable free-conversation vocabulary/corrections and optional feedback, durable writing worker and generation pipelines. Free conversation cannot grant formal mastery. Evaluation reports denominators/Wilson intervals/subgroups and refuses mock/unreviewed release evidence. No live provider credentials were available.
- `content` and `packages/language_packs`: small clearly generated/unreviewed demo, immutable v2 bilingual receptive variants, source provenance/rights manifests and versioned frequency/HSK, Mandarin UTF16 segmentation/selection, structural second-language adapter fixture, validation→qualified review→publication→withdrawal pipeline, generation/audio adapters. Existing sense semantics cannot silently change under stable IDs. Production publication requires a qualified Mandarin role/checksum-bound human review, not a model's approval.
- Structural audio fixture is synthetic tones, explicitly NOT Mandarin, requires `APP_ENV=test` AND `ENABLE_STRUCTURAL_AUDIO=true`. It exercises transport/player/assessment plumbing, not learning quality. It is separate from ordinary demo curriculum.
- `apps/ios`: five native tabs, onboarding/settings/diagnostics, all four learning flows/free conversation, GRDB account isolation/cache/drafts/durable outbox, keychain PKCE/OIDC and single-flight rotating refresh, precise selection and accessible alternatives, AVFoundation recording/interruption/playback, offline downloads/reservation/activation, frozen first answers/writing requests, progress/reminders/quiet hours, export/deletion. Unsent local recordings are protected drafts retained until sent/deleted/sign-out; uploaded server audio has the separate24-hour policy. Relaunched active conversations recover paused before explicit Resume. Latest atomic writing transaction change is `be389b1` and awaits current-source native verification.
- `apps/admin`: authenticated operator roles/identity, catalog/source import, dedicated introductions, full immutable/localized evidence inspection, bounded audio upload/preview, draft generation/publication/withdrawal, dispute correction/invalidation. No fake qualified review. UI state unmounts on sign-out.
- `infra`: private AWS VPC/internal ALB/ECS/RDS/S3/KMS/SQS/DLQ/Cognito/OIDC, scoped roles, mandatory deployment tags, zero initial task capacity/disabled schedules/no NAT by default. AWS provider upgraded **5.94.0→6.20.0** because the older schema could not express refresh-token rotation; ADR0004 and both regenerated locks committed. Qualified Mandarin reviewer group exists; no memberships assigned. No AWS apply/resources/spending occurred.
- Delivery: CI on PR/main with Python/PostgreSQL/admin/macOS/infrastructure and aggregate gate; pinned tool/actions/deps, vulnerability/secret checks, JUnit no-skip guard. Manual private backend deployment/rollback builds once, uses exact green source, immutable ECR digests, migration exit0 gate, existing capacity/private networking, service/readiness checks, scheduled worker revisions, rollback receipt without DB downgrade. Manual iOS signing/TestFlight preparation is separate, defaults to private artifact and no upload/public release. Both require unavailable approved credentials/resources before actual deployment.

## Verification: what actually passed, and what did not

**Latest FULL locally executed Python result at handoff:** `artifacts/python-tests.xml` has **192 passed, 0 failures/errors/skips**,18.733s, timestamp `2026-11-04T07:20:41.768995+00:00`. It uses real PostgreSQL and migrated isolated schemas. Many newer commits (recovery/retention/body limits/deployment/latest native-related API changes) were integrated AFTER this run. The interrupted final full-suite command did not replace that XML; no pytest process was active at handoff inspection. **Rerun the complete current suite; do not call the latest HEAD fully green.**

Other actual evidence:

- Root/independent agent: current-at-the-time contracts+learning+AI pure suite111 passed; later AI37 and learning67 individual tests passed. These do not replace integrated PostgreSQL.
- Ruff check/format passed repeatedly, including97 files before latest handoff changes; contract mypy and pure learning mypy passed. Regenerate contracts and rerun after merges.
- Dependency audit originally found real issues; upgraded exact FastAPI0.162.0, PyJWT2.15.1 and pytest9.2.0. Updated locked environment had **0 known vulnerabilities** (`/tmp/dependency-audit-updated.json`). Do not restore old vulnerable pins or suppress findings.
- Admin: TypeScript/Vite build and **6 Vitest tests passed**. Root Playwright against the actual running API passed versioned asset list, disabled demo publication, catalog source form, dedicated introduction review/publication gate, report list and unauthorized operator403, with zero browser errors. Script `/tmp/language-admin-integrated.cjs`; screenshot `artifacts/admin-authorization.png`. Earlier failures were stale API process and a wrong test button selector, resolved before that pass.
- Container image build and runtime **passed as uid10001** with `/health/ready={"status":"ready"}` against PostgreSQL. Initial root-owned0600 COPY failure was fixed using `COPY --chown=app:app`. Successful tested image digest prefix `79aeffe`; later source changes and public RDS CA bundle require a FINAL rebuild/smoke. Public CA bundle is pinned under `scripts/ops/certificates`, `PGSSLROOTCERT` configured; no real RDS TLS test.
- Terraform1.10.5 + AWS6.20.0 actual validation passed. **5 mocked tests passed**:4 plans plus a mock-only apply testing fully materialized deployment IAM scopes. This never calls AWS. Earlier test-only invalid mocked ARN failures were fixed with bounded example identifiers. Logs `/tmp/language-infra-test.log`, source/fixtures in `bb7c5d4`. Bootstrap validation also passed.
- Local logical restore drill **passed**33 tables, Alembic0005,6.436s. `artifacts/local-restore.json`. It restored to a new uniquely named database then removed it/dump, never changed source. Fixture had catalog data but zero learner accounts/cycles/attempts: this is NOT representative learner-state recovery or staging PITR/RPO/RTO evidence. A populated synthetic drill would strengthen this before final acceptance.
- Local HTTP S3 emulator probe initially passed4 checks (versions+marker setup, signed read/checksum, complete single erasure/prefix isolation, content namespace guard). `artifacts/storage-contract.json`. Review then found repeated erasure could create a new delete marker when absent. **The script now has a fifth assertion and must be rerun after merging backend fce9aeb. The existing4-check artifact does not prove that fix.**

### Native/macOS evidence

Actual macOS CI is available; never call it externally unavailable and never call Linux inspection a native build.

- Run41787679691: invalid generated Swift hyphenated identifiers; fixed by root generator normalization.
- Run41788668062 (`e139850`): app compiled; unit failures exposed half-surrogate selection and absent resource fixtures; UI startup blocked. Fixed UTF16 boundary validation, XcodeGen resources, test state and ad-hoc simulator signing.
- Run41791306820 (`2f44457`): Python/admin/infra passed; iOS never built because setup-python3.12.14 arm64 missing for macOS15.8.2. CI now uses3.12.10 ONLY for the isolated macOS mock-provider backend; Linux/Docker stay3.12.14. This is documented compatibility, not a deployed Python downgrade.
- Run **41791860517**, commit **`21fde67`**, https://github.com/ZiyFaw/language-learning/actions/runs/41791860517 : **native build succeeded; ALL18 native unit tests passed** (Authentication3, Domain5, GeneratedContract2, GRDB8). Integrated **all-four structural journey**, speaking early exit, writing worker/revision, and large-text settings journey passed against real API/PostgreSQL with mock AI. Overall CI FAILED: settings tests tapped the outer SwiftUI row instead of nested native UISwitch, reading final header selector differed from uppercase Section rendering, and failed async XCTest assertions leaked into later test cases.
- Fix `9d7c365` targets the actual nested switch and asserts transitions, retains all16 saved-server-state checks, uses a stable progress identifier with selected1/all-four0 assertions, and throwing async requirements to avoid orphan tasks. It does not weaken product acceptance. Latest source also adds crash recovery, audio retention, frozen answer/write atomicity tests.
- Latest PR CI inspected at handoff is **41793821905**, source **`25d978cdd6293573b8eb6c525fe5578872d0e862`**, https://github.com/ZiyFaw/language-learning/actions/runs/41793821905 — **COMPLETED, overall FAILURE** at final handoff check. Python, admin and infrastructure jobs PASSED. Native build and **all20 unit tests PASSED**. **8 of9 UI tests PASSED**, including all16 module selections, full four-skill structural flow, preference-change scope, reading assistance/replacement/restart, speaking early exit, writing, large text, and authentication. The ONLY remaining UI failure is `IntegratedJourneys.swift:175`, `testInterruptedSpeakingPreservesCommittedUseAndRequiresResume`: it GETs the **cycle** and expects state `active`, but receives `ready`. The earlier checks that the resumed conversation is paused and preserves1 success passed. Investigate the cycle-state contract/implementation versus the test assumption; do not blindly weaken the assertion. Detailed log is `/tmp/language-ci-41793821905.log`. This run does not include the six subsequent local implementation commits or the unmerged backend privacy fixes.
- Detailed logs on disk: `/tmp/language-ci-41788668062.log`, `/tmp/language-ci-41791306820.log`, `/tmp/language-ci-41791860517.log`, `/tmp/language-ci-41793821905.log`. CI now prints xcresult summary; UI failure hierarchy is logged. Artifact download through `gh run download` redirected to Azure storage but returned403 even with valid URL; logs were accessible. Do not claim downloaded xcresult evidence. Native artifacts remain attached to private CI for authorized access.

## Highest-priority remaining engineering work

1. **Merge/review backend `fce9aeb` + `ff46781`, then execute tests.** Exact-key S3 erasure now loops first-page versions/markers until empty and does not create a marker on missing-key retry; tests cover1002 versions, null versions and adjacent prefixes. Cross-actor admin audit notes linked to learner resources are redacted on deletion; all audit free text expires30days. Root has NOT integrated or verified these commits yet.
2. **Fix the newly confirmed privacy retention gap, still unimplemented:** `expire_retained_data` clears writing feedback/evidence/improvement but retains freeform `WritingRow.assessment.error_categories`; it also retains freeform `OpportunityRow.evidence.uncertainty_reason`. A provider may quote learner text in either. Delivery reproduced this with synthetic31-day-old records: writing text erased, BOTH fields still retained. Use a strict minimal-data allowlist or clear these fields consistently in every duplicate evidence ledger, add real PostgreSQL retention/deletion regressions. Do not erase required scoring/outcome history or replay denominators. Backend owns the fix; delivery has the reproduction context.
3. **Resolve the single current macOS UI failure (cycle state ready vs active at IntegratedJourneys.swift:175), then test the final integrated commit.** All native modules exist; the full structural journey has passed once, but current source/last privacy/native changes require actual current-source CI. Keep physical-device/live-language gates separate.
4. **Run complete current PostgreSQL suite/migrations, contracts, lint/types/admin tests, final container smoke, updated storage probe and Terraform checks.** Fix every real failure. Include recovery after crash/35-day quote expiry, sibling correction/invalidation replay, duplicate requests/worker recovery, all16 scopes, offline activate+answer ordering, history/reactivation, and cross-actor privacy notes.
5. **Review deployment script against scoped IAM** (both integrated; static/mocked tests passed separately). No live deploy. Ensure schedule/worker versions and rollback remain private and bounded. Independent agents' agreement is only code review, not operational cloud evidence.
6. **Finish durable evidence/traceability, README/runbooks, PR body and issue statuses.** Record exact final commit/commands/results. Source docs/board may lag. Do not close external-gated work packages merely because source exists. Recheck repository private/owner. Mark PR ready and merge ONLY after applicable current-source checks and code review pass. Branch-protection403 remains explicit owner handoff; user already authorized routine PR merge.
7. Final user response must include private repository/final commit, concise implemented features, exact setup/run instructions, actual build/test/evaluation evidence/CI artifacts, and separately remaining external/human/distribution gates. Do not claim complete live Mandarin validation or deployment.

## Environment, commands, services and artifacts

Current machine: Linux `/workspace`, bash, workspace-write with `/workspace` and `/tmp` writable; network restricted per command. Read cloud-runtime skill if starting fresh in this managed environment. Tools run via `functions.exec`/`tools.exec_command`; use additional sandbox network permission for relevant commands. Batch independent reads/tests, keep edits/merges/dependencies sequential. No long blocking tool waits >60s; give concise progress at least every60s. Do not change shared code while a full-suite process is still importing/running it.

Python: `/workspace/language-learning/.venv/bin/python`; `uv` installed, use `UV_CACHE_DIR=/tmp/uv-cache`. User's home is read-only for tools: isolated `uv tool run` additionally needs `UV_TOOL_DIR=/tmp/language-tools UV_TOOL_BIN_DIR=/tmp/language-tools-bin`. Avoid changing HOME.

PostgreSQL Docker container: `language-learning-postgres`, postgres16.8, loopback55432. Disposable database `backend_test`, user `learner`, password `local-development-only` (deliberately non-secret local fixture credential). Tests make isolated schemas; do not point them at real learner data.

```bash
cd /workspace/language-learning
export DATABASE_URL='postgresql+psycopg://learner:local-development-only@127.0.0.1:55432/backend_test'
export SYSTEM_DATABASE_URL="$DATABASE_URL"
export TEST_DATABASE_URL="$DATABASE_URL"
.venv/bin/python -m alembic -c services/api/alembic.ini upgrade head
.venv/bin/python scripts/generate_contracts.py
.venv/bin/ruff check packages services tests content evals scripts
.venv/bin/ruff format --check packages services tests content evals scripts
.venv/bin/mypy packages/contracts/models.py --follow-imports=silent
.venv/bin/python scripts/ops/secret_scan.py
.venv/bin/python -m pytest -q --junitxml=artifacts/python-tests.xml
.venv/bin/python scripts/ops/verify_junit.py artifacts/python-tests.xml
```

Use a network-enabled root execution for PostgreSQL tests. Then inspect generated diff/commit under root ownership. Pure tests can be local/sandboxed. A skipped PostgreSQL suite is not validation.

Admin dependencies/node_modules exist in CONTENT WORKTREE, not necessarily root:

```bash
cd /workspace/language-learning-worktrees/content/apps/admin
npm test
npm run build
```

Global Playwright available via `require('/opt/codex/runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright')`, browser `/usr/bin/chromium`. Root browser script `/tmp/language-admin-integrated.cjs`; run with network permission. Vite process currently serves content worktree on127.0.0.1:5173, proxying API8000. API process currently pid25586/session18984 on8000 was started before the latest root merges; restart it before testing latest behavior, using explicit development auth/mock provider/demo and fixture DB. Do not indiscriminately kill unrelated processes.

Current HTTP S3 emulator: **Moto5.1.4** on127.0.0.1:4566, session9451, isolated temporary uv tool environment. Credentials `test`/`test`, regionus-east-1; bucket `language-learning-development`, versioning enabled. It is mock infrastructure over real HTTP/SDK, not live AWS. Full LocalStack4.3.0 Docker image consumed the32GB VFS-backed workspace and failed ENOSPC; ONLY that newly downloaded image was removed, freeing18GB. Do not repeat the large LocalStack pull here. Empty named LocalStack volume/network may remain; no user data was removed.

```bash
# If the small emulator needs restarting (network-enabled root call):
UV_CACHE_DIR=/tmp/uv-cache UV_TOOL_DIR=/tmp/language-tools UV_TOOL_BIN_DIR=/tmp/language-tools-bin \
  uv tool run --from 'moto[server]==5.1.4' moto_server --host 127.0.0.1 --port 4566
# After fce9aeb is integrated, against the existing versioned emulator bucket:
AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test AWS_DEFAULT_REGION=us-east-1 \
  .venv/bin/python scripts/ops/verify_storage.py --endpoint http://127.0.0.1:4566 --report artifacts/storage-contract.json
```

The probe only uses synthetic unique learners/storage-contract-* keys and rejects nonlocal endpoints. Old probe cleanup may have left synthetic delete markers; corrected adapter and final assertion should demonstrate idempotent removal. Never clean unrelated content/learner keys.

Terraform binary `/tmp/language-learning-terraform/terraform`, official1.10.5 archive SHA256 `0566a24f5332098b15716ebc394be503f4094acba5ba529bf5eb0698ed5e2a90`. Providers installed in AI worktree; root initialized both runtime and bootstrap at6.20.0. Provider RPC needs root network permission even for validate/test. Commands:

```bash
/tmp/language-learning-terraform/terraform -chdir=/workspace/language-learning-worktrees/ai/infra/terraform validate
/tmp/language-learning-terraform/terraform -chdir=/workspace/language-learning-worktrees/ai/infra/terraform test
/tmp/language-learning-terraform/terraform -chdir=/workspace/language-learning-worktrees/ai/infra/bootstrap validate
```

Never run real `terraform apply` or deployment workflows as part of this unfinished verification. The fifth `terraform test` run is mock-provider-only apply and has no AWS effects.

Container build uses inherited proxy CA as a build secret; do not disable TLS or embed session CA:

```bash
docker --host unix:///var/run/docker.sock build --secret id=proxy_ca,src="$CODEX_PROXY_CERT" -t language-learning:local .
```

Keep runtime explicit dev/test for local smoke; default image uses production OIDC. Last successful smoke ran uid10001, loopbackport18000 and fixture PostgreSQL, then its scoped container was stopped/removed. Source changes mean rebuild before final claim.

Restore helper:

```bash
python scripts/ops/local_restore_drill.py --container language-learning-postgres --source backend_test \
  --execute-local-fixture-drill --report artifacts/local-restore.json
```

Quiesce source fixture writers first. It creates/drops only a unique restore database, and removes its temporary dump. Keep private learner data/dumps out of Git and artifacts.

CI: macOS15, Xcode16.4/iOS18.5, XcodeGen2.42.0 pinned SHA; simulator **ad-hoc signing enabled** (`CODE_SIGN_IDENTITY=- CODE_SIGNING_ALLOWED=YES DEVELOPMENT_TEAM=''`) to exercise actual Keychain without Apple credentials. GRDB7.0.0 exact package revision pinned. Do not revert to CODE_SIGNING_ALLOWED=NO or unavailable Xcode16.2 runtime. Hosted CI starts its own isolated PostgreSQL/API/mock worker and guarded synthetic audio fixture. No physical-device or live-language claim follows.

Useful GitHub commands (root network-enabled):

```bash
gh run view 41793821905 --repo ZiyFaw/language-learning --json status,conclusion,jobs
gh run view 41793821905 --repo ZiyFaw/language-learning --log-failed > /tmp/latest-native-ci.log
gh pr view 1 --repo ZiyFaw/language-learning --json state,isDraft,headRefOid,url
gh api repos/ZiyFaw/language-learning --jq '{full_name,private,default_branch}'
```

Ignored artifacts currently: `artifacts/python-tests.xml`, `admin-authorization.png`, `storage-contract.json`, `local-restore.json`. Preserve them locally; commit concise non-sensitive verification records, not raw learner data. Relevant logs and helper scripts under/tmp are ephemeral: reproduce or document necessary commands in the repository before declaring completion.

## Genuine external gates (not excuses to skip independent engineering)

- No real AI credentials/approved provider resources: real adapters/recovery/contracts exist, but live speech/grading quality and held-out evaluation remain blocked.
- No qualified human Mandarin reviewer or reviewed production corpus/held-out dataset/source-rights approval. Demo and synthetic audio remain unreviewed/test-only. Publication/pilot gates stay intact.
- No approved AWS account/resource bindings/budget/secrets/private DNS/TLS/VPN access: no real apply/deploy, IAM/KMS/RDS TLS/PITR/load/SLO/alert-delivery verification. Automation is prepared; local/mocked results are bounded evidence.
- No physical iPhone/microphone/Bluetooth/VoiceOver human session. Simulator and large-type tests are useful but insufficient for those gates.
- No Apple team/signing certificates/profile/App Store Connect key or approved private learner pilot. Manual distribution automation exists; no signed IPA/TestFlight delivery has run.
- No multi-week delayed-retention pilot. Do not call immediate perfect performance proof of lasting retention.
- GitHub protection/settings403: owner must apply available controls through an authorized interface. Repository remains private; no collaborators added.

Continue autonomously within authorized scope. Ask only for truly necessary missing human/external capability after completing concrete independent work. Keep exact resumable next actions and honest remaining gates. The immediate next action is to inspect the current CI result, integrate the two ready backend commits, fix the still-open free-text retention fields, and rerun the complete current-source verification.
