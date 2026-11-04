"""Export runtime REST contracts without connecting to storage or live providers."""

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def build_openapi():
    # Import-time application construction must never select a live provider during generation.
    overrides = {"APP_ENV": "test", "AUTH_MODE": "development", "DEMO_CONTENT": "true", "AI_PROVIDER": "mock"}
    previous = {key: os.environ.get(key) for key in overrides}
    os.environ.update(overrides)
    try:
        from services.api.app.config import Settings
        from services.api.app.main import create_app
        from packages.ai_adapters import AIService
        from packages.ai_adapters.types import AIConfig

        app = create_app(
            Settings(environment="test", auth_mode="development", demo_content=True),
            ai=AIService(AIConfig(environment="test", provider="mock")),
        )
        schema = app.openapi()
        # Authentication is enforced in the shared request boundary rather than FastAPI Depends.
        schema.setdefault("components", {}).setdefault("securitySchemes", {})["BearerAuth"] = {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
        }
        for path, methods in schema["paths"].items():
            for method, operation in methods.items():
                if path.startswith("/v1/"):
                    operation["security"] = [{"BearerAuth": []}]
                if method in {"post", "patch", "put", "delete"}:
                    operation.setdefault("parameters", []).append(
                        {
                            "name": "Idempotency-Key",
                            "in": "header",
                            "required": True,
                            "schema": {"type": "string", "minLength": 1, "maxLength": 150},
                            "description": "Stable per-account operation identity; changed payload reuse is rejected.",
                        }
                    )
        return schema
    finally:
        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


def export_openapi():
    schema = build_openapi()
    target = ROOT / "contracts/openapi/v1.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(schema, indent=2, sort_keys=True) + "\n")
    return schema


if __name__ == "__main__":
    export_openapi()
