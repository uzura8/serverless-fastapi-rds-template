# app/api/deps/auth.py
from __future__ import annotations

import anyio
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.auth.errors import Forbidden, Unauthorized
from app.core.auth.firebase import verify_firebase_id_token
from app.core.auth.models import AuthUser
from app.core.auth.permissions import require_role as _require_role

bearer = HTTPBearer(auto_error=False)


async def get_current_user(
    cred: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> AuthUser:
    if cred is None or cred.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Authorization: Bearer <token>",
        )

    token = cred.credentials

    try:
        user = await anyio.to_thread.run_sync(
            verify_firebase_id_token,
            token,
            # check_revoked を要件で切替
            # check_revoked=True,
        )
        return user
    except Unauthorized as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Forbidden as e:
        raise HTTPException(status_code=403, detail=str(e))


async def get_optional_user(
    cred: HTTPAuthorizationCredentials | None = Depends(bearer),
) -> AuthUser | None:
    if cred is None or cred.scheme.lower() != "bearer":
        return None

    try:
        return await anyio.to_thread.run_sync(
            verify_firebase_id_token,
            cred.credentials,
        )
    except Unauthorized:
        return None


def require_role(*roles: str):
    """
    例: user: Annotated[AuthUser, Depends(require_role("admin"))]
    """
    async def _dep(user: AuthUser = Depends(get_current_user)) -> AuthUser:
        try:
            return _require_role(user, *roles)
        except Forbidden as e:
            raise HTTPException(status_code=403, detail=str(e))
    return _dep
