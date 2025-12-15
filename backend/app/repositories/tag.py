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
        sort: SortKey | None = None,
        order: Order = "asc",
    ):
        t = aliased(TagModel)

        q = select(t)

        sort = sort or "name"

        sort_map = {
            "name": t.name,
            "id": t.id,
        }
        col = sort_map[sort]

        is_desc = (order == "desc")

        # 同名タグがある場合でも順序がブレないように, id をセカンドソートに指定する
        if sort == "name":
            q = q.order_by(col.desc() if is_desc else col.asc(),
                           t.id.desc() if is_desc else t.id.asc())
        else:  # sort == "id"
            q = q.order_by(col.desc() if is_desc else col.asc())

        return q
