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


class ConstraintViolation(AppError):
    status_code = 400
    message = "Constraint violation"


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
