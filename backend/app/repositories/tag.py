# app/repositories/tag.py
from sqlalchemy import select, or_, func, literal
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased
from app.models import TagModel
from app.schemas.common.pagination import Order
from app.schemas.common.planning import PlanningCode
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
        planning_code: PlanningCode | None = None,
        planning_month_from: str | None = None,
        planning_month_to: str | None = None,
    ):
        t = aliased(TagModel)
        q = select(t)

        # name 部分一致（あいまい検索）
        if name:
            q = q.where(t.name.contains(name, autoescape=True))

        # ----------------------------
        # planningCode 指定時：期間内 or 期間未指定(from/to 両方NULL) を取得
        # planningMonthFrom/To は「併用不可」なので、ここでは無視しておく前提
        # ----------------------------
        if planning_code:
            t_start = func.coalesce(t.planning_code_from, literal("00000000"))
            t_end = func.coalesce(t.planning_code_to, literal("99999999"))
            q = q.where(t_start <= planning_code).where(t_end >= planning_code)

        else:
            if planning_month_from or planning_month_to:
                # 企画期間が指定されているタグのみ
                q = q.where(or_(
                    t.planning_code_from.is_not(None),
                    t.planning_code_to.is_not(None)
                ))

                # 月→企画回境界（8桁）
                m_from = str(planning_month_from) + "10"
                q_start = (m_from) if planning_month_from else "00000000"
                m_to = str(planning_month_to) + "50"
                q_end = (m_to) if planning_month_to else "99999999"

                # タグの期間（片方欠けても扱える）
                t_start = func.coalesce(
                    t.planning_code_from, literal("00000000"))
                t_end = func.coalesce(t.planning_code_to, literal("99999999"))

                # オーバーラップ判定
                q = q.where(t_start <= q_end).where(t_end >= q_start)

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

        elif sort == "planningCodeFrom":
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
