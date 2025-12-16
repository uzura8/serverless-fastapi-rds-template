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
    CatalogContentRepository,
    PlanningCatalogRepository,
    PlanningCatalogItemRepository,
    PlanningCatalogItemDetailRepository,
    PlanningCatalogPageItemRepository,
    CatalogContentPlanningCatalogPageRepository,
    PlanningCatalogPageRepository,
    PlanningItemRepository,
    ItemRepository,
)
from app.services.importers.planning_catalog_items.item_mapper import to_item_upsert_payload_from_record
from app.utils.service import expand_planning_format

from .tsv_mapper import COLUMN_MAP, CAST_MAP
from .schema import (
    PlanningCatalogItemRecordSchema,
)


class PlanningCatalogItemsImporter:
    def __init__(self, file_path: Path, chunk_size: int):
        self.file_path = file_path
        self.chunk_size = chunk_size
        self.session = None  # 後で AsyncSessionLocal() をセット
        # キャッシュ初期化
        self._seen_plannings: set[str] = set()
        self._seen_catalogs: set[str] = set()
        self._pc_cache: dict[tuple[str, str], int] = {}
        self._cat_cont_cache: dict[tuple[int, str], int] = {}
        self._unsaved: list[dict] = []
        # リポジトリ
        self.plan_repo = None  # PlanningRepository
        self.cat_repo = None  # CatalogRepository
        self.cat_cont_repo = None  # CatalogContentRepository
        self.plan_cat_repo = None  # PlanningCatalogRepository
        self.plan_cat_item_repo = None  # PlanningCatalogItemRepository
        self.plan_cat_item_detail_repo = None  # PlanningCatalogItemDetailRepository
        self.plan_cat_page_repo = None  # PlanningCatalogPageRepository
        self.plan_cat_page_item_repo = None  # PlanningCatalogPageItemRepository
        self.cat_cont_pcp_repo = None  # CatalogContentPlanningCatalogPageRepository
        self.plan_item_repo = None  # PlanningItemRepository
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

        typer.echo("Importing planning catalog items from TSV file...")
        records: list[dict[str, int | float | str | None]] = []
        with open(self.file_path, encoding="cp932", newline="") as f:
            reader = csv.reader(f, delimiter="\t")
            for row in reader:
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

                # next_planning_code があれば展開する
                short = rec.get("next_planning_code")
                base = rec.get("planning_code")
                if short and isinstance(short, str) and isinstance(base, str):
                    try:
                        rec["next_planning_code"] = expand_planning_format(
                            short, base)
                    except ValueError as e:
                        # 必要に応じてログ出力 or 例外再スロー
                        typer.secho(
                            f"expand_planning_format error: {e}", fg=typer.colors.YELLOW)

                records.append(rec)
        return records

    async def _import_in_chunks(self, records: list[dict]):
        total = len(records)
        self.session = AsyncSessionLocal()
        self.plan_repo = PlanningRepository(self.session)
        self.cat_repo = CatalogRepository(self.session)
        self.cat_cont_repo = CatalogContentRepository(self.session)
        self.plan_cat_repo = PlanningCatalogRepository(self.session)
        self.plan_cat_page_repo = PlanningCatalogPageRepository(self.session)
        self.plan_cat_item_repo = PlanningCatalogItemRepository(self.session)
        self.plan_cat_item_detail_repo = PlanningCatalogItemDetailRepository(
            self.session)
        self.cat_cont_pcp_repo = CatalogContentPlanningCatalogPageRepository(
            self.session)
        self.plan_cat_page_item_repo = PlanningCatalogPageItemRepository(
            self.session)
        self.plan_item_repo = PlanningItemRepository(self.session)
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

        rec = PlanningCatalogItemRecordSchema(**raw)  # バリデーション＆型変換

        # Create or update item record
        item_payload = to_item_upsert_payload_from_record(rec)
        item, is_new_item = await self.item_repo.upsert_from_payload(item_payload, flush_on_create=True)

        # Create planning_catalog_item record
        payload = rec.model_dump(exclude_none=True)  # None を除外して dict に変換

        plan_cat_item = await self.plan_cat_item_repo.upsert({
            "planning_catalog_id": pc_id,
            "item_code": item.code,
            **payload
        }, flush_on_create=True)

        await self.plan_cat_item_detail_repo.upsert({
            "planning_catalog_item_id": plan_cat_item.id,
            "planning_catalog_id": pc_id,
            **payload
        }, flush_on_create=True)

        # Create planning_item record
        plan_item_payload = {
            "planning_code": pcode,
            "item_code": item.code,
            "source_catalog_code": ccode,
            "source_catalog_item_code": rec.catalog_item_code,
        }
        if is_new_item:
            plan_item_payload["is_new_item"] = True  # 今回 insert された item だけ
        await self.plan_item_repo.upsert_from_payload(plan_item_payload)

        # Create planning_catalog_page record
        plan_cat_page = await self.plan_cat_page_repo.get_or_create(
            pc_id,
            rec.page_number,
            flush_on_create=True,
        )

        # Create planning_catalog_page_item record
        await self.plan_cat_page_item_repo.upsert({
            "planning_catalog_page_id": plan_cat_page.id,
            "planning_catalog_item_id": plan_cat_item.id,
            **payload
        }, flush_on_create=True)

        # Create catalog_content record
        if rec.catalog_content_name:
            cat_cont_id = await self._get_catalog_content_id(pc_id, rec.catalog_content_name)

            # Create CatalogContentPlanningCatalogPage record
            await self.cat_cont_pcp_repo.get_or_create(
                catalog_content_id=cat_cont_id,
                planning_catalog_page_id=plan_cat_page.id,
                flush_on_create=True
            )

    async def _get_or_create_pcatalog(self, pcode: str, ccode: str) -> int:
        key = (pcode, ccode)
        pc_id = self._pc_cache.get(key)
        if pc_id is not None:
            return pc_id

        created_parent = False

        if pcode not in self._seen_plannings:
            await self.plan_repo.get_or_create(pcode)
            self._seen_plannings.add(pcode)
            created_parent = True

        if ccode not in self._seen_catalogs:
            await self.cat_repo.get_or_create(ccode)
            self._seen_catalogs.add(ccode)
            created_parent = True

        # 親を新規作成したときだけ flush（FK整合のため）
        if created_parent:
            await self.session.flush()

        pc = await self.plan_cat_repo.get_or_create(
            pcode, ccode, flush_on_create=True
        )
        self._pc_cache[key] = pc.id
        return pc.id

    async def _get_catalog_content_id(self, planning_catalog_id: int, name: str) -> int:
        """
        planning_catalog_id と name に対応する CatalogContent の ID を取得し、
        存在しなければ新規作成してその ID を返す。
        キャッシュを利用して、同じ planning_catalog_id と name の組み合わせで
        何度も呼ばれた場合は、キャッシュから即座に返す。
        """
        key = (planning_catalog_id, name)
        if key in self._cat_cont_cache:
            return self._cat_cont_cache[key]

        cat_cont = await self.cat_cont_repo.get_or_create(
            planning_catalog_id,
            name,
            flush_on_create=True,
        )
        self._cat_cont_cache[key] = cat_cont.id
        return cat_cont.id

    def _validate_records(self, records: list[dict[str, Any]]) -> None:
        """
        Pydantic で全レコードを検証し、
        NGの行番号があればまとめてエラーとして停止する。
        """
        invalid: list[int] = []
        for idx, rec in enumerate(records, start=1):
            try:
                PlanningCatalogItemRecordSchema(**rec)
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
