# Assignments and ownership

## Personal offline practice — 2026-11-19

Base `6e5fb92`; integration branch `feat/personal-offline-practice`. The user's current
authorization covers independent implementation and validation of a personal app.
Existing unreviewed content keeps its labels; local practice never grants formal mastery.

| Lane | Branch / isolated worktree | Owned paths |
|---|---|---|
| Core | `feat/personal-practice-core` / `ll-core` | New personal domain, model, unit tests |
| iOS UI | `feat/personal-practice-ui` / `ll-ui` | New personal screens and UI journeys |
| Content/backend | `fix/starter-revisions-pack` / `ll-pack` | Personal pack generator/resources/tests; starter API revision checks |
| Delivery | `test/personal-practice-delivery` / `ll-delivery` | CI, unsigned iPhone workflow, iOS and starter setup guides |
| Coordinator | `feat/personal-offline-practice` / `language-learning-app` | App composition, Xcode resources, audio/store isolation, legacy client, integration |
| Independent review | Read-only across the above | Lifecycle, persistence, resource packaging, isolation and verification review |

All lanes use the existing wire contract; the optional starter revision envelope is
backward compatible. No canonical learning-policy changes, production content approval,
live-provider calls or infrastructure apply are part of this implementation.

Updated 2026-11-04. Reviewed runtime `0badeaa469ad689e10a297191b745d2fedcde488`; populated restore helper integration `fb9f44d0bdf3c0bbd75f0a75d5781ff2d0e6d9a9`, wire contract1.0.1/policy1.1.0; coordinator integrated reviewed commits on `feat/core-application`, [PR #1](https://github.com/ZiyFaw/language-learning/pull/1). Both imported source-document hashes were reverified unchanged. The current board supersedes initial setup-era blocked/remaining states.

| Lane / agent | Branch / worktree | Ownership | Current outcome / activity |
|---|---|---|---|
| Backend (`backend`) | resume/backend; worktrees/backend | services/api, tests/backend; single Alembic history | Lifecycle/privacy/source-age/receipt/support-concurrency fixes integrated and reviewed; representative-data 0001→0004→0008 regression passed in final 246-test PostgreSQL suite |
| Learning (`learning`) | resume/learning; worktrees/learning | packages/learning, tests/learning, tests/system | Deterministic exact scoring/FSRS/planning/mastery and real-PG system acceptance integrated; regression review |
| iOS (`ios`) | resume/ios; worktrees/ios | apps/ios except Generated; sole Xcode/SPM/composition owner | Native recovery/expired creation-receipt and paused-audio guards integrated; macOS run 41840732600 passed build, 27 units and 9 UI tests |
| Content (`content`) | resume/content; worktrees/content | content, packages/language_packs, apps/admin, tests/content | Catalog/content/generation/editorial/admin integrated; strict human-review gates retained; structural-audio/native integration support |
| AI (`ai`) | resume/ai; worktrees/ai | packages/ai_adapters, services/workers, evals, tests/ai; transferred infra ownership | Transport disconnect/retention and trusted assessment provenance fixes integrated; Terraform validation/5 mocked checks passed; live-provider/cloud gates remain |
| Delivery (`delivery`) | resume/delivery; worktrees/delivery | .github, Dockerfile, compose, Makefile, scripts/ops except root-owned verify_storage.py, docs/runbooks; engineering status docs except root-owned HANDOFF.md; tests/integration/test_deployment.py and tests/delivery | Rollback preflight and guarded all-four restore fixture integrated; local populated restore passed; evidence/docs reconciliation complete; runtime-source CI passed |
| Coordinator | feat/core-application; /workspace/language-learning | packages/contracts, generated schemas/Swift/OpenAPI, root dependencies/locks, integration/review and remote actions | Owns final checks/merges; only executor of network commands while agent network-permission calls stall |

The six continuation branches and independently reviewed fixes are integrated. Integration d907289 (runtime 0badeaa, fixture helper and upgrade regression) passed 246 tests with real PostgreSQL and zero skips in 45.737 seconds. Previously confirmed retained-free-text and guided-cycle lifecycle defects are fixed and covered by the PostgreSQL run. The full run includes representative-data migration/backfill checks; runtime-source native CI passed; final PR head must also pass CI before merge. Every lane uses its own worktree. No agent may edit another lane's checkout. Shared contract changes go through coordinator; migrations through backend owner; app composition/SPM locks through iOS owner; infrastructure through AI owner after explicit transfer. No parallel Terraform apply. Root controls root dependency locks and production secrets.

Isolation: root-managed PostgreSQL16 on loopback55432/databasebackend_test for disposable fixtures; system tests create unique schemas. macOS CI uses ephemeral PG16 on55433 and API8000 with mock provider and test-only structural audio. Native tests use unique subjects. Neither local nor CI data is production learner data.

Handoff remains: branch/commit, exact changed behavior, interface/migration impact, checks actually executed, limitations and next integration action. Tests against a mock do not close a live-provider or qualified-language-review package. Completion requires coordinator review and applicable integrated checks; PR/main completion remains separate from an agent's source commit.
