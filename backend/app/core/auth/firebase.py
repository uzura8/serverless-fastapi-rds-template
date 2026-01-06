# app/core/auth/firebase.py
from __future__ import annotations

from typing import Any

import firebase_admin
from firebase_admin import auth

from .models import AuthUser
from .errors import (
    InvalidToken, ExpiredToken, RevokedToken, UserDisabled,
    AuthBackendUnavailable,
)


def init_firebase() -> None:
    if firebase_admin._apps:
        return
    firebase_admin.initialize_app()


def verify_firebase_id_token(
    id_token: str,
    *,
    check_revoked: bool = False,
) -> AuthUser:
    """
    Firebase IDトークンを検証して AuthUser を返す。
    失効(revoke)も見たいなら check_revoked=True
    """
    try:
        decoded: dict[str, Any] = auth.verify_id_token(
            id_token,
            check_revoked=check_revoked,
        )
    except auth.ExpiredIdTokenError as e:
        raise ExpiredToken(details={"reason": str(e)}) from e
    except auth.RevokedIdTokenError as e:
        raise RevokedToken(details={"reason": str(e)}) from e
    except auth.UserDisabledError as e:
        raise UserDisabled(details={"reason": str(e)}) from e
    except auth.CertificateFetchError as e:
        raise AuthBackendUnavailable(details={"reason": str(e)}) from e
    except auth.InvalidIdTokenError as e:
        # aud mismatch もだいたいここに入る
        raise InvalidToken(details={"reason": str(e)}) from e
    except Exception as e:
        raise InvalidToken(details={"reason": str(e)}) from e

    return AuthUser(
        uid=decoded["uid"],
        email=decoded.get("email"),
        claims=decoded,
    )
