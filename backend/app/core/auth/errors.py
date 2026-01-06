# app/core/auth/errors.py
from __future__ import annotations
from app.core.errors import Unauthorized, Forbidden, ServiceUnavailable


class InvalidToken(Unauthorized):
    message = "Invalid token"


class ExpiredToken(Unauthorized):
    message = "Token expired"


class RevokedToken(Unauthorized):
    message = "Token revoked"


class UserDisabled(Forbidden):
    message = "User disabled"


class AuthBackendUnavailable(ServiceUnavailable):
    message = "Auth backend unavailable"
