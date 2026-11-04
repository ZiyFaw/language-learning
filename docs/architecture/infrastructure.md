# AWS infrastructure and private deployment

OPS-02 is implemented as reviewable Terraform under `infra/terraform`. No cloud account, deployment region, budget or AWS credentials has been approved/configured for this session, so nothing has been applied and no service spend was initiated. Staging/production use distinct backend keys, VPC CIDRs, databases, Cognito pools, roles, buckets, queues and secrets. Both applications remain behind an internal HTTPS ALB; no public application listener exists.

The stack contains a two-AZ VPC, private Fargate API/worker tasks, private PostgreSQL 16 with TLS/encryption/backups and deletion protection, immutable encrypted ECR repositories, private versioned S3 storage, KMS-encrypted SQS and dead-letter queue, scoped execution/application/deployment roles, managed Cognito authorization-code identity, optional Apple federation, logs, a queue alarm, optional existing-owner budget alerts, and scheduled retention/content generation tasks. The deploy role binds GitHub OIDC audience `sts.amazonaws.com` and the exact `repo:ZiyFaw/language-learning:environment:<environment>` subject. Actual repository ID is 1445234196, owner ID 91835025; verify those before configuring the deployment environment. AWS does not expose GitHub custom repository_id as a default condition key, so the default supported subject is used rather than inventing an enforced claim.

Application/worker/migration images must include SHA256 digests. Images use the same Docker build and installed virtualenv; no network dependency installation occurs at startup. API serves `services.api.app.main:create_app --factory` with access logging disabled. Migrations run once via the separate migration task, not from every API replica.

## State and credentials

Terraform 1.10.5 and AWS provider 6.20.0 are pinned. Provider 5.94.0 lacked Cognito refresh-token rotation; the upgrade and compatibility boundary are recorded in [ADR 0004](../decisions/0004-identity-token-rotation.md). `infra/bootstrap` can create an encrypted private versioned state bucket and optional account GitHub OIDC provider; reuse existing approved resources where available. Backend examples use native S3 state lockfiles and distinct keys. Bootstrap and any apply are separate reviewed operations and incur resource costs.

The deployment role supports pushing only the two environment ECR repositories, registering tagged revisions of the five task families, running the migration task in the environment cluster, updating its API/worker services, and updating its two maintenance schedules. Registration requires `Project=language-learning`, the exact `Environment`, `RepositoryID=1445234196`, and `ManagedBy=GitHubActions` request tags. Only ECR authentication and ECS registration use `Resource="*"`, because those AWS actions do not support resource-level ARNs; registration still requires the tags and all role passing remains restricted to this environment. Deployment must update retention and generation schedules to the newly tested worker image as well as rolling the API and writing worker, preserving whether those schedules are enabled. Existing task revisions remain available for rollback. Live AWS IAM behavior and authenticated plans remain deployment-verification gates.

Application secrets are empty Secrets Manager resources: database connection URL, migration database URL and provider API key. Terraform never accepts their values. Populate them through the approved secret-management process. Use separate PostgreSQL roles: application role only required table DML; migration role owns schema DDL. The RDS master password is managed by AWS and its secret is not granted to application tasks. PostgreSQL URLs must use `sslmode=verify-full` and the current RDS trust roots in the image. No secret or state file belongs in Git.

Optional Apple federation requires an Apple team, Services ID, key and registered callback domain. Terraform's Cognito provider interface stores the Apple private key in encrypted state when used; prefer an approved out-of-band Cognito identity setup if state must not contain this credential. An empty/default setup does not claim Sign in with Apple verification. Cognito token revocation and short access lifetimes are configured. Refresh-token rotation and mobile Apple-login validation remain distribution checks against the actual identity service.

## Networking and retention

AWS interface endpoints allow ECR, logs, Secrets Manager and SQS access without general egress. S3 has a gateway endpoint. `provider_egress_enabled` explicitly adds a NAT gateway and HTTPS outbound access for approved AI providers and hosted OIDC/JWKS. It defaults off; task desired counts default zero and schedules disabled until secrets, migrations, private routing and access are ready. Configure private DNS, certificate and VPN/approved internal routing before testing iOS access. Provider/identity calls cannot work without their egress path; enabling NAT is a separately reviewed cost/configuration choice. A production multi-AZ NAT or controlled egress proxy may replace this initial single NAT after availability/cost review.

Enable `enable_scheduled_jobs=true` when the application runs. EventBridge Scheduler invokes `python -m services.api.app.privacy` every 15 minutes and `python -m content.worker` every five minutes. Jobs have retries and a DLQ. Cleanup removes processed raw audio immediately through the backend and applies the 24-hour maximum/30-day text retention rules; the S3 `learners/` lifecycle is a secondary cleanup defense, not a strict wall-clock guarantee. Versioned-object erasure must remove every version, not leave delete markers. Published content lives under `content/` and retains immutable versions; it is not subject to the learner-audio expiry. Signed S3 URLs provide private downloads; CloudFront is a later delivery optimization, not required to expose the private pilot publicly.

## Commands and evidence

From the repository root:

```sh
terraform -chdir=infra/terraform init -backend=false
terraform -chdir=infra/terraform fmt -check
terraform -chdir=infra/terraform validate
terraform -chdir=infra/terraform test
```

With an approved account and reviewed region/budget, copy `infra/environments/<environment>/example.tfvars` to a gitignored local configuration, replace all placeholder ARNs/digests, initialize the corresponding state backend and create a saved plan for review. Do not apply the examples. Example backends are configuration templates, not existing resources.

```sh
terraform -chdir=infra/terraform init -reconfigure -backend-config=../environments/staging/backend.hcl
terraform -chdir=infra/terraform plan -var-file=../environments/staging/deployment.tfvars -out=review.tfplan
```

Validation status: Terraform binary checksum verified against official SHA256SUMS; local formatting passes; root executed provider init with verified HashiCorp signature and schema validation successfully. Mock-provider tests exercise privacy/encryption, zero startup workloads, no implicit NAT, scheduled retention, production isolation, backups and scoped deployment trust. They do not establish cloud reachability, AWS entitlement, capacity, latency, PITR recoverability or provider availability. Real account plan/apply, a measured restore drill (15-minute RPO/four-hour RTO), alert delivery, signing, qualified language evaluation and pilot readiness remain blocked external operations.
