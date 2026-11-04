# ADR 0004: Rotate native identity refresh tokens

Status: accepted engineering configuration; cloud deployment and live identity verification remain pending.

The product specification section 15 requires refresh-token rotation as well as short-lived access tokens. Inspecting the actual Terraform AWS 5.94.0 provider schema showed `refresh_token_validity` but no `refresh_token_rotation` block. Storing a new token in the native client alone cannot enable server rotation.

Pin AWS provider 6.20.0 consistently in the runtime and bootstrap configurations. Enable Cognito refresh-token rotation, with a ten-second grace interval for safe retries. Set the app client's explicit authentication flows to `ALLOW_USER_SRP_AUTH`; do not enable the incompatible legacy `ALLOW_REFRESH_TOKEN_AUTH` flow. Hosted authorization-code flow with PKCE remains the native sign-in mechanism, and token-endpoint refresh responses replace the stored refresh token. Access and ID tokens remain valid for fifteen minutes, refresh tokens for thirty days. The native client must serialize refresh requests and retain replacement credentials in its device-only Keychain.

This is a provider major-version upgrade, not a silent runtime policy change. There is no applied Terraform state for this project, so no deployed-resource migration is claimed or required yet. Commit the regenerated provider locks, run formatting, provider schema validation and mocked staging/production plans, and inspect an actual authenticated cloud plan before applying to any account. Reusing this repository against existing state requires a separate provider-upgrade review and backup of that state. No cloud resources or paid services are created by this decision.

The mocked infrastructure assertion requires enabled rotation, at most ten seconds of retry grace, and exclusion of the incompatible auth flow. Native refresh and actual Cognito token-reuse behavior need live identity verification after deployment; mock/provider-schema checks do not establish that evidence.
