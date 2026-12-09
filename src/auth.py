"""Bearer token authentication with per-area scope enforcement."""

from __future__ import annotations

import hmac
from dataclasses import dataclass

from src.config import BrainSettings


@dataclass(frozen=True)
class AuthPrincipal:
    """Authenticated caller and its permitted knowledge areas."""

    is_admin: bool
    allowed_areas: set[str]  # {"*"} means all areas

    def can_access_area(self, area: str) -> bool:
        """Return True if principal may query the given area."""
        return self.is_admin or "*" in self.allowed_areas or area in self.allowed_areas


def authenticate_bearer(authorization: str | None, settings: BrainSettings) -> AuthPrincipal:
    """Validate Authorization header and return AuthPrincipal, or raise PermissionError."""
    if not authorization or not authorization.startswith("Bearer "):
        raise PermissionError("Missing Bearer token.")
    token = authorization.removeprefix("Bearer ").strip()
    if not token:
        raise PermissionError("Empty Bearer token.")

    if settings.admin_token and hmac.compare_digest(token, settings.admin_token):
        return AuthPrincipal(is_admin=True, allowed_areas={"*"})

    for scoped_tok, areas in settings.scoped_tokens.items():
        if hmac.compare_digest(token, scoped_tok):
            return AuthPrincipal(is_admin=("*" in areas), allowed_areas=set(areas))

    raise PermissionError("Invalid Bearer token.")
