import pytest
# import asyncio
from unittest.mock import AsyncMock, MagicMock

import pytest_asyncio

from app.repositories.item import ItemRepository
from app.models.item import ItemModel
# from app.utils.service import should_update_item


@pytest_asyncio.fixture
async def fake_session():
    """
    モック化された AsyncSession。
    get, add, flush メソッドだけを持たせる。
    """
    sess = MagicMock()
    sess.get = AsyncMock()
    sess.flush = AsyncMock()
    sess.add = MagicMock()
    return sess


@pytest.mark.asyncio
async def test_upsert_creates_new_item(fake_session, monkeypatch):
    # セッション上にレコードが存在しないシナリオ
    fake_session.get.return_value = None

    data = {
        "code": "00000001",
        "last_planning_code": "20250110",
        "last_planning_catalog_code": "2",
        "label": "Item A",
        "last_price_inc_tax": 100
    }
    repo = ItemRepository(session=fake_session)

    item = await repo.upsert_by_planning_catalog_item(data, is_flush=True)

    # session.get が呼ばれている
    fake_session.get.assert_awaited_once_with(ItemModel, "00000001")
    # 新しい ItemModel が生成され add される
    assert isinstance(item, ItemModel)
    fake_session.add.assert_called_once_with(item)
    # is_flush=True なので flush も呼ばれる
    fake_session.flush.assert_awaited_once_with([item])


@pytest.mark.asyncio
async def test_upsert_updates_existing_item_when_higher_priority(fake_session, monkeypatch):
    # 既存アイテムを返すシナリオ
    existing = ItemModel(
        code="00000002",
        label="Old Label",
        label_for_printing="Old Label",
        last_planning_code="20250110",
        last_planning_catalog_code="3",
        last_price_inc_tax=100
    )
    fake_session.get.return_value = existing

    # incoming の planning_code が同じで、catalog_code 2 の方が優先度高い(3→2)
    data = {
        "code": "00000002",
        "last_planning_code": "20250110",
        "last_planning_catalog_code": "2",
        "label": "New Label",
        "last_price_inc_tax": 150
    }
    # should_update_item は本物を使って判定。明示的に True になるケースなのでモックは不要。
    repo = ItemRepository(session=fake_session)

    item = await repo.upsert_by_planning_catalog_item(data, is_flush=True)

    # 企画回・カタログ回は条件付き更新
    assert existing.last_planning_code == "20250110"
    assert existing.last_planning_catalog_code == "2"

    # その他フィールドは常に更新
    assert existing.label == "New Label"
    assert existing.last_price_inc_tax == 150

    # flush が呼ばれる
    fake_session.flush.assert_awaited_once_with([existing])


@pytest.mark.asyncio
async def test_upsert_skips_priority_update_and_only_updates_other_fields(fake_session):
    # 既存アイテムを返すシナリオ
    existing = ItemModel(
        code="00000003",
        label="Label",
        label_for_printing="Label",
        last_planning_code="20250110",
        last_planning_catalog_code="2",
        last_price_inc_tax=100
    )
    fake_session.get.return_value = existing

    # incoming の planning_code が過去、かつ catalog_code も優先度低い → needs_priority_update=False
    data = {
        "code": "00000003",
        "last_planning_code": "20250101",
        # 2→3 は catalog_priority(3)=2 vs priority(2)=3 → 低い
        "last_planning_catalog_code": "3",
        "label": "Updated Label",
        "last_price_inc_tax": 120
    }
    repo = ItemRepository(session=fake_session)

    item = await repo.upsert_by_planning_catalog_item(data, is_flush=False)

    # priority フィールドは更新されない
    assert existing.last_planning_code == "20250110"
    assert existing.last_planning_catalog_code == "2"

    # その他フィールドは更新される
    assert existing.label == "Updated Label"
    assert existing.last_price_inc_tax == 120

    # is_flush=False なので flush は呼ばれない
    fake_session.flush.assert_not_awaited()
