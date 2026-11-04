UV ?= uv
export UV_CACHE_DIR ?= /tmp/language-learning-uv
.PHONY: bootstrap dev-up dev-down migrate seed-demo dev worker test-domain test-api test check generate-contracts check-contracts ios
bootstrap:
	$(UV) sync --frozen
dev-up:
	docker compose up -d postgres localstack
dev-down:
	docker compose down
migrate:
	$(UV) run alembic -c services/api/alembic.ini upgrade head
seed-demo:
	APP_ENV=development DEMO_CONTENT=true $(UV) run python -m services.api.app.seed --demo
dev:
	$(UV) run uvicorn services.api.app.main:create_app --factory --host 127.0.0.1 --port 8000 --reload
worker:
	$(UV) run python -m services.workers
test-domain:
	$(UV) run pytest tests/learning tests/contracts -q
test-api:
	$(UV) run pytest tests/backend -q
test:
	$(UV) run pytest -q
check:
	$(UV) run python -m compileall -q packages services
	$(MAKE) check-contracts
	$(MAKE) test
generate-contracts:
	$(UV) run python scripts/generate_contracts.py
check-contracts: generate-contracts
	git diff --exit-code -- contracts apps/ios/Generated
ios:
	xcodegen generate --spec apps/ios/project.yml
	xcodebuild -project apps/ios/LanguageLearning.xcodeproj -scheme LanguageLearning -destination "$$(python3 scripts/ops/ios_destination.py)" CODE_SIGN_IDENTITY=- CODE_SIGNING_ALLOWED=YES DEVELOPMENT_TEAM='' test
