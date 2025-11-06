import pytest
from app.repositories.item import ItemRepository
from app.models.item import ItemModel


@pytest.mark.asyncio
async def test_upsert_creates_new_item(fake_session_factory):
    # セッション上にレコードが存在しないシナリオ
    # fake_session.get.return_value = None
    fake_session = fake_session_factory(execute_return=None, get_return=None)

    payload = {
        "code": "00000001",
        "last_planning_code": "20250110",
        "last_catalog_code": "002",  # 3桁
        "label": "Item A",
        "last_price_inc_tax": 100,
    }
    repo = ItemRepository(session=fake_session)

    item = await repo.upsert_from_payload(payload)

    # 既存なし → add される
    assert isinstance(item, ItemModel)
    fake_session.add.assert_called_once_with(item)
    # lock_existing=True 経路なので execute は呼ばれているはず
    fake_session.execute.assert_awaited()
    # 新規パスは一意制約レース検出のため flush する
    fake_session.flush.assert_awaited_once()
    fake_session.flush.assert_awaited_once_with([item])


@pytest.mark.asyncio
async def test_upsert_updates_existing_item_when_higher_priority(fake_session_factory):
    # 既存アイテムを返すシナリオ
    existing = ItemModel(
        code="00000002",
        label="Old Label",
        label_for_printing="Old Label",
        last_planning_code="20250110",
        last_catalog_code="003",
        last_price_inc_tax=100
    )
    fake_session = fake_session_factory(execute_return=existing)

    # incoming の planning_code が同じで、catalog_code 2 の方が優先度高い(3→2)
    data = {
        "code": "00000002",
        "last_planning_code": "20250110",
        "last_catalog_code": "002",
        "label": "New Label",
        "last_price_inc_tax": 150
    }
    repo = ItemRepository(session=fake_session)

    item = await repo.upsert_from_payload(data)

    # # 企画回・カタログ回は条件付き更新
    assert existing.last_planning_code == "20250110"
    assert existing.last_catalog_code == "002"
    # その他も差分更新
    assert existing.label == "New Label"
    assert existing.last_price_inc_tax == 150

    fake_session.execute.assert_awaited()
    fake_session.flush.assert_not_awaited()
    assert item is existing


@pytest.mark.asyncio
async def test_upsert_skips_priority_update_and_only_updates_other_fields(fake_session_factory):
    # 既存は 20250110 / 002（高優先）
    existing = ItemModel(
        code="00000003",
        label="Label",
        label_for_printing="Label",
        last_planning_code="20250110",
        last_catalog_code="002",
        last_price_inc_tax=100
    )
    fake_session = fake_session_factory(execute_return=existing)

    # incoming は過去企画回 & 低優先（003）→ priority は据え置き
    payload = {
        "code": "00000003",
        "last_planning_code": "20250101",  # 過去
        "last_catalog_code": "003",        # 低優先
        "label": "Updated Label",
        "last_price_inc_tax": 120,
    }
    repo = ItemRepository(session=fake_session)

    item = await repo.upsert_from_payload(payload)

    # priority 系は更新されない
    assert existing.last_planning_code == "20250110"
    assert existing.last_catalog_code == "002"
    # それ以外は更新
    assert existing.label == "Updated Label"
    assert existing.last_price_inc_tax == 120

    fake_session.execute.assert_awaited()
    fake_session.flush.assert_not_awaited()
    assert item is existing
