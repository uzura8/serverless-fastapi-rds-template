# app/cli/db.py
import asyncio
from pathlib import Path

import typer
from sqlalchemy import MetaData
from alembic import command as alembic_command
from alembic.config import Config

from app.db.session import async_engine, AsyncSessionLocal
from app.db.seeds.catalogs import seed_catalogs

app = typer.Typer(help="DB操作系コマンド")

BACKEND_ROOT = Path(__file__).resolve().parents[2]  # backend/
ALEMBIC_INI = BACKEND_ROOT / "alembic.ini"


def _alembic_cfg() -> Config:
    cfg = Config(str(ALEMBIC_INI))
    return cfg


async def _drop_all_tables_reflect() -> None:
    """DB上の全テーブルを反射してdropする（モデルに依存しない）"""
    async with async_engine.begin() as conn:
        def _sync_drop(sync_conn):
            md = MetaData()
            md.reflect(bind=sync_conn)
            md.drop_all(bind=sync_conn)

        await conn.run_sync(_sync_drop)
    await async_engine.dispose()


@app.command("drop-db")
def drop_db():
    """全テーブルを drop（開発用）"""
    asyncio.run(_drop_db_async())


async def _drop_db_async():
    typer.echo("ドロップ中…")
    await _drop_all_tables_reflect()
    typer.secho("ドロップ完了", fg=typer.colors.GREEN)


@app.command("upgrade")
def upgrade(revision: str = typer.Argument("head")):
    """
    Alembic migration を指定 revision まで適用する（alembic upgrade）。
    - 省略時は最新（head）まで適用する
    - 例:
      - db upgrade head        # 最新まで適用
      - db upgrade +1          # 1つ進める
      - db upgrade <revision>  # 特定revisionまで適用
    """
    cfg = _alembic_cfg()
    alembic_command.upgrade(cfg, revision)
    typer.secho(f"upgrade {revision} 完了", fg=typer.colors.GREEN)


@app.command("current")
def current():
    """
    現在DBに適用されている Alembic revision を表示する（alembic current）。
    - migration が当たっているか確認したい時に使う
    - verbose=True のため、現在位置を詳細表示する
    """
    cfg = _alembic_cfg()
    alembic_command.current(cfg, verbose=True)


@app.command("heads")
def heads():
    """
    migration の最新 revision（head）を表示する（alembic heads）。
    - code 側（migrations/versions）の最新状態を確認したい時に使う
    - DBに適用済みかどうかは current / upgrade で確認する
    """
    cfg = _alembic_cfg()
    alembic_command.heads(cfg, verbose=True)


@app.command("history")
def history():
    """
    migration の履歴（revision chain）を表示する（alembic history）。
    - 過去のrevisionや分岐状況を確認したい時に使う
    - verbose=True のため、詳細表示する
    """
    cfg = _alembic_cfg()
    alembic_command.history(cfg, verbose=True)


@app.command("seed-db")
def seed_db(upgrade_first: bool = typer.Option(False, "--upgrade", help="seed前に upgrade head する")):
    """seed投入（スキーマ作成はしない）"""
    if upgrade_first:
        cfg = _alembic_cfg()
        alembic_command.upgrade(cfg, "head")

    asyncio.run(_seed_db_async())
    typer.secho("seed 完了", fg=typer.colors.GREEN)


async def _seed_db_async():
    typer.echo("シード投入中…")
    session = AsyncSessionLocal()
    try:
        async with session.begin():
            await seed_catalogs(session)
            # …他テーブルのシード…
    finally:
        await session.close()
        await async_engine.dispose()


@app.command("refresh-db")
def refresh_db():
    """drop → upgrade head → seed（開発用の完全再構築）"""
    typer.echo("DB 再構築を開始…")
    asyncio.run(_refresh_db_async())
    typer.secho("DB 再構築 完了", fg=typer.colors.GREEN)


async def _refresh_db_async():
    await _drop_db_async()
    cfg = _alembic_cfg()
    alembic_command.upgrade(cfg, "head")
    await _seed_db_async()
