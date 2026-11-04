# Active assignments

All lanes start at 93cedd0, contract 1.0.0. Each works in `/workspace/language-learning-worktrees/<lane>`, branch `feat/<lane>`. Coordinator reviews commits before local merge. G0 remote repository and G1 remote merge are blocked; no acceptance gate is waived.

| Lane | Packages | Owned paths | State |
|---|---|---|---|
| Backend | BACKEND, CORE-04 service layer, SYNC, PRIVACY | services/api, tests/backend; sole Alembic owner | Active |
| Learning | CORE pure rules, PLAN | packages/learning, tests/learning | Active |
| iOS | IOS-01..11 | apps/ios except Generated; sole Xcode/SPM owner | Active |
| Content | CATALOG, CONTENT, ADMIN | content, packages/language_packs, apps/admin, tests/content | Active |
| AI | AI, worker jobs and evals | packages/ai_adapters, services/workers, evals, tests/ai | Active |
| Delivery | OPS, QA automation | .github, infra, compose, Dockerfile, Makefile, scripts/ops, tests/integration, docs/runbooks | Active |
| Coordinator | REPO, CONTRACT, integration | packages/contracts, generated schemas/clients, root locks, documentation | Active |

Dependencies and acceptance criteria are the package tables in implementation-plan-v1.1.md. Contracts and DB migration changes are serialized. Backend calls pure learning functions, AI evidence adapters and content validators; consumers coordinate response shapes before implementation. No consumer is Done against a fixture alone.

Resources: backend PostgreSQL port 55432/database backend_test; delivery qa_test; per-worktree temporary outputs. macOS simulator unavailable; CI configured by delivery. No Terraform apply or shared cloud mutation.

Handoff: branch + commit, behavior, owned files, interface/migration effects, commands and actual results, omissions/blockers, next integration action. Root accepts only after review and relevant integrated tests.
