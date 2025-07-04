# app/cli/main.py
import asyncio
import typer
from .db import app as db_app
# ② planning_catalog_items_importer のコマンドを追加
from .importer import app as import_app

cli = typer.Typer()

# サブコマンドとして登録
cli.add_typer(db_app, name="db")
cli.add_typer(import_app, name="import")


def main():
    asyncio.run(cli())


if __name__ == "__main__":
    main()
