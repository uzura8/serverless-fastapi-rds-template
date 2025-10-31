import typer
from pathlib import Path
from app.services.importers.planning_catalog_items.importer import PlanningCatalogItemsImporter
from app.services.importers.webcata_items.importer import WebcataItemsImporter

app = typer.Typer(help="TSVから企画回商品情報をインポートする")


@app.command("planning-catalog-items")
def import_planning_catalog_items(
    # Exp: python -m app.cli.main import planning-catalog-items var/hoge.csv
    file_path: Path = typer.Argument(..., help="CP932, タブ区切り, CRLF, ヘッダ無しTSV"),
    chunk_size: int = typer.Option(
        500, "--chunk-size", "-n", help="1トランザクションあたりの処理件数")
):
    importer = PlanningCatalogItemsImporter(file_path, chunk_size)
    importer.run()


@app.command("webcata-items")
def import_webcata_items(
    # Exp: python -m app.cli.main import planning-catalog-items var/hoge.csv
    file_path: Path = typer.Argument(..., help="CP932, タブ区切り, LF, ヘッダありCSV"),
    chunk_size: int = typer.Option(
        500, "--chunk-size", "-n", help="1トランザクションあたりの処理件数")
):
    importer = WebcataItemsImporter(file_path, chunk_size)
    importer.run()
