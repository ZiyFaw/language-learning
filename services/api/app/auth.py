import hashlib
from dataclasses import dataclass
import jwt
from fastapi import HTTPException


@dataclass(frozen=True)
class Identity:
    subject: str
    roles: frozenset[str]

    @property
    def id(self):
        return hashlib.sha256(self.subject.encode()).hexdigest()


class Authenticator:
    def __init__(self, settings):
        self.settings = settings
        self.jwks = (
            jwt.PyJWKClient(settings.oidc_jwks_url, cache_keys=True) if settings.auth_mode == "oidc" else None
        )

    def authenticate(self, authorization):
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(401, "authentication_required")
        token = authorization[7:]
        if self.settings.auth_mode == "development":
            if not token.startswith("dev:") or not 1 <= len(token[4:]) <= 150:
                raise HTTPException(401, "invalid_token")
            subject = token[4:]
            roles = (
                {"editor", "reviewer", "publisher", "support", "assessment_reviewer"}
                if subject in self.settings.admin_subjects
                else set()
            )
            return Identity(subject, frozenset(roles))
        try:
            key = self.jwks.get_signing_key_from_jwt(token)
            claims = jwt.decode(
                token,
                key.key,
                algorithms=["RS256"],
                issuer=self.settings.oidc_issuer,
                audience=self.settings.oidc_audience,
                options={"require": ["exp", "iat", "sub", "iss", "aud"]},
            )
            return Identity(claims["sub"], frozenset(claims.get("cognito:groups", [])))
        except (jwt.PyJWTError, ValueError):
            raise HTTPException(401, "invalid_token") from None
