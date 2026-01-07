# migrations/env.py
from __future__ import annotations

import os
import sys
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool
from sqlalchemy.engine import URL


# ---- プロジェクトの Base を import できるようにする ----
# プロジェクトルートを sys.path に追加（構成に合わせて調整）
# 例: この env.py が <project_root>/migrations/env.py にある想定
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

# # model を import
from app.db.base import Base  # noqa: E402
import app.models  # noqa: F401


# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# ---- DB URL を環境変数から設定 ----


def _require_env(name: str) -> str:
    v = os.getenv(name)
    if v is None or v == "":
        raise RuntimeError(f"Missing required environment variable: {name}")
    return v


MYSQL_HOST = _require_env("MYSQL_HOST")
MYSQL_PORT = int(os.getenv("MYSQL_PORT", "3306"))
MYSQL_USER = _require_env("MYSQL_USER")
# パスワードは空文字許容（未設定(None)はエラーにする）
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD")
if MYSQL_PASSWORD is None:
    raise RuntimeError("Missing required environment variable: MYSQL_PASSWORD")
MYSQL_DBNAME = _require_env("MYSQL_DBNAME")

# Alembic は基本同期で動かすので、同期ドライバを推奨（例: mysql+pymysql）
# 必要なら serverless.yml 側で MYSQL_DRIVER を上書きする
MYSQL_DRIVER = os.getenv("MYSQL_DRIVER", "mysql+pymysql")

DB_URL = URL.create(
    drivername=MYSQL_DRIVER,
    username=MYSQL_USER,
    password=MYSQL_PASSWORD,
    host=MYSQL_HOST,
    port=MYSQL_PORT,
    database=MYSQL_DBNAME,
    query={"charset": "utf8mb4"},
).render_as_string(hide_password=False)
# DB_URL = (
#     f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}"
#     f"@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DBNAME}?charset=utf8mb4"
# )

config.set_main_option("sqlalchemy.url", DB_URL)


# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name, disable_existing_loggers=False)

# add your model's MetaData object here
# for 'autogenerate' support
# from myapp import mymodel
# target_metadata = mymodel.Base.metadata
# target_metadata = None
target_metadata = Base.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        # 型や default の変更も検知
        compare_type=True,
        compare_server_default=False,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            # 型や default の変更も検知
            compare_type=True,
            compare_server_default=False,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
