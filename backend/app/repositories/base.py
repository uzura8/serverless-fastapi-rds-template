from typing import (
    Any,
    Collection,
    FrozenSet,
    Generic,
    Literal,
    Mapping,
    Optional,
    Sequence,
    Type,
    TypeVar,
    Iterable,
)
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
    def __init__(
        self,
        model: Type[ModelT],
        session: AsyncSession,
        *,
        computed_fields: Iterable[str] = ()
    ):
        self.model = model
        self.session = session

        # Set column names from the model
        mapper = inspect(self.model)
        self._valid_fields: FrozenSet[str] = frozenset(
            attr.key for attr in mapper.mapper.column_attrs
        )
        self._computed_fields: FrozenSet[str] = frozenset(computed_fields)

    def _filter_payload(self, payload: Mapping[str, Any]) -> dict[str, Any]:
        """
        ペイロードから model の有効カラムのみを抽出。
        計算カラムは除外。
        """
        return {
            k: v for k, v in payload.items()
            if k in self._valid_fields and k not in self._computed_fields  # Exclude computed fields
        }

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

    def _build_load_options(self, load_relations: list[str] | None):
        if not load_relations:
            return ()
        opts = []
        for relation in load_relations:
            if "." in relation:
                parts = relation.split(".")
                current_model = self.model
                opt = None
                for part in parts:
                    attr = getattr(current_model, part)
                    current_model = attr.property.mapper.class_
                    opt = joinedload(
                        attr) if opt is None else opt.joinedload(attr)
                opts.append(opt)
            else:
                opts.append(selectinload(getattr(self.model, relation)))
        return tuple(opts)

    async def get_by_pk(self, pk, load_relations: list[str] | None = None) -> Optional[ModelT]:
        """
        主キーで1件取得。単一PKは値そのまま、複合PKは dict で指定:
        repo.get({"tenant_id": 1, "id": 10})
        """
        mapper = inspect(self.model)
        pk_cols = mapper.primary_key

        if len(pk_cols) == 1 and not isinstance(pk, dict):
            where = (pk_cols[0] == pk,)
        elif isinstance(pk, dict):
            where = tuple(getattr(self.model, k) == v for k, v in pk.items())
        else:
            raise ValueError("Composite PK は dict で渡して")

        stmt = select(self.model).where(*where).limit(1).options(
            *self._build_load_options(load_relations)
        )
        return await self.session.scalar(stmt)

    async def find_one_by(
        self,
        *where,  # 例: Model.col1 == x, Model.col2 == y
        load_relations: list[str] | None = None,
    ) -> Optional[ModelT]:
        stmt = (
            select(self.model)
            .where(*where)
            .limit(1)
            .options(*self._build_load_options(load_relations))
        )
        return await self.session.scalar(stmt)

    async def get_by_unique(self, **kwargs) -> Optional[ModelT]:
        """
        ユニーク制約/インデックスを前提に、filter_by(**kwargs) で1件取得。
        例: repo.get_by_unique(planning_code="20250101", item_code="00001234")
        """
        stmt = select(self.model).filter_by(**kwargs).limit(1)
        return await self.session.scalar(stmt)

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

    async def _create_new(
        self,
        payload: dict[str, Any],
        *,
        flush_on_create: bool,
    ) -> ModelT:
        obj = self.model(**payload)  # type: ignore[call-arg]
        self.session.add(obj)
        if flush_on_create:
            await self.session.flush([obj])
        return obj

    def _apply_diff_update(
        self,
        obj: ModelT,
        payload: dict[str, Any],
        *,
        skip_update_cols: Sequence[str] | None,
        allow_conditional_update: bool,
        conditional_update_cols: Collection[str] | None,
    ) -> ModelT:
        skip = set(skip_update_cols or ())
        cond = set(conditional_update_cols or ())

        for k, v in payload.items():
            if k in skip:
                continue
            if k in cond and not allow_conditional_update:
                continue
            if v is None:
                continue
            if getattr(obj, k, None) != v:
                setattr(obj, k, v)
        return obj

    async def upsert_serial(
        self,
        data: Mapping[str, Any],
        *,
        pk_field: str = "id",
        skip_update_cols: Sequence[str] | None = None,
        allow_conditional_update: bool = False,
        conditional_update_cols: Collection[str] | None = None,
        flush_on_create: bool = False,
        lock_existing: bool = False,
    ) -> ModelT:
        """
        直列前提のシンプル UPSERT（主キーで探索）。
        - flush/commit は呼び出し側に任せる
        - None 値は既存上書きしない（意図しない値潰しを防止）
        - conditional_update_cols は allow_conditional_update=True のときのみ更新対象に含める
        - lock_existing=True の場合、既存行が見つかったときに PK 等価条件で FOR UPDATE を取得する
        （存在しない場合のギャップロックを避けるため、存在チェックとは分けて発行）
        """
        payload = self._filter_payload(data)
        pk_value = payload.get(pk_field)
        obj = await self.session.get(self.model, pk_value) if pk_value is not None else None

        # 新規の場合
        if obj is None:
            return await self._create_new(payload, flush_on_create=flush_on_create)

        # 既存 → 必要なら行ロック（PK等価条件で）
        if lock_existing:
            pk_col = getattr(self.model, pk_field)
            await self.session.execute(
                select(pk_col)
                .where(pk_col == pk_value)
                .with_for_update()            # MySQL: SELECT ... FOR UPDATE
            )

        # 既存 → 差分更新
        return self._apply_diff_update(
            obj,
            payload,
            skip_update_cols=skip_update_cols,
            allow_conditional_update=allow_conditional_update,
            conditional_update_cols=conditional_update_cols,
        )

    async def upsert_by_unique_serial(
        self,
        data: Mapping[str, Any],
        *,
        unique_keys: Sequence[str],
        skip_update_cols: Sequence[str] | None = None,
        allow_conditional_update: bool = False,
        conditional_update_cols: Collection[str] | None = None,
        flush_on_create: bool = False,
        lock_existing: bool = False,
    ) -> ModelT:
        """
        直列前提のシンプル UPSERT（任意のユニークキーで探索）。
        - unique_keys の各キーは data に含まれている必要がある
        - flush/commit は呼び出し側に任せる
        - None 値は上書きしない
        - lock_existing=True の場合、既存行が見つかったときに PK 等価条件で FOR UPDATE を取得する
        （存在しない場合のギャップロックを避けるため、存在チェックとは分けて発行）
        """
        # ① unique_keys がモデルに実在するカラムかチェック（バグ検知用）
        invalid_keys = [k for k in unique_keys if k not in self._valid_fields]
        if invalid_keys:
            raise ValueError(
                f"{self.model.__name__} に存在しないカラムが unique_keys に含まれています: {invalid_keys}"
            )

        payload = self._filter_payload(data)

        # unique_keys の値が揃っているかチェック
        missing = [k for k in unique_keys if k not in payload]
        if missing:
            raise ValueError(f"unique_keys の値が不足しています: {missing}")

        # where を構築
        wheres: list[Any] = []
        for k in unique_keys:
            col = getattr(self.model, k, None)
            if col is None:
                raise ValueError(f"{self.model.__name__} にカラム {k} がありません")
            wheres.append(col == payload[k])

        res = await self.session.execute(select(self.model).where(*wheres))
        obj = res.scalar_one_or_none()

        # 新規の場合
        if obj is None:
            return await self._create_new(payload, flush_on_create=flush_on_create)

        # 既存 → 必要なら行ロック（PK 等価条件で）
        if lock_existing:
            pk_cols = inspect(self.model).primary_key
            if pk_cols:
                pk_wheres = [col == getattr(obj, col.key) for col in pk_cols]
                # PK だけを FOR UPDATE（軽量＆確実）
                await self.session.execute(
                    select(*pk_cols).where(*pk_wheres).with_for_update()
                )
                # 最新値で判定・更新したいなら必要に応じて再読込：
                # await self.session.refresh(obj)
            else:
                # 念のためのフォールバック（PK情報が取れないモデル）
                await self.session.execute(
                    select(self.model).where(*wheres).with_for_update()
                )

        # 既存 → 差分更新
        return self._apply_diff_update(
            obj,
            payload,
            skip_update_cols=skip_update_cols,
            allow_conditional_update=allow_conditional_update,
            conditional_update_cols=conditional_update_cols,
        )
