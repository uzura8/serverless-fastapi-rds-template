from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_session
from app.core.errors import NotFound
from app.schemas.task import TaskSchema
from app.repositories import TaskRepository


class ListTasks:
    def __init__(
        self,
        session: AsyncSession = Depends(get_session),
        repo: TaskRepository = Depends(TaskRepository),
    ) -> None:
        self.session = session
        self.repo = repo

    async def execute(self) -> list[TaskSchema]:
        return await self.repo.list_with_done()


class GetTask:
    def __init__(
        self,
        session: AsyncSession = Depends(get_session),
        repo: TaskRepository = Depends(TaskRepository),
    ) -> None:
        self.session = session
        self.repo = repo

    async def execute(self, task_id: int) -> TaskSchema:
        task = await self.repo.get_with_done(task_id)
        if task is None:
            raise NotFound("Task not found")
        return task


class CreateTask:
    def __init__(
        self,
        session: AsyncSession = Depends(get_session),
        repo: TaskRepository = Depends(TaskRepository),
    ) -> None:
        self.session = session
        self.repo = repo

    async def execute(self, data: TaskSchema) -> TaskSchema:
        obj = await self.repo.create(data)   # ← ここではまだ未コミット
        await self.session.commit()          # ← ここでコミット
        # サーバー側デフォルト（created_at=NOW(6) 等）も即返したい時だけ:
        await self.session.refresh(obj)      # ← 必要なときだけ
        return obj


class UpdateTask:
    def __init__(
        self,
        session: AsyncSession = Depends(get_session),
        repo: TaskRepository = Depends(TaskRepository),
    ) -> None:
        self.session = session
        self.repo = repo

    async def execute(self, task_id: int, data: TaskSchema) -> TaskSchema:
        # Repo.update は存在しないと None を返す実装
        obj = await self.repo.update(task_id, data)
        if obj is None:
            raise NotFound("Task not found")
        await self.session.commit()
        # 更新で DB 側が埋める列があるなら refresh（不要なら外してOK）
        await self.session.refresh(obj)
        return obj


class DeleteTask:
    def __init__(
        self,
        session: AsyncSession = Depends(get_session),
        repo: TaskRepository = Depends(TaskRepository),
    ) -> None:
        self.session = session
        self.repo = repo

    async def execute(self, task_id: int) -> None:
        # Repo.delete は boolean を返す（commit しない）
        ok = await self.repo.delete_by_pk(task_id)
        if not ok:
            raise NotFound("Task not found")
        await self.session.commit()
        return None
