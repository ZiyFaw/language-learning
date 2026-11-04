# Local development

Requires Python 3.12, uv 0.7.8, Docker Compose. Run `make bootstrap`, copy `.env.example` to `.env`, then export its non-secret development values (`set -a; . ./.env; set +a`). Run `make dev-up`, `make migrate`, `make seed-demo`, `make dev`. API binds loopback:8000. Development bearer tokens are `dev:<subject>`; never expose this mode publicly. Run `make worker` separately for queued assessment work. Generated demo material is not human approved production content.

`make test` runs Python checks. PostgreSQL tests need `TEST_DATABASE_URL` pointing to an isolated test database. `make ios` needs macOS Xcode 16.4, iOS18.5 simulator, and XcodeGen2.42.0. Simulator results do not establish microphone/Bluetooth/device quality.

Compose persists Postgres and LocalStack volumes. `make dev-down` preserves data. No destructive reset command is provided. Change POSTGRES_PORT and COMPOSE_PROJECT_NAME for isolated worktrees. Worker/test outputs must be unique per worktree.

Managed environment: build through the inherited proxy, with `docker build --secret id=proxy_ca,src="$CODEX_PROXY_CERT" .`; never disable TLS verification or copy the certificate into images. No paid cloud resources are needed for local development.

## Verified toolchain compatibility

| Execution target | Pin | Reason |
|---|---|---|
| Linux Python checks and runtime container | Python3.12.14 | Current patched runtime used for backend verification |
| Hosted macOS15 ARM64 UI fixture backend | Python3.12.10 | Actions run41791306820 reports3.12.14 unavailable for macOS15.8.2 ARM64;3.12.10 previously installed successfully |
| Native build/simulator | Xcode16.4 / matching iOS18.5 SDK runtime | Hosted16.2 platform unavailable; exact matching runtime is selected |
| Project generator | XcodeGen2.42.0 | Official archive SHA256 verified in CI |

The macOS Python backend serves disposable loopback fixtures only; it is not a production deployment runtime. Revisit this exception when the hosted setup-python manifest provides the current patch on ARM64. App code remains tested against the same pinned Python dependency lock.
