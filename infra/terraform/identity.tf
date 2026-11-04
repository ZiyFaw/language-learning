resource "aws_cognito_user_pool" "main" {

  name                     = local.name
  deletion_protection      = "ACTIVE"
  auto_verified_attributes = ["email"]
  username_attributes      = ["email"]
  mfa_configuration        = "OPTIONAL"
  software_token_mfa_configuration {
    enabled = true
  }
  password_policy {

    minimum_length                   = 14
    require_lowercase                = true
    require_uppercase                = true
    require_numbers                  = true
    require_symbols                  = true
    temporary_password_validity_days = 3

  }
  user_pool_add_ons {
    advanced_security_mode = "ENFORCED"
  }
  admin_create_user_config {
    allow_admin_create_user_only = true
  }
  account_recovery_setting {
    recovery_mechanism {
      name     = "verified_email"
      priority = 1
    }
  }

}
resource "aws_cognito_identity_provider" "apple" {

  count         = var.apple_enabled ? 1 : 0
  user_pool_id  = aws_cognito_user_pool.main.id
  provider_name = "SignInWithApple"
  provider_type = "SignInWithApple"
  provider_details = {
    client_id = var.apple_services_id, team_id = var.apple_team_id, key_id = var.apple_key_id, private_key = var.apple_private_key, authorize_scopes = "email name"
  }
  attribute_mapping = {
    email = "email", username = "sub"
  }

}
resource "aws_cognito_user_pool_client" "ios" {

  name                                 = "${local.name}-ios"
  user_pool_id                         = aws_cognito_user_pool.main.id
  generate_secret                      = false
  allowed_oauth_flows_user_pool_client = true
  allowed_oauth_flows                  = ["code"]
  allowed_oauth_scopes                 = ["openid", "email", "profile"]
  supported_identity_providers         = var.apple_enabled ? ["COGNITO", "SignInWithApple"] : ["COGNITO"]
  callback_urls                        = var.callback_urls
  logout_urls                          = var.logout_urls
  enable_token_revocation              = true
  prevent_user_existence_errors        = "ENABLED"
  access_token_validity                = 15
  id_token_validity                    = 15
  refresh_token_validity               = 30
  # OAuth code/PKCE refreshes rotate credentials; the legacy refresh auth flow is incompatible.
  explicit_auth_flows = ["ALLOW_USER_SRP_AUTH"]
  refresh_token_rotation {
    feature                    = "ENABLED"
    retry_grace_period_seconds = 10
  }
  token_validity_units {
    access_token  = "minutes"
    id_token      = "minutes"
    refresh_token = "days"
  }
  depends_on = [aws_cognito_identity_provider.apple]

}
resource "aws_cognito_user_pool_domain" "main" {

  domain       = var.cognito_domain_prefix
  user_pool_id = aws_cognito_user_pool.main.id

}
resource "aws_cognito_user_group" "operations" {
  for_each     = toset(["editor", "reviewer", "mandarin_reviewer", "publisher", "support", "assessment_reviewer"])
  name         = each.value
  user_pool_id = aws_cognito_user_pool.main.id
  description  = "Explicitly assigned ${each.value} authorization; no implicit administrative users."
}
