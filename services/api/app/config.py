"""Validated deployment configuration. No implicit production development identity."""

import os
from dataclasses import dataclass
from urllib.parse import parse_qs, urlsplit


@dataclass(frozen=True)
class Settings:
    database_url: str = "postgresql+psycopg://learning:learning@127.0.0.1:55432/learning"
    environment: str = "development"
    auth_mode: str = "development"
    oidc_issuer: str = ""
    oidc_audience: str = ""
    oidc_jwks_url: str = ""
    demo_content: bool = True
    structural_audio: bool = False
    dev_starter_content: bool = False
    admin_subjects: tuple[str, ...] = ()
    media_bucket: str = ""
    object_endpoint: str | None = None

    def __post_init__(self):
        if self.dev_starter_content and (
            self.environment not in {"development", "test"} or not self.demo_content
        ):
            raise ValueError("Starter rehearsal requires development/test and DEMO_CONTENT=true")
        if self.structural_audio and self.environment != "test":
            raise ValueError("Structural audio is test-only")
        if self.environment not in {"development", "test", "staging", "production"}:
            raise ValueError("invalid APP_ENV")
        if self.environment in {"staging", "production"}:
            if self.auth_mode != "oidc" or self.demo_content:
                raise ValueError("deployed environments require OIDC and prohibit demo content")
            if not self.database_url.startswith("postgresql"):
                raise ValueError("PostgreSQL is required")
            if parse_qs(urlsplit(self.database_url).query).get("sslmode") != ["verify-full"]:
                raise ValueError("Deployed PostgreSQL connections require sslmode=verify-full")
        if self.auth_mode not in {"development", "oidc"}:
            raise ValueError("unsupported AUTH_MODE")
        if self.auth_mode == "oidc" and not all((self.oidc_issuer, self.oidc_audience, self.oidc_jwks_url)):
            raise ValueError("OIDC issuer, audience and JWKS URL are required")
        if self.auth_mode == "oidc" and not all(
            x.startswith("https://") for x in (self.oidc_issuer, self.oidc_jwks_url)
        ):
            raise ValueError("OIDC requires HTTPS")

    @classmethod
    def from_env(cls):
        return cls(
            database_url=os.getenv("DATABASE_URL", cls.database_url),
            environment=os.getenv("APP_ENV", "development"),
            auth_mode=os.getenv("AUTH_MODE", "development"),
            oidc_issuer=os.getenv("OIDC_ISSUER", ""),
            oidc_audience=os.getenv("OIDC_AUDIENCE", ""),
            oidc_jwks_url=os.getenv("OIDC_JWKS_URL", ""),
            demo_content=os.getenv("DEMO_CONTENT", "true").lower() == "true",
            structural_audio=os.getenv("ENABLE_STRUCTURAL_AUDIO", "false").lower() == "true",
            dev_starter_content=os.getenv("DEV_STARTER_CONTENT", "false").lower() == "true",
            admin_subjects=tuple(filter(None, os.getenv("DEV_ADMIN_SUBJECTS", "").split(","))),
            media_bucket=os.getenv("MEDIA_BUCKET", ""),
            object_endpoint=os.getenv("OBJECT_ENDPOINT") or None,
        )
