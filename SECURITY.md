# Security and privacy

Report security defects privately to the repository owner; do not attach learner data or credentials to public systems. No vulnerability-reporting email or support organization is fabricated here.

Production requires HTTPS OIDC, server-side ownership checks, scoped object access, explicit AI consent, and real provider configuration. Development identities/demo data are rejected outside development/test. Keep cloud/provider secrets in the approved secret manager; native tokens use Keychain. Do not log submissions, recordings, authorization headers or signed media URLs.

Default retention is audio deleted after processing (24-hour maximum), retained text and quoted assessment evidence 30 days, and minimal learning history until account deletion. Account erasure overrides historical retention. Backup expiry and provider-side deletion require deployment-specific verification.

Content withdrawal and assessment correction preserve audit evidence without retaining expired personal content. A technical/provider error must not create learner failure. See operational runbooks for outage, data deletion and recovery procedures.
