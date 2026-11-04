resource "aws_cloudwatch_log_group" "tasks" {
  name              = "/ecs/${local.name}"
  retention_in_days = 30
}
resource "aws_ecs_cluster" "main" {

  name = local.name
  setting {
    name  = "containerInsights"
    value = "enabled"
  }

}
resource "aws_lb" "internal" {

  name                       = "ll-${var.environment}"
  internal                   = true
  load_balancer_type         = "application"
  subnets                    = aws_subnet.private[*].id
  security_groups            = [aws_security_group.load_balancer.id]
  enable_deletion_protection = var.deletion_protection
  drop_invalid_header_fields = true

}
resource "aws_lb_target_group" "api" {

  name        = "ll-${var.environment}-api"
  port        = 8000
  protocol    = "HTTP"
  target_type = "ip"
  vpc_id      = aws_vpc.main.id
  health_check {
    path    = "/health/ready"
    matcher = "200"
  }

}
resource "aws_lb_listener" "https" {

  load_balancer_arn = aws_lb.internal.arn
  port              = 443
  protocol          = "HTTPS"
  ssl_policy        = "ELBSecurityPolicy-TLS13-1-2-2021-06"
  certificate_arn   = var.certificate_arn
  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.api.arn
  }

}
resource "aws_ecs_task_definition" "tasks" {

  for_each                 = local.task_images
  family                   = "${local.name}-${each.key}"
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                      = 256
  memory                   = 512
  execution_role_arn       = aws_iam_role.execution.arn
  task_role_arn            = aws_iam_role.task[each.key].arn
  container_definitions = jsonencode([{

    name = "application", image = each.value, essential = true, readonlyRootFilesystem = true,
    user = "10001:10001", command = local.task_commands[each.key],
    linuxParameters = {
      initProcessEnabled = true
    },
    portMappings = each.key == "api" ? [{
      containerPort = 8000, protocol = "tcp"
    }] : [],
    environment = [
      { name = "AI_TEXT_MODEL", value = var.ai_text_model },
      { name = "COGNITO_USER_POOL_ID", value = aws_cognito_user_pool.main.id },
      { name = "DEMO_CONTENT", value = "false" },
      { name = "PYTHONDONTWRITEBYTECODE", value = "1" },
      {
        name = "APP_ENV", value = var.environment
        }, {
        name = "AUTH_MODE", value = "oidc"
      },
      {
        name = "AI_PROVIDER", value = "openai"
        }, {
        name = "AI_DISABLED", value = var.provider_egress_enabled ? "false" : "true"
      },
      {
        name = "MEDIA_BUCKET", value = aws_s3_bucket.media.id
        }, {
        name = "AWS_DEFAULT_REGION", value = var.region
      },
      {
        name = "SQS_QUEUE_URL", value = aws_sqs_queue.jobs.id
      },
      {
        name = "OIDC_ISSUER", value = "https://cognito-idp.${var.region}.amazonaws.com/${aws_cognito_user_pool.main.id}"
      },
      {
        name = "OIDC_AUDIENCE", value = aws_cognito_user_pool_client.ios.id
      },
      {
        name = "OIDC_JWKS_URL", value = "https://cognito-idp.${var.region}.amazonaws.com/${aws_cognito_user_pool.main.id}/.well-known/jwks.json"
      }
    ],
    secrets = [
      {
        name = "DATABASE_URL", valueFrom = aws_secretsmanager_secret.application[each.key == "migration" ? "migration-database-url" : "database-url"].arn
      },
      {
        name = "AI_API_KEY", valueFrom = aws_secretsmanager_secret.application["ai-api-key"].arn
      }
    ],
    logConfiguration = {
      logDriver = "awslogs", options = {
        awslogs-group = aws_cloudwatch_log_group.tasks.name, awslogs-region = var.region, awslogs-stream-prefix = each.key
      }
    }

  }])

}
resource "aws_ecs_service" "api" {

  name                   = "api"
  cluster                = aws_ecs_cluster.main.id
  task_definition        = aws_ecs_task_definition.tasks["api"].arn
  desired_count          = var.api_desired_count
  launch_type            = "FARGATE"
  enable_execute_command = false
  deployment_circuit_breaker {
    enable   = true
    rollback = true
  }
  network_configuration {
    subnets          = aws_subnet.private[*].id
    security_groups  = [aws_security_group.tasks.id]
    assign_public_ip = false
  }
  load_balancer {
    target_group_arn = aws_lb_target_group.api.arn
    container_name   = "application"
    container_port   = 8000
  }
  depends_on = [aws_lb_listener.https]

}
resource "aws_ecs_service" "worker" {

  name                   = "worker"
  cluster                = aws_ecs_cluster.main.id
  task_definition        = aws_ecs_task_definition.tasks["worker"].arn
  desired_count          = var.worker_desired_count
  launch_type            = "FARGATE"
  enable_execute_command = false
  deployment_circuit_breaker {
    enable   = true
    rollback = true
  }
  network_configuration {
    subnets          = aws_subnet.private[*].id
    security_groups  = [aws_security_group.tasks.id]
    assign_public_ip = false
  }

}
resource "aws_iam_role" "scheduler" {

  name = "${local.name}-scheduler"
  assume_role_policy = jsonencode({
    Version = "2012-10-17", Statement = [{
      Effect = "Allow", Principal = {
        Service = "scheduler.amazonaws.com"
        }, Action = "sts:AssumeRole", Condition = {
        StringEquals = {
          "aws:SourceAccount" = local.account
        }
      }
    }]
  })

}
resource "aws_iam_role_policy" "scheduler" {

  role = aws_iam_role.scheduler.id
  policy = jsonencode({
    Version = "2012-10-17", Statement = [
      {
        Effect = "Allow", Action = ["ecs:RunTask"], Resource = [for name in ["retention", "generation"] : "arn:${local.partition}:ecs:${var.region}:${local.account}:task-definition/${local.name}-${name}:*"], Condition = {
          ArnEquals = {
            "ecs:cluster" = aws_ecs_cluster.main.arn
          }
        }
      },
      {
        Effect = "Allow", Action = ["iam:PassRole"], Resource = [aws_iam_role.execution.arn, aws_iam_role.task["retention"].arn, aws_iam_role.task["generation"].arn], Condition = {
          StringEquals = {
            "iam:PassedToService" = "ecs-tasks.amazonaws.com"
          }
        }
      },
      {
        Effect = "Allow", Action = ["sqs:SendMessage"], Resource = aws_sqs_queue.dead_letter.arn
      },
      {
        Effect = "Allow", Action = ["kms:Decrypt", "kms:GenerateDataKey"], Resource = aws_kms_key.data.arn
      }
    ]
  })

}
resource "aws_scheduler_schedule" "maintenance" {

  for_each = {
    retention = "rate(15 minutes)", generation = "rate(5 minutes)"
  }
  name                = "${local.name}-${each.key}"
  state               = var.enable_scheduled_jobs ? "ENABLED" : "DISABLED"
  schedule_expression = each.value
  flexible_time_window {
    mode = "OFF"
  }
  target {

    arn      = aws_ecs_cluster.main.arn
    role_arn = aws_iam_role.scheduler.arn
    ecs_parameters {

      task_definition_arn = aws_ecs_task_definition.tasks[each.key].arn
      launch_type         = "FARGATE"
      task_count          = 1
      network_configuration {
        subnets          = aws_subnet.private[*].id
        security_groups  = [aws_security_group.tasks.id]
        assign_public_ip = false
      }

    }
    retry_policy {
      maximum_event_age_in_seconds = 3600
      maximum_retry_attempts       = 3
    }
    dead_letter_config {
      arn = aws_sqs_queue.dead_letter.arn
    }

  }

}
