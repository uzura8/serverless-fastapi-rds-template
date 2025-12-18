from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_session
from app.core.errors import NotFound
from app.schemas.done import DoneSchema
from app.repositories import DoneRepository


class UpdateDone:
    def __init__(
        self,
        session: AsyncSession = Depends(get_session),
        repo: DoneRepository = Depends(DoneRepository)
    ) -> None:
        self.session = session
        self.repo = repo

    async def execute(self, task_id: int) -> DoneSchema:
        return await self.repo.create_by_task_id(task_id)


class DeleteDone:
    def __init__(
        self,
        session: AsyncSession = Depends(get_session),
        repo: DoneRepository = Depends(DoneRepository)
    ) -> None:
        self.session = session
        self.repo = repo

    async def execute(self, task_id: int) -> None:
        # 事前に存在チェック（なければ 404）
        obj = await self.repo.get(task_id)
        if obj is None:
            raise NotFound("done", task_id)

        ok = await self.repo.delete_by_pk(task_id)  # Repo 側では commit しない
        if not ok:
            # get に通っていれば通常ここは通らないが保険で
            raise NotFound("done", task_id)

        await self.session.commit()
        return None
