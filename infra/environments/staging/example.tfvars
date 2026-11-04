# Review region/data processing rights and cost before any plan/apply against an account.
region                   = "us-east-1"
environment              = "staging"
vpc_cidr                 = "10.42.0.0/16"
private_access_cidrs     = ["10.42.0.0/16"]
certificate_arn          = "arn:aws:acm:us-east-1:000000000000:certificate/REPLACE"
github_oidc_provider_arn = "arn:aws:iam::000000000000:oidc-provider/token.actions.githubusercontent.com"
cognito_domain_prefix    = "REPLACE-unique-language-learning-staging"
api_image                = "000000000000.dkr.ecr.us-east-1.amazonaws.com/language-learning-staging-api@sha256:0000000000000000000000000000000000000000000000000000000000000000"
worker_image             = "000000000000.dkr.ecr.us-east-1.amazonaws.com/language-learning-staging-worker@sha256:0000000000000000000000000000000000000000000000000000000000000000"
api_desired_count        = 0
worker_desired_count     = 0
enable_scheduled_jobs    = false
provider_egress_enabled  = false
