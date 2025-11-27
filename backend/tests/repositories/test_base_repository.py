import pytest
from typing import TypeVar
from unittest.mock import AsyncMock, Mock
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import declarative_base
from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories.base import BaseRepository
from app.models.item import ItemModel


def make_session(*, get_return=None, execute_return=None) -> AsyncSession:
    """
    BaseRepository 単体テスト用の簡易 AsyncSession モック。
    """
    session = Mock(spec=AsyncSession)

    session.get = AsyncMock(return_value=get_return)
    session.execute = AsyncMock(return_value=execute_return)
    session.add = Mock()
    session.flush = AsyncMock()

    return session


ModelT = TypeVar("ModelT")

Base = declarative_base()


class DummyModel(Base):
    __tablename__ = "dummy"

    id = Column(Integer, primary_key=True)
    name = Column(String(50))
    age = Column(Integer)
    note = Column(String(100))


@pytest.fixture
def repo() -> BaseRepository[DummyModel]:
    # session はこのテストでは使わないのでダミーで OK
    return BaseRepository(DummyModel, session=None)


# =========================
# _apply_diff_update のテスト
# =========================

def test_apply_diff_update_update_all_fields_when_update_cols_is_none(repo: BaseRepository[DummyModel]):
    """
    update_cols=None のとき、payload に含まれる全てのカラムが更新対象となり、
    実際に値が変わったカラム名が updated_fields に含まれることを検証する。
    """
    obj = DummyModel(name="old", age=10)

    payload = {"name": "new", "age": 20}
    changed = repo._apply_diff_update(
        obj,
        payload,
        update_cols=None,
        null_policy="ignore",
    )

    assert obj.name == "new"
    assert obj.age == 20
    assert changed == frozenset({"name", "age"})


def test_apply_diff_update_does_not_mark_unchanged_fields(repo: BaseRepository[DummyModel]):
    """
    既存値と同じ値が payload に指定された場合、そのカラムはオブジェクトの値も変わらず、
    updated_fields にも含まれないことを検証する。
    """
    obj = DummyModel(name="same", age=10)

    payload = {"name": "same", "age": 20}
    changed = repo._apply_diff_update(
        obj,
        payload,
        update_cols=None,
        null_policy="ignore",
    )

    assert obj.name == "same"
    assert obj.age == 20
    assert changed == frozenset({"age"})


def test_apply_diff_update_respects_update_cols_subset(repo: BaseRepository[DummyModel]):
    """
    update_cols に指定されたカラムだけが更新対象となり、指定外のカラムは payload に値があっても変更されず、
    updated_fields にも含まれないことを検証する。
    """
    obj = DummyModel(name="old", age=10, note="keep")

    payload = {"name": "new", "age": 20, "note": "changed"}
    changed = repo._apply_diff_update(
        obj,
        payload,
        update_cols={"name", "note"},
        null_policy="ignore",
    )

    assert obj.name == "new"
    assert obj.note == "changed"
    # age は更新されない
    assert obj.age == 10
    assert changed == frozenset({"name", "note"})


def test_apply_diff_update_with_empty_update_cols_updates_nothing(repo: BaseRepository[DummyModel]):
    """
    update_cols が空集合の場合は、payload にどのカラムが含まれていても一切更新を行わず、
    updated_fields が空になることを検証する。
    """
    obj = DummyModel(name="old")

    payload = {"name": "new"}
    changed = repo._apply_diff_update(
        obj,
        payload,
        update_cols=set(),  # 空集合 → 何も更新しない仕様
        null_policy="ignore",
    )

    assert obj.name == "old"
    assert changed == frozenset()


def test_apply_diff_update_null_policy_ignore_does_not_overwrite_with_none(repo: BaseRepository[DummyModel]):
    """
    null_policy='ignore' の場合、payload に None が指定されたカラムは既存値を上書きせず、
    updated_fields にも含まれないことを検証する。
    """
    obj = DummyModel(name="old", note="keep")

    payload = {"name": None, "note": None}
    changed = repo._apply_diff_update(
        obj,
        payload,
        update_cols=None,
        null_policy="ignore",
    )

    # None は無視される
    assert obj.name == "old"
    assert obj.note == "keep"
    assert changed == frozenset()


def test_apply_diff_update_null_policy_apply_overwrites_with_none(repo: BaseRepository[DummyModel]):
    """
    null_policy='apply' の場合、payload に None が指定されたカラムは既存値を None で上書きし、
    そのカラム名が updated_fields に含まれることを検証する。
    """
    obj = DummyModel(name="old", note="keep")

    payload = {"name": None, "note": None}
    changed = repo._apply_diff_update(
        obj,
        payload,
        update_cols=None,
        null_policy="apply",
    )

    assert obj.name is None
    assert obj.note is None
    assert changed == frozenset({"name", "note"})


def test_apply_diff_update_null_policy_apply_does_not_mark_same_none_as_changed(repo: BaseRepository[DummyModel]):
    """
    null_policy='apply' でも、既存値がすでに None のカラムに payload で None を再指定した場合は値が変わらず、
    updated_fields にも含まれないことを検証する。
    """
    obj = DummyModel(note=None)

    payload = {"note": None}
    changed = repo._apply_diff_update(
        obj,
        payload,
        update_cols=None,
        null_policy="apply",
    )

    assert obj.note is None
    # もともと None → None のままなので changed には入らない
    assert changed == frozenset()


def test_apply_diff_update_returns_frozenset(repo: BaseRepository[DummyModel]):
    """
    戻り値の updated_fields が変更されたカラム名の集合であり、
    型が frozenset になっていることを検証する。
    """
    obj = DummyModel(name="old")

    payload = {"name": "new"}
    changed = repo._apply_diff_update(
        obj,
        payload,
        update_cols=None,
        null_policy="ignore",
    )

    assert isinstance(changed, frozenset)
    assert changed == frozenset({"name"})


# =========================
# save() のテスト
# =========================
@pytest.mark.asyncio
async def test_save_creates_new_when_not_exists_and_if_not_exists_create():
    """
    - 既存が見つからない
    - if_not_exists="create"
    のとき、新規作成が行われ SaveResult(created=True) が返る。
    """
    session = make_session()
    # 既存なし → session.get は常に None を返す
    session.get = AsyncMock(return_value=None)
    repo = BaseRepository(ItemModel, session)

    input_data = {
        "code": "00000001",
        "label": "Label",
        "price_inc_tax": 110,
        "price_ex_tax": 100,
    }
    result = await repo.save(
        input_data,
        identify="code",
        if_not_exists="create",
        flush_on_create=True,
    )

    # SaveResult の内容
    assert isinstance(result.obj, ItemModel)
    assert result.obj.code == "00000001"
    assert result.obj.label == "Label"
    assert result.obj.price_inc_tax == 110
    assert result.obj.price_ex_tax == 100
    assert result.created is True
    assert result.updated_fields == frozenset()

    # セッションの呼ばれ方（値以外の有効な確認）
    session.get.assert_awaited_once_with(ItemModel, "00000001")
    session.add.assert_called_once_with(result.obj)
    # flush_on_create=True の場合は flush が呼ばれる想定
    session.flush.assert_awaited_once()


@pytest.mark.asyncio
async def test_save_raises_when_not_exists_and_if_not_exists_ignore():
    """
    - 既存が見つからない
    - if_not_exists="ignore"
    のとき LookupError が投げられる。
    """
    session = make_session()
    session.get = AsyncMock(return_value=None)

    repo = BaseRepository(ItemModel, session)

    input_data = {"code": "00000001"}

    with pytest.raises(LookupError) as excinfo:
        await repo.save(
            input_data,
            identify="code",
            if_not_exists="ignore",
        )

    assert "record not found (ignore on create)" in str(excinfo.value)

    # 新規作成は行われない
    session.add.assert_not_called()
    session.flush.assert_not_awaited()


@pytest.mark.asyncio
async def test_save_raises_when_not_exists_and_if_not_exists_error():
    """
    - 既存が見つからない
    - if_not_exists="error"
    のとき LookupError が投げられる。
    """
    session = make_session()
    session.get = AsyncMock(return_value=None)

    repo = BaseRepository(ItemModel, session)

    input_data = {"code": "00000001"}

    with pytest.raises(LookupError) as excinfo:
        await repo.save(
            input_data,
            identify="code",
            if_not_exists="error",
        )

    assert "record not found (error on create)" in str(excinfo.value)

    session.add.assert_not_called()
    session.flush.assert_not_awaited()


@pytest.mark.asyncio
async def test_save_existing_if_exists_ignore_returns_without_update():
    """
    - 既存が見つかる
    - if_exists="ignore"
    のとき、更新は行わず SaveResult(created=False, updated_fields=空) が返る。
    """
    existing = ItemModel(
        code="00000002",
        label="Old",
        price_inc_tax=100,
        price_ex_tax=90,
    )

    session = make_session()
    session.get = AsyncMock(return_value=existing)

    repo = BaseRepository(ItemModel, session)

    # 本来なら price_inc_tax を 150 にしたいが、ignore なので変わらない想定
    input_data = {"code": "00000002", "price_inc_tax": 150}

    result = await repo.save(
        input_data,
        identify="code",
        if_exists="ignore",
    )

    # 既存オブジェクトがそのまま返る & 値は変わらない
    assert result.obj is existing
    assert existing.price_inc_tax == 100
    assert existing.price_ex_tax == 90
    assert result.created is False
    assert result.updated_fields == frozenset()

    # 既存無変更なので add / flush は呼ばれない
    session.add.assert_not_called()
    session.flush.assert_not_awaited()


@pytest.mark.asyncio
async def test_save_existing_if_exists_update_all_updates_all_fields():
    """
    - 既存が見つかる
    - if_exists="update_all"
    のとき、payload に含まれるフィールドが差分に応じて更新され、
    updated_fields にもそのカラム名が入る。
    """
    existing = ItemModel(
        code="00000003",
        label="Old",
        price_inc_tax=100,
        price_ex_tax=90,
    )

    session = make_session()
    session.get = AsyncMock(return_value=existing)

    repo = BaseRepository(ItemModel, session)

    input_data = {
        "code": "00000003",
        "price_inc_tax": 150,
        "price_ex_tax": 120,
    }

    result = await repo.save(
        input_data,
        identify="code",
        if_exists="update_all",
        null_policy="apply",
    )

    # フィールドが更新されていること
    assert result.obj is existing
    assert existing.price_inc_tax == 150
    assert existing.price_ex_tax == 120
    assert result.created is False
    # _apply_diff_update の仕様に従って、差分のあるカラムが入る想定
    assert result.updated_fields == frozenset(
        {"price_inc_tax", "price_ex_tax"})

    session.add.assert_not_called()
    session.flush.assert_not_awaited()


@pytest.mark.asyncio
async def test_save_existing_if_exists_update_only_updates_specified_columns():
    """
    - 既存が見つかる
    - if_exists="update_only"
    - update_cols が指定されている
    のとき、指定されたカラムだけが更新される。
    """
    existing = ItemModel(
        code="00000004",
        label="Old",
        price_inc_tax=100,
        price_ex_tax=90,
    )

    session = make_session()
    session.get = AsyncMock(return_value=existing)

    repo = BaseRepository(ItemModel, session)

    input_data = {
        "code": "00000004",
        "price_inc_tax": 150,  # ← このカラムだけ更新したい
        "price_ex_tax": 120,   # ← これは更新させたくない
    }

    result = await repo.save(
        input_data,
        identify="code",
        if_exists="update_only",
        update_cols={"price_inc_tax"},
        null_policy="ignore",
    )

    assert result.obj is existing
    # update_cols に含まれるカラムのみ更新
    assert existing.price_inc_tax == 150
    assert existing.price_ex_tax == 90
    assert result.created is False
    assert result.updated_fields == frozenset({"price_inc_tax"})

    session.add.assert_not_called()
    session.flush.assert_not_awaited()


@pytest.mark.asyncio
async def test_save_existing_if_exists_update_only_raises_when_update_cols_none():
    """
    - 既存が見つかる
    - if_exists="update_only"
    - update_cols が None
    のとき ValueError を投げる。
    """
    existing = ItemModel(code="00000005")

    session = make_session()
    session.get = AsyncMock(return_value=existing)

    repo = BaseRepository(ItemModel, session)

    input_data = {"code": "00000005", "price_inc_tax": 150}

    with pytest.raises(ValueError) as excinfo:
        await repo.save(
            input_data,
            identify="code",
            if_exists="update_only",
            update_cols=None,
        )

    assert "if_exists='update_only'" in str(excinfo.value)

    # エラーなので値は変わらない
    assert existing.price_inc_tax is None
    session.add.assert_not_called()
    session.flush.assert_not_awaited()


@pytest.mark.asyncio
async def test_save_existing_if_exists_update_only_raises_when_update_cols_empty():
    """
    - 既存が見つかる
    - if_exists="update_only"
    - update_cols が空集合 / 空リスト
    のときも ValueError を投げる。
    """
    existing = ItemModel(code="00000006")

    session = make_session()
    session.get = AsyncMock(return_value=existing)

    repo = BaseRepository(ItemModel, session)

    input_data = {"code": "00000006", "price_inc_tax": 150}

    with pytest.raises(ValueError):
        await repo.save(
            input_data,
            identify="code",
            if_exists="update_only",
            update_cols=set(),  # [] でも同様の挙動を確認可能
        )

    assert existing.price_inc_tax is None
    session.add.assert_not_called()
    session.flush.assert_not_awaited()


@pytest.mark.asyncio
async def test_save_raises_when_if_exists_is_invalid():
    """
    - 既存が見つかる
    - if_exists に不正な値が渡された場合
      ValueError("invalid if_exists: ...") を投げる。
    """
    existing = ItemModel(code="00000007")

    session = make_session()
    session.get = AsyncMock(return_value=existing)

    repo = BaseRepository(ItemModel, session)

    input_data = {"code": "00000007"}

    with pytest.raises(ValueError) as excinfo:
        await repo.save(
            input_data,
            identify="code",
            if_exists="INVALID_VALUE",
        )

    assert "invalid if_exists: INVALID_VALUE" in str(excinfo.value)

    # 値は変更されない
    session.add.assert_not_called()
    session.flush.assert_not_awaited()
