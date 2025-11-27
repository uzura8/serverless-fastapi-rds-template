from typing import Any, List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased
from app.models import (
    PlanningCatalogPageItemModel as PCPI,
    PlanningCatalogPageModel as PCP,
    PlanningCatalogItemModel as PCI,
    PlanningCatalogItemDetailModel as PCID,
    PlanningCatalogModel as PC,
    CatalogModel as C,
)
from app.schemas.catalog_page_item import CatalogPageItemSchema
from .base import BaseRepository
from app.schemas.catalog_page_item import SortKey
from app.schemas.common.pagination import Order


class PlanningCatalogPageItemRepository(
    BaseRepository[PCPI]
):
    _UNIQUE = ("planning_catalog_page_id", "planning_catalog_item_id")

    def __init__(self, session: AsyncSession):
        super().__init__(PCPI, session, computed_fields={"slot_area"})

    async def upsert(
        self,
        data: dict[str, Any],
        *,
        flush_on_create: bool = False
    ) -> PCPI:
        # Ensure all unique keys are present
        uniq = getattr(self, "_UNIQUE")
        if not uniq:
            raise ValueError("Unique keys are not defined.")
        missing = [k for k in uniq if data.get(k) is None]
        if missing:
            raise ValueError(
                f"required unique key(s) missing: {', '.join(missing)}")

        payload = self._filter_payload(data)
        res = await self.save(
            payload,
            identify=self._UNIQUE,  # 複合ユニークで探索
            if_exists="update_all",
            null_policy="ignore",   # None は上書きしない
            flush_on_create=flush_on_create,
        )
        return res.obj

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
        pcid = aliased(PCID)
        c = aliased(C)

        stmt = (
            select(
                pcp.id.label("planning_catalog_page_id"),
                pci.planning_catalog_id.label("planning_catalog_id"),
                pc.planning_code.label("planning_code"),
                pc.catalog_code.label("catalog_code"),
                c.label.label("catalog_label"),
                pcp.page_number.label("page_number"),
                pci.id.label("planning_catalog_item_id"),
                pci.catalog_item_code.label("catalog_item_code"),
                pci.item_code.label("item_code"),
                pci.label.label("label"),
                pci.label_for_printing.label("label_for_printing"),
                pci.lead.label("lead"),
                pci.image_code.label("image_code"),
                pci.deliv_temp_type.label("deliv_temp_type"),
                pci.price_inc_tax.label("price_inc_tax"),
                pci.price_ex_tax.label("price_ex_tax"),
                pcid.notice_text.label("notice_text"),
                pcid.spec_text.label("spec_text"),
                pcid.tasteable_days.label("tastable_days"),
                pcid.consumable_days.label("consumable_days"),
                pcid.consumable_after_deliv.label("consumable_after_deliv"),
                PCPI.slot_size.label("slot_size"),
                PCPI.slot_area.label("slot_area"),
                PCPI.pos_x.label("pos_x"),
                PCPI.pos_y.label("pos_y"),
            )
            .select_from(PCPI)
            .join(pcp, PCPI.planning_catalog_page_id == pcp.id, isouter=True)
            .join(pci, PCPI.planning_catalog_item_id == pci.id, isouter=True)
            .join(pcid, pci.id == pcid.planning_catalog_item_id, isouter=True)
            .join(pc, pcp.planning_catalog_id == pc.id, isouter=True)
            .join(c, pc.catalog_code == c.code, isouter=True)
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
