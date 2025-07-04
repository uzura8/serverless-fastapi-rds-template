import typer
from pathlib import Path
from app.services.importers.planning_catalog_items.importer import PlanningCatalogItemsImporter

app = typer.Typer(help="TSVから企画回商品情報をインポートする")


@app.command("planning-catalog-items")
def import_planning_catalog_items(
    # Exp: python -m app.cli.main import planning-catalog-items var/hoge.csv
    tsv_file: Path = typer.Argument(..., help="CP932, タブ区切り, CRLF, ヘッダ無しTSV"),
    chunk_size: int = typer.Option(
        500, "--chunk-size", "-n", help="1トランザクションあたりの処理件数")
):
    importer = PlanningCatalogItemsImporter(tsv_file, chunk_size)
    importer.run()
