from typing import Generic, Type, TypeVar, Optional, Dict, Any, Literal, FrozenSet, Mapping
from sqlalchemy import inspect
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from sqlalchemy.future import select
from sqlalchemy.orm import (
    # DeclarativeMeta,
    selectinload,
    joinedload,
)
from app.exceptions import NotFound, AlreadyExists, DatabaseError
from app.db.base import Base


# Type variables for generic typing
ModelT = TypeVar("ModelT", bound=Base)
# ModelT = TypeVar("ModelT", bound=DeclarativeMeta)
SchemaT = TypeVar("SchemaType")


class BaseRepository(Generic[ModelT]):
    def __init__(self, model: Type[ModelT], session: AsyncSession):
        self.model = model
        self.session = session

        # Set column names from the model
        mapper = inspect(self.model)
        self._valid_fields: FrozenSet[str] = frozenset(
            attr.key for attr in mapper.mapper.column_attrs
        )

    def _filter_payload(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        モデルに定義されたカラムだけを抽出する。
        """
        return {k: v for k, v in data.items() if k in self._valid_fields}

    async def commit_and_refresh(self, instance: ModelT) -> ModelT:
        """
        1) トランザクションをコミット
        2) IntegrityError をエラ―コードで分岐してラップ
           - 1452 → NotFoundError（FK違反）
           - 1062 → AlreadyExistsError（UNIQUE違反）
           - それ以外 → DatabaseError
        3) コミット成功なら session.refresh → インスタンスを返す
        """
        # flush vs commit を切り替え
        action = self.session.flush if self.session.in_transaction() else self.session.commit
        try:
            await action()
        except IntegrityError as e:
            await self.session.rollback()
            orig = e.orig
            code = orig.args[0] if (
                hasattr(orig, "args") and orig.args) else None

            if code == 1452:
                raise NotFound(
                    f"Parent record not found ({orig!r})") from e
            elif code == 1062:
                raise AlreadyExists(f"Duplicate entry ({orig!r})") from e
            else:
                raise DatabaseError(
                    "Unexpected integrity error", original_exception=e) from e

        except Exception as e:
            await self.session.rollback()
            raise DatabaseError("Unexpected database error",
                                original_exception=e) from e

        await self.session.refresh(instance)
        return instance

    async def get(
        self,
        record_id: int,
        load_relations: list[str] = None
    ) -> Optional[ModelT]:
        """Get a record by its ID."""
        query = select(self.model).filter_by(id=record_id)
        if load_relations:
            for relation in load_relations:
                if '.' in relation:
                    # nested relation: e.g. "parent.child"
                    parts = relation.split('.')
                    current_model = self.model
                    option = None
                    for part in parts:
                        attr = getattr(current_model, part)
                        current_model = attr.property.mapper.class_
                        if option is None:
                            option = joinedload(attr)
                        else:
                            option = option.joinedload(attr)
                    query = query.options(option)
                else:
                    query = query.options(selectinload(
                        getattr(self.model, relation)))

        result = await self.session.execute(query)
        return result.unique().scalar_one_or_none()

    async def get_all(
        self,
        *,
        load_relations: list[str] = None,
        order_by: list[tuple[str, Literal["asc", "desc"]]] | None = None,
    ) -> list[ModelT]:
        """Get all records."""
        query = select(self.model)

        if order_by:
            for col_name, direction in order_by:
                if col_name not in self._valid_fields:
                    continue
                col = getattr(self.model, col_name)
                query = query.order_by(
                    col.desc() if direction.lower() == "desc" else col.asc()
                )

        if load_relations:
            for relation in load_relations:
                query = query.options(selectinload(
                    getattr(self.model, relation)))

        result = await self.session.execute(query)
        return result.scalars().all()

    async def create(
        self,
        schema_or_dict: SchemaT | dict[str, Any]
    ) -> ModelT:
        """
        schema.model_dump() で dict を取り出し、
        model のコンストラクタに展開する。
        """
        if isinstance(schema_or_dict, dict):
            data = schema_or_dict
        else:
            data = schema_or_dict.model_dump(exclude_unset=True)

        new_record = self.model(**data)
        self.session.add(new_record)
        return await self.commit_and_refresh(new_record)

    async def update(
        self,
        record_id: int,
        schema: SchemaT
    ) -> Optional[ModelT]:
        """Update a record."""
        query = await self.session.execute(
            select(self.model).filter_by(id=record_id)
        )
        record = query.scalar_one_or_none()
        if not record:
            return None

        update_data = schema.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(record, field, value)
        # for key, value in schema.dict(exclude_unset=True).items():
        #     setattr(record, key, value)
        return await self.commit_and_refresh(record)

    async def delete(self, record_id: int) -> bool:
        """Delete a record."""
        query = await self.session.execute(
            select(self.model).filter_by(id=record_id)
        )
        record = query.scalar_one_or_none()
        if not record:
            return False
        await self.session.delete(record)
        await self.session.commit()
        return True

    async def _safe_insert_new(self, payload: Mapping[str, Any]) -> ModelT | None:
        kwargs = self._filter_payload(payload)
        try:
            async with self.session.begin_nested():  # SAVEPOINT（局所ロールバック用）
                obj = self.model(**kwargs)
                self.session.add(obj)
                # PK/UNIQUE 競合があればここで IntegrityError
                await self.session.flush([obj])
            return obj
        except IntegrityError:
            return None

    async def get_one_for_update(self, *where) -> ModelT | None:
        res = await self.session.execute(
            select(self.model)
            .where(*where)
            .with_for_update()
        )
        return res.scalar_one_or_none()
