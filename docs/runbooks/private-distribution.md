# Private distribution automation

The manual `Private distribution preparation` workflow creates a signed IPA only after exact-commit CI succeeds. Default `upload_testflight=false` saves a seven-day artifact in the private repository. Setting it true uploads to App Store Connect TestFlight; the workflow has no public App Store release operation. Do not invite ordinary pilot learners before G5, qualified Mandarin review and real-provider evaluation.

Configure GitHub environment `private-pilot` with Apple team and HTTPS API/OIDC variables shown in the workflow. Secrets are a base64 Apple Distribution P12, its password, a matching App Store provisioning profile, and (only for TestFlight upload) App Store Connect API key ID/issuer/base64 P8. The Apple team must own `com.ziyfaw.languagelearning`. Signing uses an ephemeral keychain/profile cleaned on success or failure. No credential is stored in artifacts or source.

This automation is prepared but cannot be verified without Apple developer credentials, provisioning, and a deployment identity configuration. Code signing and TestFlight delivery remain blocked until a real run succeeds. App Store processing, privacy disclosures, account-deletion checks, export compliance and private tester management remain release responsibilities.
