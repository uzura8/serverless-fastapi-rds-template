import asyncio
import csv
import typer
import gc
import re
from typing import Any
from pathlib import Path
from pydantic import ValidationError
# from sqlalchemy.exc import SQLAlchemyError
from app.db.session import AsyncSessionLocal, async_engine
from app.repositories import (
    PlanningRepository,
    CatalogRepository,
    PlanningCatalogRepository,
    PlanningCatalogItemRepository,
    PlanningItemRepository,
    ItemRepository,
)
from app.services.importers.planning_catalog_items.item_mapper import to_item_upsert_payload_from_record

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
        self.plan_item_repo = None  # PlanningItemRepository
        self.item_repo = None  # ItemRepository

        self._cat_codes: set[str] = set()

    def run(self):
        # ここだけ asyncio.run()。以降は await で一貫
        asyncio.run(self._run_async())

    async def _run_async(self):
        try:
            self._cat_codes = await self._load_catalog_codes()
            raw_records = self._load_and_cast()
            self._validate_records(raw_records)  # Pydantic 検証
            self._set_repos()
            await self._import_in_chunks(raw_records)
            self._print_summary()
        finally:
            # 検証やロード途中で落ちても必ずクローズ
            await self._cleanup()

    def _load_and_cast(self) -> list[dict[str, int | float | str | None]]:
        """
        CSVを読み込んでキャスト済みのレコード(dict)一覧を返す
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
                # 完全に空の行はスキップ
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

                # catalog_code が DBに存在しないコードならスキップ
                if rec.get("catalog_code") not in self._cat_codes:
                    typer.secho(
                        f"Skipping line {lineno}: unknown catalog_code '{rec.get('catalog_code')}'",
                        fg=typer.colors.YELLOW
                    )
                    continue

                # item_code が '00000000' (スクロール商品)ならスキップ
                if rec.get("item_code") == "00000000":
                    typer.secho(
                        f"Skipping line {lineno}: invalid item_code '00000000'", fg=typer.colors.YELLOW)
                    continue

                # item_code が 9 で始まる8桁の数値ならスキップ（例: 90000001）→1回のみの企画商品
                code_str = str(rec.get("item_code") or "")
                if re.fullmatch(r"9\d{7}", code_str):
                    typer.secho(
                        f"Skipping line {lineno}: item_code starts with 9 and has 8 digits '{code_str}'",
                        fg=typer.colors.YELLOW
                    )
                    continue

                records.append(rec)
        return records

    def _set_repos(self):
        if self.session is None:
            self.session = AsyncSessionLocal()
        self.plan_repo = PlanningRepository(self.session)
        self.cat_repo = CatalogRepository(self.session)
        self.plan_cat_repo = PlanningCatalogRepository(self.session)
        self.plan_cat_item_repo = PlanningCatalogItemRepository(self.session)
        self.plan_item_repo = PlanningItemRepository(self.session)
        self.item_repo = ItemRepository(self.session)

    async def _import_in_chunks(self, records: list[dict]):
        total = len(records)
        for offset in range(0, total, self.chunk_size):
            chunk = records[offset: offset + self.chunk_size]
            try:
                await self._process_chunk(chunk, offset, total)
                # ここまで来たら with begin が正常終了 ⇒ COMMIT 済み
                typer.secho(
                    f"Committed {offset + 1}–{min(offset + self.chunk_size, total)}",
                    fg=typer.colors.BLUE
                )
            except Exception as err:
                # 失敗チャンクを記録して、処理は終了（再送出）
                self._unsaved.extend(chunk)
                typer.secho(
                    f"Error at chunk {offset + 1}: {err}", fg=typer.colors.RED)
                raise  # ← ここで止める

    async def _process_chunk(self, chunk: list[dict], offset: int, total: int):
        # ここでは try/except を置かず、失敗時は例外を上へ伝播させる
        # with コンテキストは例外時に自動で ROLLBACK、正常終了で COMMIT
        async with self.session.begin():
            for rec in chunk:
                await self._process_record(rec)

    async def _process_record(self, raw: dict):
        pcode = raw["planning_code"]
        ccode = raw['catalog_code']
        # Create planning, catalog, and planning_catalog if not exist
        pc_id = await self._get_or_create_pcatalog(pcode, ccode)

        rec = WebcataItemRecordSchema(**raw)  # バリデーション＆型変換

        # Create or update item record
        item_payload = to_item_upsert_payload_from_record(rec)
        item, is_new_item = await self.item_repo.upsert_from_payload(item_payload, flush_on_create=True)

        # Create planning_catalog_item record
        payload = rec.model_dump(exclude_none=True)  # None を除外して dict に変換

        await self.plan_cat_item_repo.upsert({
            "planning_catalog_id": pc_id,
            "catalog_item_code": rec.catalog_item_code,
            ** payload
        })

        # Create planning_item record
        plan_item_payload = {
            "planning_code": pcode,
            "item_code": rec.item_code,
            "source_catalog_code": ccode,
            "source_catalog_item_code": rec.catalog_item_code
        }
        if is_new_item:
            plan_item_payload["is_new_item"] = True  # 今回 insert された item だけ
        await self.plan_item_repo.upsert_from_payload(plan_item_payload)

    async def _get_or_create_pcatalog(self, pcode: str, ccode: str) -> int:
        key = (pcode, ccode)
        pc_id = self._pc_cache.get(key)
        if pc_id is not None:
            return pc_id

        created_parent = False

        if pcode not in self._seen_plannings:
            await self.plan_repo.get_or_create(pcode)  # ここでは flush しない前提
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
        if getattr(self, "session", None) is not None:
            try:
                await self.session.close()
            finally:
                self.session = None
        await async_engine.dispose()
        gc.collect()

    async def _load_catalog_codes(self) -> set[str]:
        """
        DBから既存のカタログコード一覧を取得する
        """
        async with AsyncSessionLocal() as s:
            tmp_repo = CatalogRepository(s)
            cats = await tmp_repo.get_all(order_by=[("code", "asc")])
            return {str(c.code).zfill(3) for c in cats}

    def _print_summary(self):
        if self._unsaved:
            typer.secho(
                f"\n未登録レコード数: {len(self._unsaved)}", fg=typer.colors.YELLOW)
            for r in self._unsaved:
                typer.echo(str(r))
        else:
            typer.secho("\nすべてのレコードが登録されました。", fg=typer.colors.GREEN)
