from typing import Any
from app.models import PlanningModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.utils.service import format_planning_label
from .base import BaseRepository


class PlanningRepository(BaseRepository[PlanningModel]):
    def __init__(self, session: AsyncSession):
        super().__init__(PlanningModel, session)

    async def get_or_create(self, code: str) -> PlanningModel:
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

        # 作成用ペイロードを構築
        payload: dict[str, Any] = {
            "code": code,
            "label": format_planning_label(code, is_short=False),
            "label_short": format_planning_label(code, is_short=True),
        }

        # 新規挿入を試す（_safe_insert_new は SAVEPOINT + flush で競合吸収）
        planning = await self._safe_insert_new(payload)
        if planning is not None:
            return planning

        # 先に誰かが挿入したケース：取り直して返す
        planning = await self.session.get(PlanningModel, code)
        if planning is None:
            # 理論上ほぼ起きないが、念のため
            raise RuntimeError(
                "race insert failed unexpectedly (planning not found after conflict)")
        return planning
