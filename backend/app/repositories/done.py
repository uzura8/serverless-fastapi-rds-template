from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.exceptions import NotFound, AlreadyExists
from app.models import DoneModel
from .base import BaseRepository
from .task import TaskModel


class DoneRepository(BaseRepository[DoneModel]):
    def __init__(self, session: AsyncSession):
        super().__init__(DoneModel, session)

    async def create_by_task_id(self, task_id: int) -> DoneModel:
        """
        Create a Done record by task_id.
        """

        task = (
            await self.session.execute(
                select(TaskModel).filter_by(id=task_id)
            )
        ).scalar_one_or_none()
        if task is None:
            raise NotFound(f"Task(id={task_id}) not found")

        existing = (
            await self.session.execute(
                select(DoneModel).filter_by(id=task_id)
            )
        ).scalar_one_or_none()
        if existing is not None:
            raise AlreadyExists('done', task_id)

        done = DoneModel(id=task_id)
        self.session.add(done)
        await self.session.commit()
        await self.session.refresh(done)
        return done
