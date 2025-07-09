from typing import Any, List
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
from app.schemas.planning_catalog_page_item_join import PCPageItemJoinPCItemSchema
from .base import BaseRepository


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

    def build_list_query(self, min_slot_area: float = 0.0):
        pcp = aliased(PCP)
        pci = aliased(PCI)
        pc = aliased(PC)

        stmt = (
            select(
                pc.planning_code.label("planning_code"),
                pc.catalog_code.label("catalog_code"),
                pci.catalog_item_code.label("catalog_item_code"),
                pci.item_code.label("item_code"),
                pci.label.label("label"),
                pci.label_for_printing.label("label_for_printing"),
                pci.lead.label("lead"),
                pci.notice_text.label("notice_text"),
                pci.spec_text.label("spec_text"),
                pci.image_code.label("image_code"),
                pci.deliv_temp_type.label("delive_temp_type"),
                pci.tasteable_days.label("tastable_days"),
                pci.consumable_days.label("consumable_days"),
                pci.consumable_after_deliv.label("consumable_after_deliv"),
                pci.price_inc_tax.label("price_inc_tax"),
                pci.price_ex_tax.label("price_ex_tax"),
                pcp.page_number.label("page_number"),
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
        if min_slot_area > 0:
            stmt = stmt.where(PCPI.slot_area > min_slot_area)
        return stmt

    async def list_items(
        self,
        offset: int = 0,
        limit: int = 20,
        min_slot_area: float = 0
    ) -> List[PCPageItemJoinPCItemSchema]:
        pcp_alias = aliased(PCP)
        pci_alias = aliased(PCI)
        pc_alias = aliased(PC)
        # ccpcp_alias = aliased(CCPCP)
        # cc_alias = aliased(CC)

        stmt = (
            select(
                pc_alias.planning_code,
                pc_alias.catalog_code,
                pci_alias.catalog_item_code,
                # cc_alias.name,
                pci_alias.item_code,
                pci_alias.label,
                pci_alias.label_for_printing,
                pci_alias.lead,
                pci_alias.notice_text,
                pci_alias.spec_text,
                pci_alias.image_code,
                pci_alias.deliv_temp_type,
                pci_alias.tasteable_days,
                pci_alias.consumable_days,
                pci_alias.consumable_after_deliv,
                pci_alias.price_inc_tax,
                pci_alias.price_ex_tax,
                pcp_alias.page_number,
                PCPI.slot_size,
                PCPI.slot_area,
                PCPI.pos_x,
                PCPI.pos_y,
            )
            .select_from(PCPI)
            .join(pcp_alias, PCPI.planning_catalog_page_id == pcp_alias.id, isouter=True)
            .join(pci_alias, PCPI.planning_catalog_item_id == pci_alias.id, isouter=True)
            .join(pc_alias, pcp_alias.planning_catalog_id == pc_alias.id, isouter=True)
        )

        if min_slot_area > 0:
            stmt = stmt.where(PCPI.slot_area > min_slot_area)

        stmt = stmt.offset(offset).limit(limit)

        result = await self.session.execute(stmt)
        rows = result.all()
        return [
            {
                "planning_code": r[0],
                "catalog_code": r[1],
                "catalog_item_code": r[2],
                "item_code": r[3],
                "label": r[4],
                "label_for_printing": r[5],
                "lead": r[6],
                "notice_text": r[7],
                "spec_text": r[8],
                "image_code": r[9],
                "deliv_temp_type": r[10],
                "tasteable_days": r[11],
                "consumable_days": r[12],
                "consumable_after_deliv": r[13],
                "price_inc_tax": r[14],
                "price_ex_tax": r[15],
                "page_number": r[16],
                "slot_size": r[17],
                "slot_area": r[18],
                "pos_x": r[19],
                "pos_y": r[20],
            }
            for r in rows
        ]
