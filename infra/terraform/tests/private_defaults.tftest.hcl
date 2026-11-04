mock_provider "aws" {}
override_data {
  target = data.aws_availability_zones.available
  values = { names = ["us-east-1a", "us-east-1b"] }
}
override_data {
  target = data.aws_caller_identity.current
  values = { account_id = "123456789012", arn = "arn:aws:iam::123456789012:root", user_id = "test" }
}
override_data {
  target = data.aws_partition.current
  values = { partition = "aws", dns_suffix = "amazonaws.com" }
}
override_resource {
  target = aws_db_instance.main
  values = { master_user_secret = [{ secret_arn = "arn:aws:secretsmanager:us-east-1:123456789012:secret:db-test", kms_key_id = "test", secret_status = "active" }] }
}
variables {
  region                   = "us-east-1"
  environment              = "staging"
  certificate_arn          = "arn:aws:acm:us-east-1:123456789012:certificate/00000000-0000-0000-0000-000000000000"
  github_oidc_provider_arn = "arn:aws:iam::123456789012:oidc-provider/token.actions.githubusercontent.com"
  cognito_domain_prefix    = "test-language-learning-staging"
  api_image                = "123456789012.dkr.ecr.us-east-1.amazonaws.com/language-learning-staging-api@sha256:0000000000000000000000000000000000000000000000000000000000000000"
  worker_image             = "123456789012.dkr.ecr.us-east-1.amazonaws.com/language-learning-staging-worker@sha256:0000000000000000000000000000000000000000000000000000000000000000"
}
run "private_encrypted_defaults" {
  command = plan
  assert {
    condition     = contains(keys(aws_cognito_user_group.operations), "mandarin_reviewer")
    error_message = "Qualified human review requires a separately assignable Mandarin reviewer role."
  }
  assert {
    condition     = aws_cognito_user_pool_client.ios.refresh_token_rotation[0].feature == "ENABLED" && aws_cognito_user_pool_client.ios.refresh_token_rotation[0].retry_grace_period_seconds <= 10 && !contains(aws_cognito_user_pool_client.ios.explicit_auth_flows, "ALLOW_REFRESH_TOKEN_AUTH")
    error_message = "Native OAuth sessions must rotate refresh tokens with bounded retry grace."
  }
  assert {
    condition     = aws_lb.internal.internal && !aws_db_instance.main.publicly_accessible && aws_db_instance.main.storage_encrypted
    error_message = "Runtime/database must be private and encrypted."
  }
  assert {
    condition     = aws_s3_bucket_public_access_block.media.block_public_policy && aws_s3_bucket_public_access_block.media.restrict_public_buckets
    error_message = "Media bucket must block public access."
  }
  assert {
    condition     = aws_ecs_service.api.desired_count == 0 && aws_ecs_service.worker.desired_count == 0
    error_message = "No application workload starts before secrets/migration/release authorization."
  }
  assert {
    condition     = length(aws_nat_gateway.provider) == 0 && alltrue([for subnet in aws_subnet.private : !subnet.map_public_ip_on_launch])
    error_message = "Public addresses and paid provider egress must not be enabled implicitly."
  }
  assert {
    condition     = aws_scheduler_schedule.maintenance["retention"].schedule_expression == "rate(15 minutes)" && aws_scheduler_schedule.maintenance["retention"].state == "DISABLED"
    error_message = "Retention must be scheduled but gated until the application database is ready."
  }
  assert {
    condition     = aws_db_instance.main.backup_retention_period == 7 && aws_db_instance.main.deletion_protection
    error_message = "Backups and destruction protection are required."
  }
}
run "production_isolation" {
  command = plan
  variables {
    environment           = "production"
    vpc_cidr              = "10.43.0.0/16"
    private_access_cidrs  = ["10.43.0.0/16"]
    enable_scheduled_jobs = true
  }
  assert {
    condition     = aws_db_instance.main.multi_az && aws_db_instance.main.backup_retention_period == 14
    error_message = "Production needs multi-AZ and separate backup retention."
  }
  assert {
    condition     = aws_scheduler_schedule.maintenance["retention"].state == "ENABLED"
    error_message = "Enabled runtime must execute retention on a schedule."
  }
  assert {
    condition     = strcontains(aws_iam_role.deployment.assume_role_policy, "repo:ZiyFaw/language-learning:environment:production")
    error_message = "Deployment trust must bind the exact private repository and environment."
  }
}
run "reject_mutable_images" {
  command = plan
  variables {
    api_image = "123456789012.dkr.ecr.us-east-1.amazonaws.com/language-learning-staging-api:latest"
  }
  expect_failures = [var.api_image]
}
run "reject_shared_environment" {
  command = plan
  variables {
    environment = "shared"
  }
  expect_failures = [var.environment]
}
