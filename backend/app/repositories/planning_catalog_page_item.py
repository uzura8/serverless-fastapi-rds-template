from typing import Any, List, Optional
from fastapi import Depends
from app.db.session import get_session
from app.schemas.planning_catalog_page_item import PlanningCatalogPageItemSchema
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
    BaseRepository[PCPI, PlanningCatalogPageItemSchema]
):
    def __init__(self, session: AsyncSession = Depends(get_session)):
        super().__init__(PCPI, session)

    async def upsert_by_planning_catalog_item(
        self,
        planning_catalog_page_id: int,
        planning_catalog_item_id: int,
        data: dict[str, Any],
    ) -> PCPI:
        """
        planning_catalog_page_id と planning_catalog_item_id に対応する PlanningCatalogPageItemModel を取得し、
        存在しなければ自動登録する。
        """
        stmt = select(PCPI).where(
            PCPI.planning_catalog_page_id == planning_catalog_page_id,
            PCPI.planning_catalog_item_id == planning_catalog_item_id,
        )
        res = await self.session.execute(stmt)
        payload = self._filter_payload(data)
        payload.pop("slot_area", None)
        page_item = res.scalars().first()
        if page_item is None:
            page_item = PCPI(
                planning_catalog_page_id=planning_catalog_page_id,
                planning_catalog_item_id=planning_catalog_item_id,
                **payload
            )
            self.session.add(page_item)
        else:
            for k, v in payload.items():
                setattr(page_item, k, v)
        return page_item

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
