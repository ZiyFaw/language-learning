output "internal_api_dns" {
  value = aws_lb.internal.dns_name
}
output "database_endpoint" {
  value = aws_db_instance.main.address
}
output "database_admin_secret_arn" {
  value = aws_db_instance.main.master_user_secret[0].secret_arn
}
output "application_secret_arns" {
  value = {
    for name, secret in aws_secretsmanager_secret.application : name => secret.arn
  }
}
output "media_bucket" {
  value = aws_s3_bucket.media.id
}
output "queue_url" {
  value = aws_sqs_queue.jobs.id
}
output "dead_letter_queue_url" {
  value = aws_sqs_queue.dead_letter.id
}
output "deployment_role_arn" {
  value = aws_iam_role.deployment.arn
}
output "cluster" {
  value = aws_ecs_cluster.main.name
}
output "services" {
  value = { api = aws_ecs_service.api.name, worker = aws_ecs_service.worker.name }
}
output "scheduled_tasks" {
  value = { for name, schedule in aws_scheduler_schedule.maintenance : name => schedule.name }
}
output "task_definitions" {
  value = {
    for name, task in aws_ecs_task_definition.tasks : name => task.arn
  }
}
output "private_subnets" {
  value = aws_subnet.private[*].id
}
output "task_security_group" {
  value = aws_security_group.tasks.id
}
output "oidc_issuer" {
  value = "https://cognito-idp.${var.region}.amazonaws.com/${aws_cognito_user_pool.main.id}"
}
output "oidc_client_id" {
  value = aws_cognito_user_pool_client.ios.id
}
output "cognito_login_domain" {
  value = "https://${aws_cognito_user_pool_domain.main.domain}.auth.${var.region}.amazoncognito.com"
}
output "ecr_repositories" { value = { for name, repository in aws_ecr_repository.images : name => repository.repository_url } }
