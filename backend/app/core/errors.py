# app/core/errors.py
from __future__ import annotations
from typing import Any, Optional


class AppError(Exception):
    status_code: int = 500
    message: str = "Internal Server Error"
    details: Optional[dict[str, Any]]

    def __init__(self, message: Optional[str] = None, *, details: Optional[dict[str, Any]] = None) -> None:
        if message:
            self.message = message
        self.details = details
        super().__init__(self.message)


class NotFound(AppError):
    status_code = 404
    message = "Not Found"


class AlreadyExists(AppError):
    status_code = 409
    message = "Resource already exists"


class BadRequest(AppError):
    """
    400 系の基底（クライアントのリクエストが不正）
    - パラメータ不正、形式不正、pageToken 不正など
    """
    status_code = 400
    message = "Bad Request"


class ConstraintViolation(BadRequest):
    """
    入力値が仕様上の制約に違反（range/pattern/相関など）
    """
    message = "Constraint violation"


class InvalidPageToken(BadRequest):
    """
    pageToken が不正（decode不可/形式不正/値が不正）
    """
    message = "Invalid pageToken"


class UnprocessableEntity(AppError):
    status_code = 422
    message = "Unprocessable Entity"


class DatabaseError(AppError):
    status_code = 500
    message = "Database error"


__all__ = [
    "AppError",
    "NotFound",
    "AlreadyExists",
    "ConstraintViolation",
    "DatabaseError",
]
