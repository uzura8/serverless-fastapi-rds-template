import asyncio
import csv
import typer
import gc
from typing import Any
from pathlib import Path
from pydantic import ValidationError
from sqlalchemy.exc import SQLAlchemyError
from app.db.session import AsyncSessionLocal, async_engine
from app.repositories import (
    PlanningRepository,
    CatalogRepository,
    PlanningCatalogRepository,
    PlanningCatalogItemRepository,
    ItemRepository,
)
from app.services.importers.planning_catalog_items.item_mapper import map_from_planning_catalog_item

from .csv_mapper import COLUMN_MAP, CAST_MAP
from .schema import WebcataItemRecordSchema


class WebcataItemsImporter:
    def __init__(self, file_path: Path, chunk_size: int):
        self.file_path = file_path
        self.chunk_size = chunk_size
        self.session = None  # 後で AsyncSessionLocal() をセット
        # キャッシュ初期化
        self._seen_plannings: set[str] = set()
        self._seen_catalogs: set[str] = set()
        self._pc_cache: dict[tuple[str, str], int] = {}
        self._unsaved: list[dict] = []
        # リポジトリ
        self.plan_repo = None  # PlanningRepository
        self.cat_repo = None  # CatalogRepository
        self.plan_cat_repo = None  # PlanningCatalogRepository
        self.plan_cat_item_repo = None  # PlanningCatalogItemRepository
        self.plan_cat_item_detail_repo = None  # PlanningCatalogItemDetailRepository
        self.item_repo = None  # ItemRepository

    def run(self):
        raw_records = self._load_and_cast()
        self._validate_records(raw_records)  # Pydantic で全レコードを検証
        asyncio.run(self._import_in_chunks(raw_records))
        self._print_summary()

    def _load_and_cast(self) -> list[dict[str, int | float | str | None]]:
        """
        TSVを読み込んでキャスト済みのレコード(dict)一覧を返す
        """
        if not self.file_path.exists():
            typer.secho(
                f"File Not Found: {self.file_path}", fg=typer.colors.RED)
            raise typer.Exit(code=1)

        typer.echo("Importing webcata items from CSV file...")
        records: list[dict[str, int | float | str | None]] = []
        with open(self.file_path, encoding="cp932", newline="") as f:
            reader = csv.reader(f, delimiter=",")
            next(reader, None)  # ヘッダ行をスキップ

            for lineno, row in enumerate(reader, start=2):
                # 1) 完全に空の行はスキップ
                if not any(cell.strip() for cell in row):
                    continue

                rec: dict[str, int | float | str | None] = {}
                for idx, field in enumerate(COLUMN_MAP):
                    if field is None or idx >= len(row):
                        continue
                    raw = row[idx].strip()
                    caster = CAST_MAP.get(field, str)
                    try:
                        rec[field] = caster(raw)
                    except Exception:
                        rec[field] = None

                # item_code が '00000000' ならスキップ
                if rec.get("item_code") == "00000000":
                    typer.secho(
                        f"Skipping line {lineno}: invalid item_code '00000000'", fg=typer.colors.YELLOW)
                    continue

                records.append(rec)
        return records

    async def _import_in_chunks(self, records: list[dict]):
        total = len(records)
        self.session = AsyncSessionLocal()
        self.plan_repo = PlanningRepository(self.session)
        self.cat_repo = CatalogRepository(self.session)
        self.plan_cat_repo = PlanningCatalogRepository(self.session)
        self.plan_cat_item_repo = PlanningCatalogItemRepository(self.session)
        self.item_repo = ItemRepository(self.session)
        try:
            for offset in range(0, total, self.chunk_size):
                chunk = records[offset:offset + self.chunk_size]
                await self._process_chunk(chunk, offset, total)
        finally:
            await self._cleanup()

    async def _process_chunk(self, chunk: list[dict], offset: int, total: int):
        try:
            async with self.session.begin():
                for rec in chunk:
                    await self._process_record(rec)
            typer.secho(
                f"Committed {offset + 1}–{min(offset + self.chunk_size, total)}", fg=typer.colors.BLUE)
        except SQLAlchemyError as err:
            self._unsaved.extend(chunk)
            typer.secho(
                f"Error at chunk {offset + 1}: {err}", fg=typer.colors.RED)
            raise

    async def _process_record(self, raw: dict):
        pcode = raw["planning_code"]
        ccode = raw['catalog_code']
        # Create planning, catalog, and planning_catalog if not exist
        pc_id = await self._get_or_create_pcatalog(pcode, ccode)

        rec = WebcataItemRecordSchema(**raw)  # バリデーション＆型変換

        # Create or update item record
        item_payload = map_from_planning_catalog_item(rec)
        item = await self.item_repo.upsert_by_planning_catalog_item(
            item_payload, is_flush=True, skip_update_cols=[
                "label", "label_for_printing"
            ])

        # Create planning_catalog_item record
        payload = rec.model_dump(exclude_none=True)  # None を除外して dict に変換

        await self.plan_cat_item_repo.upsert({
            "planning_catalog_id": pc_id,
            "item_code": item.code,
            **payload
        }, is_flush=True)

    async def _get_or_create_pcatalog(self, pcode: str, ccode: str) -> int:
        if pcode not in self._seen_plannings:
            await self.plan_repo.get_or_create(pcode)
            self._seen_plannings.add(pcode)
        if ccode not in self._seen_catalogs:
            await self.cat_repo.get_or_create(ccode)
            self._seen_catalogs.add(ccode)
        key = (pcode, ccode)
        if key not in self._pc_cache:
            pc = await self.plan_cat_repo.get_or_create(pcode, ccode)
            self._pc_cache[key] = pc.id
        return self._pc_cache[key]

    def _validate_records(self, records: list[dict[str, Any]]) -> None:
        """
        Pydantic で全レコードを検証し、
        NGの行番号があればまとめてエラーとして停止する。
        """
        invalid: list[int] = []
        for idx, rec in enumerate(records, start=1):
            try:
                WebcataItemRecordSchema(**rec)
            except ValidationError:
                invalid.append(idx)

        if invalid:
            typer.secho(
                f"バリデーションエラー: 以下の行が不正です → {invalid}",
                fg=typer.colors.RED
            )
            # 必要なら詳細エラーも出力できる
            raise typer.Exit(code=1)

    async def _cleanup(self):
        await self.session.close()
        await async_engine.dispose()
        gc.collect()

    def _print_summary(self):
        if self._unsaved:
            typer.secho(
                f"\n未登録レコード数: {len(self._unsaved)}", fg=typer.colors.YELLOW)
            for r in self._unsaved:
                typer.echo(str(r))
        else:
            typer.secho("\nすべてのレコードが登録されました。", fg=typer.colors.GREEN)
