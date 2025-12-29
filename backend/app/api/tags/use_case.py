# app/api/tags/use_case.py
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi_pagination.bases import AbstractPage, AbstractParams
from fastapi_pagination.ext.sqlalchemy import apaginate
from app.core.errors import NotFound, AlreadyExists, UnprocessableEntity
from app.repositories import TagRepository
from app.models import TagModel
from app.schemas.tag import SortKey, TagCreateSchema, TagUpdateSchema
from app.schemas.common.pagination import Order
from app.schemas.common.planning import PlanningCode


class ListTags:
    def __init__(
        self,
        session: AsyncSession,
        repo: TagRepository,
    ) -> None:
        self.session = session
        self.repo = repo

    async def execute(
        self,
        *,
        params: AbstractParams,
        sort: SortKey | None = None,
        order: Order = "asc",
        name: str | None = None,
        planning_code: PlanningCode | None = None,
        planning_month_from: str | None = None,
        planning_month_to: str | None = None,
        with_detail: bool = False,
    ):
        q = self.repo.build_list_query(
            sort=sort,
            order=order,
            name=name,
            planning_code=planning_code,
            planning_month_from=planning_month_from,
            planning_month_to=planning_month_to,
            with_detail=with_detail,
        )
        return await apaginate(self.session, q, params=params)


class GetTag:
    def __init__(
        self,
        session: AsyncSession,
        repo: TagRepository,
    ) -> None:
        self.session = session
        self.repo = repo

    async def execute(
        self,
        tag_id: int,
        planning_code: PlanningCode | None = None,
    ) -> TagModel:
        obj = await self.repo.get_one_by_pk(tag_id)
        if obj is None:
            raise NotFound("Tag not found")

        if planning_code:
            # 期間未指定（from/to 両方 None）なら OK
            if obj.planning_code_from is None and obj.planning_code_to is None:
                return obj

            start = obj.planning_code_from or "00000000"
            end = obj.planning_code_to or "99999999"
            if not (start <= planning_code <= end):
                raise UnprocessableEntity(
                    "Tag is not available for the specified planningCode",
                    details={
                        "tagId": tag_id,
                        "planningCode": planning_code,
                        "planningCodeFrom": obj.planning_code_from,
                        "planningCodeTo": obj.planning_code_to,
                    },
                )

        return obj


class CreateTag:
    def __init__(
        self,
        session: AsyncSession,
        repo: TagRepository,
    ) -> None:
        self.session = session
        self.repo = repo

    async def execute(self, data: TagCreateSchema) -> TagModel:
        existing = await self.repo.get_one_by_unique(name=data.name)
        if existing:
            raise AlreadyExists("Tag already exists")

        obj = await self.repo.create(data)   # ← ここではまだ未コミット
        await self.session.commit()          # ← ここでコミット
        await self.session.refresh(obj)      # ← 必要なときだけ
        return obj


class UpdateTag:
    def __init__(
        self,
        session: AsyncSession,
        repo: TagRepository,
    ) -> None:
        self.session = session
        self.repo = repo

    async def execute(self, tag_id: int, data: TagUpdateSchema) -> TagModel:
        # Repo.update は存在しないと None を返す実装
        obj = await self.repo.update(tag_id, data)
        if obj is None:
            raise NotFound("Tag not found")
        await self.session.commit()          # ← ここでコミット
        await self.session.refresh(obj)      # ← 必要なときだけ
        return obj


class DeleteTag:
    def __init__(
        self,
        session: AsyncSession,
        repo: TagRepository,
    ) -> None:
        self.session = session
        self.repo = repo

    async def execute(self, tag_id: int) -> None:
        deleted = await self.repo.delete_by_pk(tag_id)
        if not deleted:
            raise NotFound("Tag not found")

        await self.session.commit()
