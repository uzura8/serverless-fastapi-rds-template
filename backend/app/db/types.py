# app/db/types.py
from __future__ import annotations
from typing import Final
from sqlalchemy.types import (
    String,
    Integer,
    SmallInteger,
    DECIMAL as SA_DECIMAL,
    TypeEngine,
    DateTime as SA_DateTime,
)
from sqlalchemy.dialects.mysql import (
    CHAR as MYSQL_CHAR,
    BIGINT as MYSQL_BIGINT,
    SMALLINT as MYSQL_SMALLINT,
    DECIMAL as MYSQL_DECIMAL,
    DATETIME as MYSQL_DATETIME,
    TIMESTAMP as MYSQL_TIMESTAMP,
)

from sqlalchemy.sql import expression
from sqlalchemy.ext.compiler import compiles


def CHAR_BIN(length: int) -> TypeEngine:
    """
    コード系（数値文字列など）で大小文字区別・完全一致をしたいときの CHAR。
    - MySQL: CHAR(length) COLLATE ascii_bin
    - SQLite: String(length)（SQLite は collation 指定なし）
    """
    return String(length).with_variant(
        MYSQL_CHAR(length, collation="ascii_bin"), "mysql"
    )


def BIGINT_UNSIGNED() -> TypeEngine:
    """
    方言別 BIGINT（UNSIGNED）。
    - MySQL: BIGINT UNSIGNED
    - SQLite: INTEGER（自動採番したい主キーと相性良し）
    """
    return Integer().with_variant(MYSQL_BIGINT(unsigned=True), "mysql")


def BIGINT_SIGNED() -> TypeEngine:
    """
    方言別 BIGINT（SIGNED）。
    - MySQL: BIGINT
    - SQLite: INTEGER
    """
    return Integer().with_variant(MYSQL_BIGINT(), "mysql")


def SMALLINT_UNSIGNED() -> TypeEngine:
    """
    - MySQL: SMALLINT UNSIGNED
    - その他: SmallInteger
    """
    return SmallInteger().with_variant(MYSQL_SMALLINT(unsigned=True), "mysql")


def SMALLINT_SIGNED() -> TypeEngine:
    """
    - MySQL: SMALLINT
    - その他: SmallInteger
    """
    return SmallInteger().with_variant(MYSQL_SMALLINT(), "mysql")


def DECIMAL(precision: int, scale: int) -> TypeEngine:
    """
    - MySQL: DECIMAL(p, s)
    - その他: DECIMAL(p, s)（SQLite は実質 NUMERIC。Python 側は Decimal 推奨）
    """
    return SA_DECIMAL(precision, scale).with_variant(
        MYSQL_DECIMAL(precision, scale), "mysql"
    )


def DT6() -> TypeEngine:
    """MySQLでは DATETIME(6)、その他は DateTime にフォールバック。"""
    return SA_DateTime().with_variant(MYSQL_DATETIME(fsp=6), "mysql")


def TS6() -> TypeEngine:
    """MySQLでは TIMESTAMP(6)、その他は DateTime にフォールバック。"""
    return SA_DateTime().with_variant(MYSQL_TIMESTAMP(fsp=6), "mysql")


class now6(expression.FunctionElement):
    """方言別の CURRENT_TIMESTAMP。MySQL では (6) を付ける。"""
    type = SA_DateTime()
    inherit_cache = True


@compiles(now6)  # デフォルト（SQLite/PostgreSQL 等）
def _default_now6(element, compiler, **kw):
    return "CURRENT_TIMESTAMP"


@compiles(now6, "mysql")
def _mysql_now6(element, compiler, **kw):
    return "CURRENT_TIMESTAMP(6)"


__all__: Final = [
    "CHAR_BIN",
    "BIGINT_UNSIGNED",
    "BIGINT_SIGNED",
    "SMALLINT_UNSIGNED",
    "SMALLINT_SIGNED",
    "DECIMAL",
    "DT6",
    "now6",
]
