# app/cli/db.py

import asyncio
import typer
from app.db.base import Base
from app.db.session import async_engine, AsyncSessionLocal
from app.db.seeds.catalogs import seed_catalogs


app = typer.Typer(help="DB操作系コマンド")


@app.command("drop-db")
def drop_db():
    """
    全テーブルを drop します
    """
    # 非同期関数を同期的に実行
    asyncio.run(_drop_db_async())


async def _drop_db_async():
    """非同期でスキーマを drop_all します"""
    typer.echo("ドロップ中…")
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    # 接続プールをクリーンアップ
    await async_engine.dispose()
    typer.secho("ドロップ完了", fg=typer.colors.GREEN)


@app.command("create-db")
def create_db():
    """
    全テーブルを作成します
    """
    # 非同期関数を同期的に実行
    asyncio.run(_create_db_async())


async def _create_db_async():
    """非同期でスキーマを create_all します"""
    typer.echo("テーブル作成中…")
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    # 接続プールをクリーンアップ
    await async_engine.dispose()
    typer.secho("テーブル作成完了", fg=typer.colors.GREEN)


@app.command("reset-db")
def reset_db():
    """
    テーブルを全て drop → 再作成してスキーマをリセットします
    """
    # 非同期関数を同期的に実行
    asyncio.run(_reset_db_async())


async def _reset_db_async():
    """非同期でスキーマを drop_all → create_all します"""
    typer.echo("ドロップ＆リクリエイト中…")
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    # 接続プールをクリーンアップ
    await async_engine.dispose()
    typer.secho("リセット完了", fg=typer.colors.GREEN)


@app.command("seed-db")
def init_db():
    """
    同期関数のラッパー。
    内部で非同期版を asyncio.run() して実行します。
    """
    typer.echo("DB 初期化を開始します…")
    asyncio.run(_seed_db_async())
    typer.secho("DB 初期化＆シード投入 完了", fg=typer.colors.GREEN)


async def _seed_db_async():
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    typer.echo("シード投入中…")
    session = AsyncSessionLocal()
    try:
        async with session.begin():
            await seed_catalogs(session)
            # …他テーブルのシード…
    finally:
        # 1) セッションを明示的に閉じる
        await session.close()

    # 2) エンジンのプールを破棄
    await async_engine.dispose()

    typer.secho("DB 初期化＆シード投入が完了しました", fg=typer.colors.GREEN)


@app.command("refresh-db")
def refresh_db():
    """
    全テーブルを drop → create → seed で再構築します
    """
    typer.echo("DB 再構築を開始します…")
    asyncio.run(_refresh_db())
    typer.secho("DB 再構築 完了", fg=typer.colors.GREEN)


async def _refresh_db():
    await _reset_db_async()
    await _seed_db_async()
