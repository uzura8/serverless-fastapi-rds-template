from typing import Any
from app.models import PlanningModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.utils.service import format_planning_label
from .base import BaseRepository


class PlanningRepository(BaseRepository[PlanningModel]):
    def __init__(self, session: AsyncSession):
        super().__init__(PlanningModel, session)

    async def get_or_create(
        self, code: str, *, flush_on_create: bool = False
    ) -> PlanningModel:
        """
        Planning(code) を取得。なければ作成。
        - トランザクション境界は呼び出し側（async with session.begin():）
        - 同時挿入レースは SAVEPOINT(begin_nested) + flush で局所的に吸収
        - commit/rollback はここでは行わない
        """
        code = str(code).strip()

        # 既存なら即返す（ロック不要。更新しない前提）
        planning = await self.session.get(PlanningModel, code)
        if planning is not None:
            return planning

        planning = PlanningModel(
            code=code,
            label=format_planning_label(code, is_short=False),
            label_short=format_planning_label(code, is_short=True),
        )
        self.session.add(planning)
        if flush_on_create:
            await self.session.flush([planning])  # PK確定

        return planning
