locals {

  ecs_trust = jsonencode({
    Version = "2012-10-17", Statement = [{
      Effect = "Allow", Principal = {
        Service = "ecs-tasks.amazonaws.com"
        }, Action = "sts:AssumeRole", Condition = {
        StringEquals = {
          "aws:SourceAccount" = local.account
          }, ArnLike = {
          "aws:SourceArn" = "arn:${local.partition}:ecs:${var.region}:${local.account}:*"
        }
      }
    }]
  })

}
resource "aws_iam_role" "execution" {
  name               = "${local.name}-execution"
  assume_role_policy = local.ecs_trust
}
resource "aws_iam_role_policy" "execution" {

  role = aws_iam_role.execution.id
  policy = jsonencode({
    Version = "2012-10-17", Statement = [
      {
        Effect = "Allow", Action = ["ecr:GetAuthorizationToken"], Resource = "*"
      },
      {
        Effect = "Allow", Action = ["ecr:BatchCheckLayerAvailability", "ecr:GetDownloadUrlForLayer", "ecr:BatchGetImage"], Resource = "arn:${local.partition}:ecr:${var.region}:${local.account}:repository/language-learning-*"
      },
      {
        Effect = "Allow", Action = ["logs:CreateLogStream", "logs:PutLogEvents"], Resource = "${aws_cloudwatch_log_group.tasks.arn}:*"
      },
      {
        Effect = "Allow", Action = ["secretsmanager:GetSecretValue"], Resource = [for secret in aws_secretsmanager_secret.application : secret.arn]
      },
      {
        Effect = "Allow", Action = ["kms:Decrypt"], Resource = aws_kms_key.data.arn
      }
    ]
  })

}
resource "aws_iam_role" "task" {

  for_each           = local.task_images
  name               = "${local.name}-${each.key}"
  assume_role_policy = local.ecs_trust

}
resource "aws_iam_role_policy" "task" {
  for_each = { for name, role in aws_iam_role.task : name => role if name != "migration" }
  role     = each.value.id
  policy = jsonencode({ Version = "2012-10-17", Statement = concat([
    { Effect = "Allow", Action = ["kms:Decrypt", "kms:GenerateDataKey"], Resource = aws_kms_key.data.arn,
    Condition = { StringEquals = { "kms:ViaService" = ["s3.${var.region}.amazonaws.com", "sqs.${var.region}.amazonaws.com"] } } }
    ], [for statement in [
      { Effect = "Allow", Action = ["s3:GetObject", "s3:PutObject", "s3:DeleteObject", "s3:DeleteObjectVersion"], Resource = ["${aws_s3_bucket.media.arn}/learners/*", "${aws_s3_bucket.media.arn}/content/*"] },
      { Effect = "Allow", Action = ["s3:ListBucket", "s3:ListBucketVersions"], Resource = aws_s3_bucket.media.arn, Condition = { StringLike = { "s3:prefix" = ["learners/*", "content/*"] } } },
      { Effect = "Allow", Action = ["sqs:SendMessage"], Resource = aws_sqs_queue.jobs.arn }
      ] : statement if each.key == "api"], [for statement in [
      { Effect = "Allow", Action = ["cognito-idp:AdminUserGlobalSignOut", "cognito-idp:AdminDeleteUser"], Resource = aws_cognito_user_pool.main.arn },
      { Effect = "Allow", Action = ["s3:DeleteObject", "s3:DeleteObjectVersion"], Resource = "${aws_s3_bucket.media.arn}/learners/*" },
      { Effect = "Allow", Action = ["s3:ListBucket", "s3:ListBucketVersions"], Resource = aws_s3_bucket.media.arn, Condition = { StringLike = { "s3:prefix" = ["learners/*"] } } }
      ] : statement if each.key == "retention"], [for statement in [
      { Effect = "Allow", Action = ["s3:GetObject", "s3:PutObject"], Resource = "${aws_s3_bucket.media.arn}/content/*" }
      ] : statement if each.key == "generation"], [for statement in [
      { Effect = "Allow", Action = ["sqs:ReceiveMessage", "sqs:DeleteMessage", "sqs:ChangeMessageVisibility", "sqs:GetQueueAttributes"], Resource = aws_sqs_queue.jobs.arn }
  ] : statement if each.key == "worker"]) })
}
resource "aws_iam_role" "deployment" {

  name = "${local.name}-github-deploy"
  assume_role_policy = jsonencode({
    Version = "2012-10-17", Statement = [{
      Effect = "Allow", Principal = {
        Federated = var.github_oidc_provider_arn
        }, Action = "sts:AssumeRoleWithWebIdentity", Condition = {
        StringEquals = {
          "token.actions.githubusercontent.com:aud" = "sts.amazonaws.com", "token.actions.githubusercontent.com:sub" = "repo:ZiyFaw/language-learning:environment:${var.environment}"
        }
      }
    }]
  })

}
resource "aws_iam_role_policy" "deployment" {

  role = aws_iam_role.deployment.id
  policy = jsonencode({
    Version = "2012-10-17", Statement = [
      {
        Effect = "Allow", Action = ["ecs:UpdateService", "ecs:DescribeServices"], Resource = [aws_ecs_service.api.id, aws_ecs_service.worker.id]
      },
      {
        Effect = "Allow", Action = ["ecs:RunTask"], Resource = "arn:${local.partition}:ecs:${var.region}:${local.account}:task-definition/${local.name}-migration:*", Condition = {
          ArnEquals = {
            "ecs:cluster" = aws_ecs_cluster.main.arn
          }
        }
      },
      {
        Effect = "Allow", Action = ["iam:PassRole"], Resource = concat([aws_iam_role.execution.arn], [for role in aws_iam_role.task : role.arn]), Condition = {
          StringEquals = {
            "iam:PassedToService" = "ecs-tasks.amazonaws.com"
          }
        }
      },
      {
        Effect = "Allow", Action = ["ecs:DescribeTasks"], Resource = "arn:${local.partition}:ecs:${var.region}:${local.account}:task/${aws_ecs_cluster.main.name}/*"
      },
      {
        Effect = "Allow", Action = ["ecs:DescribeTaskDefinition", "ecs:TagResource"], Resource = [for name in keys(local.task_images) : "arn:${local.partition}:ecs:${var.region}:${local.account}:task-definition/${local.name}-${name}:*"]
      },
      {
        # ECS does not support resource-level authorization for registration. Required request
        # tags plus narrowly scoped PassRole restrict this operation to this release identity.
        Effect = "Allow", Action = ["ecs:RegisterTaskDefinition"], Resource = "*", Condition = {
          StringEquals = {
            "aws:RequestTag/Project"      = "language-learning"
            "aws:RequestTag/Environment"  = var.environment
            "aws:RequestTag/RepositoryID" = "1445234196"
            "aws:RequestTag/ManagedBy"    = "GitHubActions"
          }
          "ForAllValues:StringEquals" = {
            "aws:TagKeys" = ["Project", "Environment", "RepositoryID", "ManagedBy"]
          }
        }
      },
      {
        # ECR authorization tokens have no resource-level ARN; repository operations below do.
        Effect = "Allow", Action = ["ecr:GetAuthorizationToken"], Resource = "*"
      },
      {
        Effect = "Allow", Action = ["ecr:BatchCheckLayerAvailability", "ecr:GetDownloadUrlForLayer", "ecr:BatchGetImage", "ecr:InitiateLayerUpload", "ecr:UploadLayerPart", "ecr:CompleteLayerUpload", "ecr:PutImage", "ecr:DescribeImages"], Resource = [for repository in aws_ecr_repository.images : repository.arn]
      },
      {
        Effect = "Allow", Action = ["scheduler:GetSchedule", "scheduler:UpdateSchedule"], Resource = [for schedule in aws_scheduler_schedule.maintenance : schedule.arn]
      },
      {
        Effect = "Allow", Action = ["elasticloadbalancing:DescribeTargetHealth"], Resource = aws_lb_target_group.api.arn
      },
      {
        Effect = "Allow", Action = ["iam:PassRole"], Resource = aws_iam_role.scheduler.arn, Condition = {
          StringEquals = {
            "iam:PassedToService" = "scheduler.amazonaws.com"
          }
        }
      }
    ]
  })

}
