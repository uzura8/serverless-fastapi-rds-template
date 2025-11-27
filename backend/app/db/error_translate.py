# app/db/error_translate.py
from __future__ import annotations

from typing import Optional

from sqlalchemy.exc import (
    SQLAlchemyError,
    IntegrityError,
    DataError,
    OperationalError,
    ProgrammingError,
)

from app.core.errors import (
    AppError,
    AlreadyExists,
    NotFound,
    ConstraintViolation,
    DatabaseError,
)


def _mysql_errcode(exc: SQLAlchemyError) -> Optional[int]:
    """
    aiomysql/pymysql 由来の DBAPI 例外から MySQL エラーコード(int)を抜く。
    例: (1062, "Duplicate entry ...")
    """
    orig = getattr(exc, "orig", None) or exc
    args = getattr(orig, "args", ())
    if args and isinstance(args[0], int):
        return args[0]
    return None


def translate_sa_error(exc: SQLAlchemyError) -> AppError:
    """
    SQLAlchemy の例外をアプリ共通例外(AppError派生)に正規化。
    - MySQL はエラーコードで分岐
    - SQLite / その他はメッセージでヒューリスティック分岐
    """
    # --- IntegrityError（ユニーク、FK、NOT NULL、CHECK など） ---
    if isinstance(exc, IntegrityError):
        code = _mysql_errcode(exc)
        msg = str(getattr(exc, "orig", exc)).lower()

        # MySQL: エラーコード優先
        if code is not None:
            # 1062: duplicate key
            if code == 1062:
                return AlreadyExists(details={"db_code": code, "reason": "duplicate"})
            # 1452: cannot add or update child row (FK fails)
            if code == 1452:
                return NotFound(details={"db_code": code, "reason": "fk_not_found"})
            # 1048: column cannot be null
            # 3819/4025: CHECK constraint failed (MySQL 8.x)
            if code in (1048, 3819, 4025, 3817, 3815):
                return ConstraintViolation(details={"db_code": code, "message": str(exc.orig)})

            # それ以外の整合性違反は 400 に寄せる
            return ConstraintViolation(details={"db_code": code, "message": str(exc.orig)})

        # SQLite/その他: メッセージ判定
        if "unique constraint failed" in msg or "is not unique" in msg or "duplicate" in msg:
            return AlreadyExists(details={"message": str(exc)})
        if "foreign key constraint failed" in msg or "fk constraint" in msg:
            return NotFound(details={"message": str(exc)})
        if "check constraint failed" in msg or "not null constraint failed" in msg or "constraint failed" in msg:
            return ConstraintViolation(details={"message": str(exc)})

        # フォールバック
        return DatabaseError("Integrity error", details={"message": str(exc)})

    # --- 入力値問題（型/範囲/変換失敗など） ---
    if isinstance(exc, DataError):
        return ConstraintViolation("Invalid data", details={"message": str(exc)})

    # --- 接続や構文などの DB 側問題 ---
    if isinstance(exc, (OperationalError, ProgrammingError)):
        return DatabaseError("Database operation error", details={"message": str(exc)})

    # --- その他 SQLAlchemyError は 500 にフォールバック ---
    return DatabaseError(details={"message": str(exc)})
