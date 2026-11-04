# Amazon RDS public trust bundle

Source: https://truststore.pki.rds.amazonaws.com/global/global-bundle.pem
Retrieved: 2026-11-04 by coordinator over verified HTTPS.
SHA256: `90a6f1a7978a1b1b096dca6c57511ca48d3b8cf052f8e704baf358f34ea2f21b`.

This is Amazon's public RDS CA bundle, not a credential or private key. OpenSSL successfully parsed the retrieved certificates. The source remains authoritative for rotations; review new subjects/expiry/fingerprints and update this file/checksum through a release change before a required CA rotation. Do not fetch changing trust roots silently at container startup.

`Dockerfile` installs this bundle as `/app/certificates/rds-global-bundle.pem` and sets `PGSSLROOTCERT` for libpq/psycopg. Production RDS URLs must also specify `sslmode=verify-full`; supplying a trust file alone does not enforce hostname verification. The local disposable PostgreSQL stack may use its ordinary unencrypted loopback connection. Live RDS TLS validation remains a staging acceptance check.

Verify the pinned bytes from the repository root with `sha256sum --check scripts/ops/certificates/SHA256SUMS`.
