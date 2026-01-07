# app/lambda/migrate.py
from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any

from alembic import command as alembic_command
from alembic.config import Config

from app.log import init_log

# cold start 時に1回だけ logger を初期化（重複ハンドラは init_log 側で抑止する想定）
init_log()

logger = logging.getLogger(__name__)

# backend/app/lambda/migrate.py -> parents[2] = backend/
BACKEND_ROOT = Path(__file__).resolve().parents[2]
ALEMBIC_INI = BACKEND_ROOT / "alembic.ini"


def _alembic_cfg() -> Config:
    if not ALEMBIC_INI.exists():
        raise RuntimeError(f"alembic.ini not found: {ALEMBIC_INI}")
    return Config(str(ALEMBIC_INI))


def handler(event: dict | None, context: Any) -> dict[str, Any]:
    """
    Alembic migration を実行するための Lambda handler。

    前提:
      - migrations/env.py が MYSQL_* などの環境変数から sqlalchemy.url を設定する
      - serverless.yml 側で MYSQL_* を functions.migrate に渡している
      - 誤実行防止のため、ALLOW_MIGRATION=true が必要

    event 例:
      {"revision": "head"}  # 最新まで適用
      {"revision": "+1"}    # 1つ進める
    """
    if os.environ.get("ALLOW_MIGRATION") != "true":
        raise RuntimeError(
            "Migration is disabled. Set ALLOW_MIGRATION=true to run it.")

    revision = (event or {}).get("revision") or "head"

    logger.info("Start alembic upgrade: revision=%s", revision)

    cfg = _alembic_cfg()
    alembic_command.upgrade(cfg, revision)

    logger.info("Done alembic upgrade: revision=%s", revision)

    return {"ok": True, "revision": revision}
