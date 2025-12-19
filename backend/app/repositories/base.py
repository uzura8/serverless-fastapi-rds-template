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
    TypeAlias,
    Iterable,
    Union,
)
from dataclasses import dataclass
from sqlalchemy import inspect, tuple_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import (
    selectinload,
    joinedload,
)
from sqlalchemy.orm.attributes import InstrumentedAttribute
from app.core.errors import ConstraintViolation
from app.db.base import Base


# Type variables for generic typing
ModelT = TypeVar("ModelT", bound=Base)
SchemaT = TypeVar("SchemaType")
PkIdent: TypeAlias = Any | tuple[Any, ...] | dict[str, Any]


@dataclass(frozen=True)
class SaveResult(Generic[ModelT]):
    obj: Optional[ModelT]           # update_only で未ヒット時は None
    created: bool                   # 作成したら True
    updated_fields: FrozenSet[str]  # 更新した列（作成時は空でOK）


class BaseRepository(Generic[ModelT]):
    def __init__(
        self,
        model: Type[ModelT],
        session: AsyncSession,
        *,
        computed_fields: Iterable[str] = ()  # 読み取り専用のカラム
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

    def _validate_pk_ident(self, ident: PkIdent) -> None:
        mapper = inspect(self.model)
        pk_cols = mapper.primary_key
        pk_keys = [c.key for c in pk_cols]

        # 単一PK
        if len(pk_cols) == 1:
            if isinstance(ident, tuple):
                raise ValueError(
                    "Single PK should be specified as scalar or dict")
            if isinstance(ident, dict):
                # {"id": 1} みたいな形を許可
                if set(ident.keys()) != {pk_keys[0]}:
                    msg = f"When specifying single PK as dict, use key '{pk_keys[0]}'"
                    raise ValueError(msg)
            return

        # 複合PK
        if isinstance(ident, dict):
            expected = set(pk_keys)
            given = set(ident.keys())
            missing = expected - given
            extra = given - expected
            if missing:
                raise ValueError(f"PK dict missing keys: {sorted(missing)}")
            if extra:
                raise ValueError(f"PK dict has unknown keys: {sorted(extra)}")
            return

        if isinstance(ident, tuple):
            if len(ident) != len(pk_cols):
                raise ValueError(
                    f"Composite PK tuple length mismatch: expected={len(pk_cols)}")
            return

        raise ValueError("Composite PK must be passed as tuple or dict")

    async def get_one_by_pk(
        self,
        ident: PkIdent,
        load_relations: list[str] | None = None
    ) -> Optional[ModelT]:
        """
        主キーで1件取得（session.get の指定方式に準拠）
        - 単一PK: scalar（例: 123）または dict（例: {"id": 123}）
        - 複合PK: tuple（PK定義順）または dict（推奨）
        """
        self._validate_pk_ident(ident)

        options = self._build_load_options(load_relations)
        # options を効かせたい時は refresh させる
        populate_existing = bool(load_relations)
        return await self.session.get(
            self.model,
            ident,
            options=options,
            populate_existing=populate_existing,
        )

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

    async def get_one_by_unique(self, **kwargs) -> Optional[ModelT]:
        """
        ユニーク制約/インデックスを前提に、filter_by(**kwargs) で1件取得。
        例: repo.get_one_by_unique(planning_code="20250101", item_code="00001234")
        """
        stmt = select(self.model).filter_by(**kwargs).limit(1)
        return await self.session.scalar(stmt)

    async def get_all(
        self,
        *,
        load_relations: list[str] = None,
        order_by: list[tuple[str, Literal["asc", "desc"]]] | None = None,
        limit: Optional[int] = None,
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

        if limit is not None:
            query = query.limit(limit)

        result = await self.session.execute(query)
        return result.scalars().all()

    def _col(self, key: str | InstrumentedAttribute) -> InstrumentedAttribute:
        """
        モデルのカラム指定を「SQLAlchemyの属性（InstrumentedAttribute）」に正規化する内部ヘルパ。

        BaseRepository の汎用メソッド（get_in_values / get_existing_values など）では、
        呼び出し側が以下どちらの形式でカラムを指定できるようにしたい。

        - 文字列: "code", "id", "tag_id" など（self.model の属性名）
        - 属性:   ItemModel.code, TagModel.id のような InstrumentedAttribute

        Returns
        -------
        InstrumentedAttribute
            self.model のカラム属性（SQLAlchemyの式構築に使用できるもの）。
        """
        return getattr(self.model, key) if isinstance(key, str) else key

    async def get_by_in_values(
        self,
        key: str | InstrumentedAttribute,
        values: Sequence[Any],
        # *,
        # load_relations: list[str] | None = None,
    ) -> list[ModelT]:
        """
        任意カラム key に対して IN(values) でまとめて取得し、モデルのリストを返す
        - key は "code" のような文字列 or Model.code のような属性
        """
        if not values:
            return []

        col = self._col(key)
        stmt = select(self.model).where(col.in_(values))
        # load_relations を使うならここで options を付与（既存実装に合わせて）
        # stmt = stmt.options(*self._build_load_options(load_relations))
        rows = await self.session.execute(stmt)
        # rows.all() → [Row(ItemModel(...)), Row(ItemModel(...))]
        # rows.scalars().all() → [ItemModel(...), ItemModel(...)]
        # list() →念の為
        return list(rows.scalars().all())

    async def get_existing_values(
        self,
        key: str | InstrumentedAttribute,
        values: Sequence[Any],
    ) -> set[Any]:
        """
        任意カラム key に対して IN(values) で「存在する値だけ」を返す（distinct）。
        存在チェック用途（missing算出）に向く。
        """
        if not values:
            return set()

        col = self._col(key)
        stmt = select(col).where(col.in_(values)).distinct()
        rows = await self.session.execute(stmt)
        return set(rows.scalars().all())

    async def get_by_pks(
        self,
        pks: Sequence[Any],
        *,
        load_relations: list[str] | None = None,
    ) -> list[ModelT]:
        """
        主キーでまとめて取得する。
        - 単一PK: pks = [1,2,3] のように値列
        - 複合PK: pks = [{"tag_id":1,"item_code":"01234567"}, ...] のように dict 列
        """
        if not pks:
            return []

        mapper = inspect(self.model)
        pk_cols = mapper.primary_key

        if len(pk_cols) == 1:
            col = pk_cols[0]
            stmt = select(self.model).where(col.in_(pks))
        else:
            if not all(isinstance(x, dict) for x in pks):
                raise ValueError("Composite PK は dict の list で渡して")
            cols = pk_cols
            # pks(dict) -> tuple list (col順に並べる)
            tuples = [tuple(pk[c.name] for c in cols) for pk in pks]
            stmt = select(self.model).where(tuple_(*cols).in_(tuples))

        # stmt = stmt.options(*self._build_load_options(load_relations))
        rows = await self.session.execute(stmt)
        return list(rows.scalars().all())

    async def create(
        self,
        schema_or_dict: SchemaT | dict[str, Any],
    ) -> ModelT:
        """
        - Pydantic v2 モデル or dict を受け取り
        - モデルに存在するカラムだけを抽出して
        - 1件 INSERT（flush まで）して返す

        commit は呼び出し側（ユースケース層など）で行う。
        """
        # Pydantic v2 or dict を共通の dict に揃える
        if isinstance(schema_or_dict, dict):
            raw_data: Mapping[str, Any] = schema_or_dict
        else:
            raw_data = schema_or_dict.model_dump(exclude_unset=True)

        # model に存在するカラムだけ＆computed_fields を除外
        payload = self._filter_payload(raw_data)

        # 実際の INSERT は _create_new に任せる
        obj = await self._create_new(payload, flush_on_create=True)
        return obj

    async def update(
        self,
        record_id: int,
        schema: SchemaT,
    ) -> Optional[ModelT]:
        """
        既存の「id で更新」APIと同じ。
        - 見つからなければ None を返す
        - 見つかれば差分のみ更新（None も上書き）して Model を返す
        """
        # Pydantic v2 モデル → dict 化
        payload = schema.model_dump(exclude_unset=True)
        payload["id"] = record_id  # identify 用に id を埋める

        try:
            res = await self.save(
                payload,
                identify="id",          # id カラムで特定
                if_not_exists="error",  # 見つからない場合は LookupError を投げさせる
                if_exists="update_all",  # 全カラム対象で差分更新
                update_cols=None,       # update_all のときは None でOK
                null_policy="apply",    # None も上書き（従来仕様と合わせる）
                lock_existing=True,     # 同一行の同時更新に強くする
            )
        except LookupError:
            # save 内で「レコード見つからない」扱いになった場合
            return None

        return res.obj

    async def delete_by_pk(self, ident: PkIdent) -> bool:
        """
        指定した識別子で 1件削除する。

        - commit は呼び出し側（use_case / サービス層 / UoW）で行う想定（ここでは行わない）
        - 見つからなければ False、削除対象が見つかって削除予約できたら True を返す

        Args:
            ident:
                SQLAlchemy の `Session.get()` に渡す識別子。
                - 単一PKの場合: int など（例: 123）
                - 複合PKの場合: tuple または dict（モデルのPK定義に依存）
                  例: (item_code, tag_id) / {"item_code": "...", "tag_id": ...}
        """
        obj = await self.session.get(self.model, ident)
        if obj is None:
            return False
        await self.session.delete(obj)
        return True

    async def delete_by_unique(self, **kwargs: Any) -> bool:
        """
        ユニーク制約/ユニークindex前提で、filter_by(**kwargs) に一致する 1件を削除する。

        - 見つからなければ False
        - 2件以上ヒットしたら「ユニーク前提が崩れてる」ので例外（安全側）
        - commit は呼び出し側（UoW方針）

        例:
          await repo.delete_by_unique(tag_id=1, item_code="01234567")
        """
        stmt = select(self.model).filter_by(**kwargs).limit(2)
        objs = (await self.session.execute(stmt)).scalars().all()

        if not objs:
            return False
        if len(objs) > 1:
            raise ConstraintViolation(
                "Multiple rows matched for unique delete",
                details={"filters": kwargs},
            )

        await self.session.delete(objs[0])
        return True

    async def _create_new(
        self,
        payload: Mapping[str, Any],
        *,
        flush_on_create: bool
    ) -> ModelT:
        obj = self.model(**payload)  # type: ignore[arg-type]
        self.session.add(obj)
        if flush_on_create:
            await self.session.flush()
        return obj

    def _apply_diff_update(
        self,
        obj: ModelT,
        payload: Mapping[str, Any],
        *,
        update_cols: Optional[Collection[str]],
        null_policy: str,  # "ignore" | "apply"
    ) -> frozenset[str]:
        """
        update_cols=None のときは payload の全キーを対象。
        null_policy="ignore" のとき None は上書きしない。
        戻り値は実際に更新したカラム名セット。
        """
        allowed = set(update_cols) if update_cols is not None else set(
            payload.keys())
        changed: set[str] = set()

        for k, v in payload.items():
            if k not in allowed:
                continue
            if null_policy == "ignore" and v is None:
                continue
            if getattr(obj, k, None) != v:
                setattr(obj, k, v)
                changed.add(k)
        return frozenset(changed)

    async def _find_existing(
        self, payload: Mapping[str, Any], identify: Union[str, Sequence[str]]
    ) -> Optional[ModelT]:
        if isinstance(identify, str):
            # PK で取得（値が無ければ存在しない扱い）
            pk_value = payload.get(identify)
            if pk_value is None:
                return None
            return await self.session.get(self.model, pk_value)
        else:
            # ユニーク複合キー
            wheres = []
            for k in identify:
                if k not in payload:
                    return None
                wheres.append(getattr(self.model, k) == payload[k])
            res = await self.session.execute(select(self.model).where(*wheres))
            return res.scalar_one_or_none()

    async def save(
        self,
        data: Mapping[str, Any],
        *,
        identify: Union[str, Sequence[str]] = "id",
        if_not_exists: str = "create",   # "create" | "ignore" | "error"
        if_exists: str = "update_all",   # "update_all" | "update_only" | "ignore"
        update_cols: Optional[Collection[str]] = None,  # "update_only" 時の更新対象列
        null_policy: str = "ignore",     # "ignore" | "apply"
        flush_on_create: bool = False,   # 新規作成時に flush するか
        lock_existing: bool = False,     # 更新のための行ロックを行うか
    ) -> SaveResult[ModelT]:
        """
        読みやすい作成/更新ポリシーを1本化。
        - data: 作成/更新データの dict
        - identify: "id" or ["planning_code","item_code"] など
        - if_not_exists: 既存が無いときの動作
        - if_exists:     既存があるときの動作
        - update_cols:   update_only のときに更新対象とする列
        - null_policy:   None の扱い（ignore=上書きしない / apply=上書きする）
        """
        payload = self._filter_payload(data)
        obj = await self._find_existing(payload, identify)

        # --- 作成 or 既存なしの扱い ---
        if obj is None:
            if if_not_exists == "create":
                new_obj = await self._create_new(payload, flush_on_create=flush_on_create)
                return SaveResult(new_obj, created=True, updated_fields=frozenset())
            elif if_not_exists == "ignore":
                # 何もせず、仮に未作成の空オブジェクトを返すのは混乱するので error 相当
                raise LookupError(
                    "record not found (ignore on create): identify keys not found in DB")
            else:  # "error"
                raise LookupError("record not found (error on create)")

        # --- 既存がある場合 ---
        if lock_existing:
            pk_cols = inspect(self.model).primary_key
            if pk_cols:
                await self.session.execute(
                    select(*pk_cols)
                    .where(*[col == getattr(obj, col.key) for col in pk_cols])
                    .with_for_update()
                )

        if if_exists == "ignore":
            return SaveResult(obj, created=False, updated_fields=frozenset())

        if if_exists == "update_all":
            updated = self._apply_diff_update(
                obj, payload, update_cols=None, null_policy=null_policy)
            return SaveResult(obj, created=False, updated_fields=updated)

        if if_exists == "update_only":
            if not update_cols:
                # update_only の場合、None / [] / set() どれも NG にする
                msg = "Required to specify update_cols when if_exists='update_only'"
                raise ValueError(msg)
            updated = self._apply_diff_update(
                obj, payload, update_cols=update_cols, null_policy=null_policy)
            return SaveResult(obj, created=False, updated_fields=updated)

        raise ValueError(f"invalid if_exists: {if_exists}")
