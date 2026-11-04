resource "aws_kms_key" "data" {

  description             = "${local.name} database and object encryption"
  enable_key_rotation     = true
  deletion_window_in_days = 30

}
resource "aws_s3_bucket" "media" {
  bucket        = "${local.name}-${local.account}-media"
  force_destroy = false
}
resource "aws_s3_bucket_public_access_block" "media" {

  bucket                  = aws_s3_bucket.media.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true

}
resource "aws_s3_bucket_ownership_controls" "media" {

  bucket = aws_s3_bucket.media.id
  rule {
    object_ownership = "BucketOwnerEnforced"
  }

}
resource "aws_s3_bucket_versioning" "media" {

  bucket = aws_s3_bucket.media.id
  versioning_configuration {
    status = "Enabled"
  }

}
resource "aws_s3_bucket_server_side_encryption_configuration" "media" {

  bucket = aws_s3_bucket.media.id
  rule {

    apply_server_side_encryption_by_default {
      sse_algorithm     = "aws:kms"
      kms_master_key_id = aws_kms_key.data.arn
    }
    bucket_key_enabled = true

  }

}
resource "aws_s3_bucket_policy" "media" {

  bucket = aws_s3_bucket.media.id
  policy = jsonencode({
    Version = "2012-10-17", Statement = [{
      Effect = "Deny", Principal = "*", Action = "s3:*", Resource = [aws_s3_bucket.media.arn, "${aws_s3_bucket.media.arn}/*"], Condition = {
        Bool = {
          "aws:SecureTransport" = "false"
        }
      }
    }]
  })

}
resource "aws_s3_bucket_lifecycle_configuration" "media" {

  bucket = aws_s3_bucket.media.id
  rule {

    id     = "abort-unfinished-uploads"
    status = "Enabled"
    filter {
      prefix = ""
    }
    abort_incomplete_multipart_upload {
      days_after_initiation = 1
    }

  }
  rule {

    id     = "expired-raw-audio"
    status = "Enabled"
    filter {
      prefix = "learners/"
    }
    expiration {
      days = 1
    }
    noncurrent_version_expiration {
      noncurrent_days = 1
    }

  }

}
resource "aws_db_subnet_group" "main" {
  name       = local.name
  subnet_ids = aws_subnet.private[*].id
}
resource "aws_db_parameter_group" "main" {

  name   = local.name
  family = "postgres16"
  parameter {
    name  = "rds.force_ssl"
    value = "1"
  }

}
resource "aws_db_instance" "main" {

  identifier                      = local.name
  engine                          = "postgres"
  engine_version                  = "16.6"
  instance_class                  = var.db_instance_class
  allocated_storage               = 20
  max_allocated_storage           = 100
  storage_type                    = "gp3"
  storage_encrypted               = true
  kms_key_id                      = aws_kms_key.data.arn
  db_name                         = var.database_name
  username                        = "migration_admin"
  manage_master_user_password     = true
  db_subnet_group_name            = aws_db_subnet_group.main.name
  parameter_group_name            = aws_db_parameter_group.main.name
  vpc_security_group_ids          = [aws_security_group.database.id]
  publicly_accessible             = false
  multi_az                        = var.environment == "production"
  backup_retention_period         = var.environment == "production" ? 14 : 7
  backup_window                   = "03:00-04:00"
  maintenance_window              = "sun:04:00-sun:05:00"
  deletion_protection             = var.deletion_protection
  skip_final_snapshot             = false
  final_snapshot_identifier       = "${local.name}-final"
  auto_minor_version_upgrade      = true
  apply_immediately               = false
  enabled_cloudwatch_logs_exports = ["postgresql", "upgrade"]
  copy_tags_to_snapshot           = true

}
resource "aws_secretsmanager_secret" "application" {

  for_each                = toset(["database-url", "migration-database-url", "ai-api-key"])
  name                    = "${local.name}/${each.value}"
  kms_key_id              = aws_kms_key.data.arn
  recovery_window_in_days = 30

}
resource "aws_sqs_queue" "dead_letter" {

  name                      = "${local.name}-dead-letter"
  kms_master_key_id         = aws_kms_key.data.arn
  message_retention_seconds = 1209600

}
resource "aws_sqs_queue" "jobs" {

  name                       = "${local.name}-jobs"
  kms_master_key_id          = aws_kms_key.data.arn
  visibility_timeout_seconds = 120
  message_retention_seconds  = 86400
  receive_wait_time_seconds  = 20
  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.dead_letter.arn, maxReceiveCount = 5
  })

}
resource "aws_sqs_queue_redrive_allow_policy" "dead_letter" {

  queue_url = aws_sqs_queue.dead_letter.id
  redrive_allow_policy = jsonencode({
    redrivePermission = "byQueue", sourceQueueArns = [aws_sqs_queue.jobs.arn]
  })

}
resource "aws_cloudwatch_metric_alarm" "dead_letter" {

  alarm_name          = "${local.name}-dead-letter-visible"
  alarm_actions       = var.alarm_actions
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 1
  metric_name         = "ApproximateNumberOfMessagesVisible"
  namespace           = "AWS/SQS"
  period              = 60
  statistic           = "Maximum"
  threshold           = 0
  dimensions = {
    QueueName = aws_sqs_queue.dead_letter.name
  }
  treat_missing_data = "notBreaching"

}
resource "aws_budgets_budget" "monthly" {

  count        = var.budget_email == "" ? 0 : 1
  name         = "${local.name}-monthly"
  budget_type  = "COST"
  limit_amount = tostring(var.monthly_budget_usd)
  limit_unit   = "USD"
  time_unit    = "MONTHLY"
  cost_filter {
    name   = "TagKeyValue"
    values = [format("user:Environment$%s", var.environment)]
  }
  notification {

    comparison_operator        = "GREATER_THAN"
    threshold                  = 80
    threshold_type             = "PERCENTAGE"
    notification_type          = "FORECASTED"
    subscriber_email_addresses = [var.budget_email]

  }

}
resource "aws_ecr_repository" "images" {
  for_each             = toset(["api", "worker"])
  name                 = "language-learning-${var.environment}-${each.key}"
  image_tag_mutability = "IMMUTABLE"
  force_delete         = false
  encryption_configuration {
    encryption_type = "KMS"
    kms_key         = aws_kms_key.data.arn
  }
  image_scanning_configuration { scan_on_push = true }
}
resource "aws_ecr_lifecycle_policy" "images" {
  for_each   = aws_ecr_repository.images
  repository = each.value.name
  policy     = jsonencode({ rules = [{ rulePriority = 1, description = "Expire untagged build layers after seven days", selection = { tagStatus = "untagged", countType = "sinceImagePushed", countUnit = "days", countNumber = 7 }, action = { type = "expire" } }] })
}
