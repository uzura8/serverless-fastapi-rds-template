from typing import Any
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased
from app.models import TagModel
from app.schemas.common.pagination import Order
from app.schemas.item import SortKey
from .base import BaseRepository


class TagRepository(BaseRepository[TagModel]):
    _UNIQUE = ("name",)

    def __init__(self, session: AsyncSession):
        super().__init__(TagModel, session)

    def build_list_query(
        self,
        *,
        sort: SortKey = "name",
        order: Order = "asc",
    ):
        t = aliased(TagModel)

        stmt = (
            select(
                t.id.label("id"),
                t.name.label("name"),
            )
            .select_from(t)
        )

        column_map: dict[SortKey, Any] = {
            "name": t.name,
        }
        if sort in column_map:
            col = column_map[sort]
            stmt = stmt.order_by(col.desc() if order == "desc" else col.asc())
        return stmt
