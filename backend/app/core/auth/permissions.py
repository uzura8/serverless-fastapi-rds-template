# app/core/auth/permissions.py
from __future__ import annotations

from .errors import Forbidden
from .models import AuthUser


def require_role(user: AuthUser, *roles: str, claim_key: str = "role") -> AuthUser:
    role = user.claims.get(claim_key)
    if role not in roles:
        raise Forbidden(f"role required: {roles}")
    return user


def require_claim(user: AuthUser, key: str, expected) -> AuthUser:
    if user.claims.get(key) != expected:
        raise Forbidden(f"claim required: {key}={expected}")
    return user
