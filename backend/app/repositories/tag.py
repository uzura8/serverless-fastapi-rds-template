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
        name: str | None = None,
    ):
        t = aliased(TagModel)
        q = select(t)

        # name 部分一致（あいまい検索）
        if name:
            q = q.where(t.name.contains(name, autoescape=True))

        sort = sort or "name"
        is_desc = (order == "desc")

        if sort == "name":
            name_col = t.name
            q = q.order_by(
                name_col.desc() if is_desc else name_col.asc(),
                t.id.desc() if is_desc else t.id.asc(),
            )

        elif sort == "id":
            q = q.order_by(t.id.desc() if is_desc else t.id.asc())

        elif sort == "planning_code_from":
            code_col = t.planning_code_from

            # order=asc : NOT NULL(=False) → NULL(=True) の順（指定あり優先）
            # order=desc: asc の並びを丸ごと逆順にしたいので、先頭キーも反転させる
            nulls_key = code_col.is_(None).desc(
            ) if is_desc else code_col.is_(None).asc()

            q = q.order_by(
                nulls_key,
                code_col.desc() if is_desc else code_col.asc(),
                t.id.desc() if is_desc else t.id.asc(),  # セカンド(タイブレーク)
            )

        return q
