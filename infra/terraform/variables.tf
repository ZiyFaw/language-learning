variable "region" {
  type = string
}
variable "environment" {

  type = string
  validation {

    condition     = contains(["staging", "production"], var.environment)
    error_message = "Use isolated staging or production state."

  }

}
variable "vpc_cidr" {
  type    = string
  default = "10.42.0.0/16"
}
variable "private_access_cidrs" {
  type    = list(string)
  default = ["10.42.0.0/16"]
}
variable "certificate_arn" {
  type        = string
  description = "Approved ACM certificate for internal HTTPS hostname."
}
variable "api_image" {

  type = string
  validation {

    condition     = can(regex("@sha256:[a-f0-9]{64}$", var.api_image))
    error_message = "Deploy immutable image digest, not a mutable tag."

  }

}
variable "worker_image" {

  type = string
  validation {

    condition     = can(regex("@sha256:[a-f0-9]{64}$", var.worker_image))
    error_message = "Deploy immutable image digest, not a mutable tag."

  }

}
variable "provider_egress_enabled" {
  type        = bool
  default     = false
  description = "Explicit opt-in NAT for HTTPS AI provider requests   incurs cost only upon apply."
}
variable "api_desired_count" {
  type    = number
  default = 0
}
variable "worker_desired_count" {
  type    = number
  default = 0
}
variable "enable_scheduled_jobs" {
  type        = bool
  default     = false
  description = "Enable only after migration and application secrets populated."
}
variable "db_instance_class" {
  type    = string
  default = "db.t4g.micro"
}
variable "database_name" {
  type    = string
  default = "language_learning"
}
variable "deletion_protection" {
  type    = bool
  default = true
}
variable "monthly_budget_usd" {
  type    = number
  default = 50
}
variable "budget_email" {
  type        = string
  default     = ""
  description = "Optional existing operational recipient   no messages sent until budget provisioned."
}
variable "github_oidc_provider_arn" {
  type        = string
  description = "Existing account GitHub OIDC provider   provision bootstrap separately if absent."
}
variable "cognito_domain_prefix" {
  type        = string
  description = "Unique Cognito-hosted login domain prefix."
}
variable "callback_urls" {
  type    = list(string)
  default = ["languagelearning://auth/callback"]
}
variable "logout_urls" {
  type    = list(string)
  default = ["languagelearning://auth/logout"]
}
variable "apple_enabled" {
  type    = bool
  default = false
}
variable "apple_services_id" {
  type    = string
  default = ""
}
variable "apple_team_id" {
  type    = string
  default = ""
}
variable "apple_key_id" {
  type    = string
  default = ""
}
variable "apple_private_key" {
  type        = string
  sensitive   = true
  default     = ""
  description = "Provider requires Apple key at provisioning   encrypted Terraform state is sensitive. Prefer approved out-of-band identity configuration."
}
variable "alarm_actions" {
  type        = list(string)
  default     = []
  description = "Approved existing SNS notification topic ARNs. Empty until operational recipients are configured."
}
variable "ai_text_model" {
  type        = string
  default     = "gpt-4.1-mini-2025-04-14"
  description = "Provisional candidate; configure only an evaluated model before live pilot use."
}
