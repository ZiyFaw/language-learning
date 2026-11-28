# Manual private backend deployment and rollback

Prepared automation: `.github/workflows/backend-deploy.yml` and `scripts/ops/deploy_backend.py`. No deployment has been executed. AWS access, approved environment capacity/budget, configured secrets and real staging verification remain unavailable. The workflow does not run Terraform, create infrastructure, alter service counts, enable schedules or expose a public endpoint.

Prerequisites for each existing `staging` or `production` GitHub environment:

1. An authorized operator has provisioned the reviewed private Terraform configuration within the existing approved budget. Both ECS services already have approved desired counts above zero. Deployment deliberately refuses to scale a zero-capacity environment.
2. Database/OIDC/AI secrets are populated; database URLs enforce `sslmode=verify-full`, with the image's pinned RDS CA trust. Runtime and migration database roles have their separate scoped privileges. Private networking has approved routes to required dependencies.
3. The repository environment supplies non-secret variable `DEPLOY_CONFIG_JSON` from reviewed Terraform outputs, in this shape (replace every identifier with actual existing resources):

```json
{
  "region": "us-east-1",
  "role_arn": "arn:aws:iam::123456789012:role/language-learning-staging-github-deploy",
  "cluster": "language-learning-staging",
  "subnets": ["subnet-12345678", "subnet-87654321"],
  "security_group": "sg-12345678",
  "task_definitions": {
    "api": "arn:aws:ecs:us-east-1:123456789012:task-definition/language-learning-staging-api:1",
    "worker": "arn:aws:ecs:us-east-1:123456789012:task-definition/language-learning-staging-worker:1",
    "migration": "arn:aws:ecs:us-east-1:123456789012:task-definition/language-learning-staging-migration:1",
    "retention": "arn:aws:ecs:us-east-1:123456789012:task-definition/language-learning-staging-retention:1",
    "generation": "arn:aws:ecs:us-east-1:123456789012:task-definition/language-learning-staging-generation:1"
  }
}
```

4. The deploy role trusts only `repo:ZiyFaw/language-learning:environment:<environment>` and AWS audience. The role's publish/register/update policies must match the current checked-in IAM policy. It cannot create cloud infrastructure and can pass only known ECS/scheduler roles. IAM scopes service/task-family/cluster/role identities; the helper enforces the configured private subnets/security group and single-task schedule capacity before promotion or rollback. Human gate owners have accepted applicable content/provider/privacy/device evidence before promoting an ordinary-learner build.

Run the manual workflow on the exact reviewed commit, selecting environment and `mode=deploy`. A successful full CI run for that exact SHA is mandatory. The workflow obtains short-lived AWS credentials through GitHub OIDC; it does not store AWS keys. It builds one image, pushes the same bytes to the two existing immutable ECR repositories, records both content digests, and registers five task revisions by changing only the existing template images and mandatory ownership tags. Source commit/run IDs form the immutable tags.

The migration task runs once as an explicit deployment step in private subnets, and its task ARN is recorded before waiting. A nonzero exit or unavailable result prevents service updates. Investigate any `migration_failed_or_unconfirmed` receipt and the recorded task before retrying; a timeout is not proof that the task stopped. Never run a competing migration blindly. Migrations must remain expand/contract compatible with the prior application.

After successful migration, the workflow updates API/worker task references without changing desired counts or network settings, waits for stable services, verifies the requested revisions remained current, and checks the internal ALB's `/health/ready` target health. It then updates retention/generation schedules to the new worker image while preserving recurrence, state, network configuration and retry/DLQ settings. Disabled schedules stay disabled. Preflight rejects schedule drift from the configured cluster/role, single-task Fargate capacity or private subnets/security group before building or changing resources.

On rollout/readiness failure the automation attempts to restore previous registered application task digests and schedule task references. Both scheduled workers are validated before either service is changed by direct or automatic rollback; each schedule is also revalidated immediately before its update. If either preflight rejects drift, rollback leaves service references untouched and requires inspection of the failed rollout receipt. It never downgrades the database. A thirty-day private artifact `backend-deployment-<environment>-<run-id>` records previous/new task ARNs, image digests, migration task and status without secret values. If automatic rollback fails or the workflow is interrupted, inspect this receipt and service state before proceeding.

For a manual application rollback, choose `mode=rollback` and the numeric deployment run ID containing the receipt. The workflow verifies its source workflow, environment and task-family/account boundaries, requires prior images to be immutable digests in the approved ECR registry, restores previous task references and rechecks service/internal health. A schema incompatibility requires a forward fix; the rollback path cannot undo destructive migrations.

Local validation: `uv run pytest tests/integration/test_deployment.py -q` verifies configuration rejection, nonroot template preservation, mandatory tags, migration-before-rollout, failure gating/rollback receipts, disabled-schedule preservation, network/capacity/identity drift rejection, and both-schedule preflight before any direct/automatic rollback service mutation with service doubles. These tests do not establish actual IAM authorization, cloud rollout, private connectivity or recovery time; those remain staging acceptance evidence.
