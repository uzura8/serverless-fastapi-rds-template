import pytest
from unittest.mock import AsyncMock, Mock

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.item import ItemModel
from app.repositories.base import BaseRepository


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


# =========================
# upsert_serial のテスト
# =========================

@pytest.mark.asyncio
async def test_upsert_serial_inserts_new_when_not_exists():
    """
    upsert_serial:
    - PK で既存が見つからない場合は新規作成
    - add が呼ばれ、flush_on_create=True のとき flush([obj]) が呼ばれる
    """
    session = make_session(get_return=None)
    repo = BaseRepository(ItemModel, session)

    payload = {
        "code": "00000001",
        "label": "label",
        "price_inc_tax": 110,
        "price_ex_tax": 100,
    }

    obj = await repo.upsert_serial(
        payload,
        pk_field="code",
        flush_on_create=True,
    )

    # 新規オブジェクト
    assert isinstance(obj, ItemModel)
    assert obj.code == "00000001"
    assert obj.price_inc_tax == 110
    assert obj.price_ex_tax == 100

    # DB 操作
    session.get.assert_awaited_once_with(ItemModel, "00000001")
    session.add.assert_called_once_with(obj)
    session.flush.assert_awaited_once_with([obj])
    session.execute.assert_not_awaited()


@pytest.mark.asyncio
async def test_upsert_serial_updates_existing_and_locks_when_requested():
    """
    upsert_serial:
    - 既存ありの場合は差分更新
    - lock_existing=True の場合は PK 等価条件で FOR UPDATE を取りにいく
    """
    existing = ItemModel(
        code="00000002",
        label="old",
        price_inc_tax=100,
        price_ex_tax=90,
    )
    session = make_session(get_return=existing)
    repo = BaseRepository(ItemModel, session)

    payload = {
        "code": "00000002",
        "label": "new-label",   # 本来 computed_fields で除外される想定だがここでは素の挙動確認
        "price_inc_tax": 150,
        "price_ex_tax": 120,
    }

    obj = await repo.upsert_serial(
        payload,
        pk_field="code",
        lock_existing=True,
    )

    # 既存オブジェクトが返る
    assert obj is existing
    assert existing.price_inc_tax == 150
    assert existing.price_ex_tax == 120

    # get + FOR UPDATE のための execute が呼ばれている
    session.get.assert_awaited_once_with(ItemModel, "00000002")
    session.add.assert_not_called()
    session.execute.assert_awaited()     # SELECT ... FOR UPDATE
    session.flush.assert_not_awaited()


@pytest.mark.asyncio
async def test_upsert_serial_respects_skip_update_cols():
    """
    upsert_serial:
    - skip_update_cols に入っているカラムは更新しない
    """
    existing = ItemModel(
        code="00000003",
        label="Label",
        price_inc_tax=100,
        price_ex_tax=90,
    )
    session = make_session(get_return=existing)
    repo = BaseRepository(ItemModel, session)

    payload = {
        "code": "00000003",
        "price_inc_tax": 200,  # ← 更新したくない
        "price_ex_tax": 180,   # ← 更新したい
    }

    obj = await repo.upsert_serial(
        payload,
        pk_field="code",
        skip_update_cols=["price_inc_tax"],
    )

    assert obj is existing
    # skip_update_cols に含まれるので更新されない
    assert existing.price_inc_tax == 100
    # こちらは更新される
    assert existing.price_ex_tax == 180


@pytest.mark.asyncio
async def test_upsert_serial_respects_conditional_update_cols():
    """
    upsert_serial:
    - conditional_update_cols に含まれるカラムは allow_conditional_update=True のときだけ更新
    """
    existing = ItemModel(
        code="00000004",
        label="Label",
        price_inc_tax=100,
        price_ex_tax=90,
    )

    # allow_conditional_update=False の場合 → 更新されない
    session = make_session(get_return=existing)
    repo = BaseRepository(ItemModel, session)

    payload = {
        "code": "00000004",
        "price_inc_tax": 200,  # conditional 対象
        "price_ex_tax": 180,   # 通常
    }

    obj = await repo.upsert_serial(
        payload,
        pk_field="code",
        allow_conditional_update=False,
        conditional_update_cols=["price_inc_tax"],
    )

    assert obj is existing
    # conditional 対象で allow=False → 元のまま
    assert existing.price_inc_tax == 100
    # 通常フィールドは更新される
    assert existing.price_ex_tax == 180

    # allow_conditional_update=True の場合 → 両方更新
    existing.price_inc_tax = 100
    existing.price_ex_tax = 90

    session2 = make_session(get_return=existing)
    repo2 = BaseRepository(ItemModel, session2)

    obj2 = await repo2.upsert_serial(
        payload,
        pk_field="code",
        allow_conditional_update=True,
        conditional_update_cols=["price_inc_tax"],
    )

    assert obj2 is existing
    assert existing.price_inc_tax == 200
    assert existing.price_ex_tax == 180


@pytest.mark.asyncio
async def test_upsert_serial_does_not_overwrite_with_none():
    """
    upsert_serial:
    - None 値は既存を上書きしない
    """
    existing = ItemModel(
        code="00000005",
        label="Label",
        price_inc_tax=100,
        price_ex_tax=90,
        lead="Old Lead",
    )
    session = make_session(get_return=existing)
    repo = BaseRepository(ItemModel, session)

    payload = {
        "code": "00000005",
        "price_inc_tax": None,  # None → 上書きしない
        "lead": None,           # None → 上書きしない
    }

    obj = await repo.upsert_serial(
        payload,
        pk_field="code",
    )

    assert obj is existing
    assert existing.price_inc_tax == 100
    assert existing.lead == "Old Lead"


# ===============================
# upsert_by_unique_serial のテスト
# ===============================

@pytest.mark.asyncio
async def test_upsert_by_unique_serial_inserts_when_not_found():
    """
    upsert_by_unique_serial:
    - unique_keys で検索して既存が無い場合、新規作成される
    """
    # execute の戻りの Result モック
    result = Mock()
    result.scalar_one_or_none.return_value = None

    session = make_session(execute_return=result)
    repo = BaseRepository(ItemModel, session)

    payload = {
        "code": "U0001",
        "label": "Label",
        "price_inc_tax": 110,
        "price_ex_tax": 100,
    }

    obj = await repo.upsert_by_unique_serial(
        payload,
        unique_keys=["code"],
        flush_on_create=True,
    )

    assert isinstance(obj, ItemModel)
    assert obj.code == "U0001"
    assert obj.price_inc_tax == 110
    assert obj.price_ex_tax == 100

    session.execute.assert_awaited()  # SELECT ... WHERE code=... の実行
    session.add.assert_called_once_with(obj)
    session.flush.assert_awaited_once_with([obj])


@pytest.mark.asyncio
async def test_upsert_by_unique_serial_updates_existing_and_locks_when_requested():
    """
    upsert_by_unique_serial:
    - unique_keys で既存が見つかった場合は差分更新
    - lock_existing=True の場合、PK 等価条件で FOR UPDATE を取得する（execute が 2 回呼ばれる想定）
    """
    existing = ItemModel(
        code="U0002",
        label="Old",
        price_inc_tax=100,
        price_ex_tax=90,
    )
    # 1 回目の execute は unique_keys 検索 → existing を返す
    result_find = Mock()
    result_find.scalar_one_or_none.return_value = existing

    # 2 回目の execute は PK FOR UPDATE 用 → 返り値は使わないのでダミー
    result_lock = Mock()

    session = make_session(execute_return=None)  # 後で side_effect を差し込む
    session.execute = AsyncMock(side_effect=[result_find, result_lock])
    repo = BaseRepository(ItemModel, session)

    payload = {
        "code": "U0002",
        "price_inc_tax": 200,
        "price_ex_tax": 180,
    }

    obj = await repo.upsert_by_unique_serial(
        payload,
        unique_keys=["code"],
        lock_existing=True,
    )

    assert obj is existing
    assert existing.price_inc_tax == 200
    assert existing.price_ex_tax == 180

    # 1回目: unique_keys で SELECT
    # 2回目: PK 等価条件で SELECT ... FOR UPDATE
    assert session.execute.await_count == 2
    session.add.assert_not_called()
    session.flush.assert_not_awaited()


@pytest.mark.asyncio
async def test_upsert_by_unique_serial_missing_unique_key_raises():
    """
    upsert_by_unique_serial:
    - unique_keys の値が payload に無い場合は ValueError
    """
    session = make_session()
    repo = BaseRepository(ItemModel, session)

    payload = {
        # "code" 欠落
        "price_inc_tax": 100,
    }

    with pytest.raises(ValueError) as excinfo:
        await repo.upsert_by_unique_serial(
            payload,
            unique_keys=["code"],
        )

    assert "unique_keys の値が不足しています" in str(excinfo.value)


@pytest.mark.asyncio
async def test_upsert_by_unique_serial_invalid_unique_key_raises():
    """
    upsert_by_unique_serial:
    - unique_keys にモデルに存在しないカラム名を渡すと ValueError
    （_valid_fields チェックで検知する）
    """
    session = make_session()
    repo = BaseRepository(ItemModel, session)

    payload = {
        "code": "U0003",
    }

    with pytest.raises(ValueError) as excinfo:
        await repo.upsert_by_unique_serial(
            payload,
            unique_keys=["nonexistent_column"],
        )

    msg = str(excinfo.value)
    assert "存在しないカラムが unique_keys に含まれています" in msg
    assert "nonexistent_column" in msg
