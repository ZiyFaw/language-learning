# External blockers and resumable actions

## B01 GitHub repository creation — resolved
Observed 2026-11-04. GitHub connector profile and network-enabled `gh api user --jq .login` both identify ZiyFaw (91835025). Connector list has 22 repositories, target absent. `gh repo view ZiyFaw/language-learning` cannot resolve. `gh repo create ZiyFaw/language-learning --private --description ...` fails `GraphQL: Resource not accessible by integration (createRepository)`. No creation/settings tool is exposed by connector. No repository created; no private visibility claim; no remote commit/CI/PR/protection.
Resolved: owner created repository manually. Verified owner ZiyFaw, private=true, numeric ID 1445234196 / node ID R_kgDOViSGFA. Initial commit 1dbbe580eb8cf49cff46862cb600c1c966b5ad0f contained only README.md, preserved through unrelated-history merge. Re-read owner/id/isPrivate, inspect remote contents and default branch before any push; do not assume still empty. Record immutable repository ID. Push reviewed commits through PR, run checks, inspect protection entitlement and set supported protections. No collaborators or public publication.

## B02 macOS, Apple signing and devices
Environment is Linux, no Swift/Xcode toolchain. No available remote target repository to execute macOS Actions yet. Native build/UI/accessibility/audio acceptance pending. Next: run provided macOS workflow after B01, inspect logs, fix build errors; use physical iPhone checklist. Signing requires an approved developer team; no account or paid service created.

## B03 live providers, cloud and language quality
Cloud environment reports no configured secrets, runtime variables or outbound identities. No approved AI provider or cloud account/budget is available. Test adapters/configuration and deterministic evidence checks locally; no live quality/latency claims. Next: configure approved staging access and model versions, reviewed held-out material and qualified Mandarin reviewers; execute benchmark gates (85% exact writing agreement per dimension, <5% false acceptance) with sample sizes/intervals. Production content review remains mandatory. No paid provisioning.

## B04 pilot and production readiness
Qualified human review, physical audio, privacy/support owner, source-rights decisions, and multi-week delayed-retention pilot remain external acceptance dependencies. Demo generation does not satisfy them. No ordinary learner recruitment or public distribution.

## B05 repository controls
After repository creation, both `PATCH /repos/ZiyFaw/language-learning` and `PUT /repos/ZiyFaw/language-learning/branches/main/protection` return HTTP 403 `Resource not accessible by integration`. The API reports the actor's admin permission, but the integration lacks the mutation capability. Account-plan entitlement therefore remains unverified; do not claim server-enforced protection. Owner-controlled PR merge after review and actual successful checks is the fallback. Owner can apply required ci-gate, force-push/deletion protection and conversation resolution using an authorized settings interface; no extra collaborator is required or added.
