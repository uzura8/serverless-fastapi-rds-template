from __future__ import annotations

import base64


class Base64UrlDecodeError(ValueError):
    pass


def b64u_encode(raw: bytes) -> str:
    """bytes -> base64url（=なし）"""
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def b64u_decode(token: str) -> bytes:
    """base64url（=なし可） -> bytes"""
    try:
        padding = "=" * (-len(token) % 4)
        return base64.urlsafe_b64decode(token + padding)
    except Exception as e:
        raise Base64UrlDecodeError("invalid base64url") from e
