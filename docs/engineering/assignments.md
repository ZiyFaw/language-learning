# Assignments and ownership

Updated 2026-11-04. Continuation base `44e271cb34893e1a8d71ef4e12c93c47a53c6d19`, wire contract1.0.1/policy1.1.0; coordinator integrated reviewed commits on `feat/core-application`, [PR #1](https://github.com/ZiyFaw/language-learning/pull/1). Source specification copies and source hashes remain unchanged. The current board supersedes initial setup-era blocked/remaining states.

| Lane / agent | Branch / worktree | Ownership | Current outcome / activity |
|---|---|---|---|
| Backend (`backend`) | resume/backend; worktrees/backend | services/api, tests/backend; single Alembic history | PostgreSQL API, auth, cycles, canonical effects, sync/privacy/content jobs integrated; runtime/security fixes and review |
| Learning (`learning`) | resume/learning; worktrees/learning | packages/learning, tests/learning, tests/system | Deterministic exact scoring/FSRS/planning/mastery and real-PG system acceptance integrated; regression review |
| iOS (`ios`) | resume/ios; worktrees/ios | apps/ios except Generated; sole Xcode/SPM/composition owner | Native features/local persistence/audio/UI tests implemented; resolving actual macOS build/UI failures |
| Content (`content`) | resume/content; worktrees/content | content, packages/language_packs, apps/admin, tests/content | Catalog/content/generation/editorial/admin integrated; strict human-review gates retained; structural-audio/native integration support |
| AI (`ai`) | resume/ai; worktrees/ai | packages/ai_adapters, services/workers, evals, tests/ai; transferred infra ownership | Provider contracts/mock orchestration/evaluation and private Terraform integrated; live-provider/cloud checks blocked |
| Delivery (`delivery`) | resume/delivery; worktrees/delivery | .github, Dockerfile, compose, Makefile, scripts/ops except root-owned verify_storage.py, docs/runbooks; engineering status docs except root-owned HANDOFF.md; tests/integration/test_deployment.py and tests/delivery | CI/tooling/signing preparation integrated; runtime-source ownership fix and durable status refresh; nativeCI remains in progress |
| Coordinator | feat/core-application; /workspace/language-learning | packages/contracts, generated schemas/Swift/OpenAPI, root dependencies/locks, integration/review and remote actions | Owns final checks/merges; only executor of network commands while agent network-permission calls stall |

Each continuation worktree starts at `44e271c`, except backend at `ff46781` to preserve its two unmerged privacy commits. Backend owns the confirmed retained free-text gap and guided-conversation cycle-state defect. Every lane uses its own worktree. No agent may edit another lane's checkout. Shared contract changes go through coordinator; migrations through backend owner; app composition/SPM locks through iOS owner; infrastructure through AI owner after explicit transfer. No parallel Terraform apply. Root controls root dependency locks and production secrets.

Isolation: root-managed PostgreSQL16 on loopback55432/databasebackend_test for disposable fixtures; system tests create unique schemas. macOS CI uses ephemeral PG16 on55433 and API8000 with mock provider and test-only structural audio. Native tests use unique subjects. Neither local nor CI data is production learner data.

Handoff remains: branch/commit, exact changed behavior, interface/migration impact, checks actually executed, limitations and next integration action. Tests against a mock do not close a live-provider or qualified-language-review package. Completion requires coordinator review and applicable integrated checks; PR/main completion remains separate from an agent's source commit.
