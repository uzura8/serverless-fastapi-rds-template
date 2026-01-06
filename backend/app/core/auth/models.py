# app/core/auth/models.py
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class AuthUser:
    uid: str
    email: str | None
    claims: dict[str, Any]
