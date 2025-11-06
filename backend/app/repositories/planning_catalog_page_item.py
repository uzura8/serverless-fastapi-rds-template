from typing import Any, List, Optional, Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased

from app.models import (
    PlanningCatalogPageItemModel as PCPI,
    PlanningCatalogPageModel as PCP,
    PlanningCatalogItemModel as PCI,
    PlanningCatalogModel as PC,
    # CatalogContentPlanningCatalogPageModel as CCPCP,
    # CatalogContentModel as CC,
)
from app.schemas.catalog_page_item import CatalogPageItemSchema
from .base import BaseRepository
from app.schemas.catalog_page_item import SortKey
from app.schemas.common.pagination import Order


class PlanningCatalogPageItemRepository(
    BaseRepository[PCPI]
):
    def __init__(self, session: AsyncSession):
        super().__init__(PCPI, session)


# repositories/planning_catalog_page_item.py

    async def upsert_by_planning_catalog_item(
        self,
        planning_catalog_page_id: int,
        planning_catalog_item_id: int,
        data: dict[str, Any],
        *,
        lock_existing: bool = True,
        skip_update_cols: Sequence[str] | None = None,
    ) -> PCPI:
        """
        一意キー: (planning_catalog_page_id, planning_catalog_item_id)
        - 外側Tx前提（async with session.begin():）
        - 競合は _safe_insert_new() の SAVEPOINT + flush で局所ロールバック
        - flush/commit/rollback はここではしない
        """
        # 既存取得（必要なら行ロック）
        stmt = select(PCPI).where(
            PCPI.planning_catalog_page_id == planning_catalog_page_id,
            PCPI.planning_catalog_item_id == planning_catalog_item_id,
        )
        if lock_existing:
            stmt = stmt.with_for_update()
        res = await self.session.execute(stmt)
        obj = res.scalars().one_or_none()

        # ペイロード整形（モデル定義に存在するキーだけ）
        payload = self._filter_payload(data)
        # スロット位置など計算フィールドは外す
        payload.pop("slot_area", None)

        # Create new item
        if obj is None:
            insert_payload = {
                "planning_catalog_page_id": planning_catalog_page_id,
                "planning_catalog_item_id": planning_catalog_item_id,
                **payload,
            }
            obj = await self._safe_insert_new(insert_payload)
            if obj is not None:
                return obj

            res = await self.session.execute(stmt)
            obj = res.scalars().one_or_none()
            if obj is None:
                raise RuntimeError("race insert failed unexpectedly")
            return obj

        # 既存あり → 差分更新
        skip = set(skip_update_cols or ())
        for col in PCPI.__mapper__.columns:
            key = col.key
            # 複合一意キーは更新しない
            if key in ("planning_catalog_page_id", "planning_catalog_item_id"):
                continue
            if key in skip or key not in payload:
                continue
            new_val = payload[key]
            if new_val is None:
                continue  # Noneで潰さない方針
            if getattr(obj, key) != new_val:
                setattr(obj, key, new_val)

        return obj

    def build_list_query(
        self,
        *,
        slot_area_min: Optional[float] = None,
        slot_area_max: Optional[float] = None,
        planning_code: Optional[str] = None,
        catalog_code: Optional[str] = None,
        item_code: Optional[str] = None,
        sort: Optional[SortKey] = None,
        order: Order = "asc",
    ):

        pcp = aliased(PCP)
        pci = aliased(PCI)
        pc = aliased(PC)

        stmt = (
            select(
                pcp.id.label("planning_catalog_page_id"),
                pci.planning_catalog_id.label("planning_catalog_id"),
                pc.planning_code.label("planning_code"),
                pc.catalog_code.label("catalog_code"),
                pcp.page_number.label("page_number"),
                pci.id.label("planning_catalog_item_id"),
                pci.catalog_item_code.label("catalog_item_code"),
                pci.item_code.label("item_code"),
                pci.label.label("label"),
                pci.label_for_printing.label("label_for_printing"),
                pci.lead.label("lead"),
                pci.notice_text.label("notice_text"),
                pci.spec_text.label("spec_text"),
                pci.image_code.label("image_code"),
                pci.deliv_temp_type.label("deliv_temp_type"),
                pci.tasteable_days.label("tastable_days"),
                pci.consumable_days.label("consumable_days"),
                pci.consumable_after_deliv.label("consumable_after_deliv"),
                pci.price_inc_tax.label("price_inc_tax"),
                pci.price_ex_tax.label("price_ex_tax"),
                PCPI.slot_size.label("slot_size"),
                PCPI.slot_area.label("slot_area"),
                PCPI.pos_x.label("pos_x"),
                PCPI.pos_y.label("pos_y"),
            )
            .select_from(PCPI)
            .join(pcp, PCPI.planning_catalog_page_id == pcp.id, isouter=True)
            .join(pci, PCPI.planning_catalog_item_id == pci.id, isouter=True)
            .join(pc, pcp.planning_catalog_id == pc.id, isouter=True)
        )

        if planning_code:
            stmt = stmt.where(pc.planning_code == planning_code)
        if catalog_code:
            stmt = stmt.where(pc.catalog_code == catalog_code)
        if slot_area_min is not None:
            stmt = stmt.where(PCPI.slot_area >= slot_area_min)
        if slot_area_max is not None:
            stmt = stmt.where(PCPI.slot_area <= slot_area_max)
        if item_code:
            stmt = stmt.where(pci.item_code == item_code)

        column_map: dict[SortKey, Any] = {
            "planning_code": pc.planning_code,
            "catalog_code": pc.catalog_code,
            "item_code": pci.item_code,
            "slot_area": PCPI.slot_area,
        }
        if sort in column_map:
            col = column_map[sort]
            stmt = stmt.order_by(col.desc() if order == "desc" else col.asc())
        return stmt

    async def list_items(
        self,
        offset: int = 0,
        limit: int = 20,
        *,
        slot_area_min: Optional[float] = None,
        slot_area_max: Optional[float] = None,
        planning_code: Optional[str] = None,
        catalog_code: Optional[str] = None,
        item_code: Optional[str] = None,
        sort: Optional[SortKey] = None,
        order: Order = "asc",
    ) -> List[CatalogPageItemSchema]:
        stmt = self.build_list_query(
            slot_area_min=slot_area_min,
            slot_area_max=slot_area_max,
            planning_code=planning_code,
            catalog_code=catalog_code,
            item_code=item_code,
            sort=sort,
            order=order,
        ).offset(offset).limit(limit)

        result = await self.session.execute(stmt)
        rows = result.all()

        return [
            {**r._asdict()}
            for r in rows
        ]
