from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.errors import NotFound, AlreadyExists
from app.models import DoneModel
from .base import BaseRepository
from .task import TaskModel


class DoneRepository(BaseRepository[DoneModel]):
    def __init__(self, session: AsyncSession):
        super().__init__(DoneModel, session)

    async def create_by_task_id(self, task_id: int) -> DoneModel:
        """
        Create a Done record by task_id.

        1:1 の Done を Task に対して作成する。
        - Task が存在しなければ 404 相当（NotFound）
        - Done の重複は commit 時の一意制約エラーに委ねる（集中ハンドリング）
        - ここでは commit/refresh しない（UseCase 側で行う）
        """
        # 事前に親の存在チェック（FK違反を人間可読にする）
        if await self.session.get(TaskModel, task_id) is None:
            raise NotFound("task", task_id)

        # create_only: identify=None で「常に insert 試行」
        res = await self.save(
            {"id": task_id},
            identify=None,             # create_only なので不要
            mode="create_only",        # 既存なら後続 commit で重複エラー
            null_policy="overwrite",   # デフォルト値はDB側に任せる
            flush_on_create=False,     # UseCase 側で commit/refresh するので不要
        )
        return res.obj
