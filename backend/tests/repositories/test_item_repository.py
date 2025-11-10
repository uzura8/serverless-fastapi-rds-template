import pytest
from app.repositories.item import ItemRepository
from app.models.item import ItemModel


@pytest.mark.asyncio
async def test_upsert_creates_new_item(fake_session_factory):
    # 既存なし → 新規作成。execute() は不要（ロック対象がないため）
    fake_session = fake_session_factory(execute_return=None, get_return=None)

    payload = {
        "code": "00000001",
        "last_planning_code": "20250110",
        "last_catalog_code": "002",
        "label": "Item A",
        "last_price_inc_tax": 100,
    }
    repo = ItemRepository(session=fake_session)

    item = await repo.upsert_from_payload(payload, flush_on_create=True)

    assert isinstance(item, ItemModel)
    fake_session.add.assert_called_once_with(item)
    fake_session.execute.assert_not_awaited()         # ← ここを修正
    fake_session.flush.assert_awaited_once()
    fake_session.flush.assert_awaited_once_with([item])


@pytest.mark.asyncio
async def test_upsert_updates_existing_item_locks(fake_session_factory):
    # 既存あり → 更新。ロックのため execute() を使う想定
    existing = ItemModel(code="00000001", label="old")
    fake_session = fake_session_factory(
        execute_return=None, get_return=existing)

    payload = {
        "code": "00000001",
        "last_planning_code": "20250110",
        "last_catalog_code": "002",
        "label": "Item A",
        "last_price_inc_tax": 100,
    }
    repo = ItemRepository(session=fake_session)

    # （実装で lock_existing を内部で有効にしている前提）
    item = await repo.upsert_from_payload(payload, flush_on_create=True)

    assert item is existing
    fake_session.add.assert_not_called()
    fake_session.execute.assert_awaited()            # 既存行ロック用に呼ばれているはず
    fake_session.flush.assert_not_awaited()


@pytest.mark.asyncio
async def test_upsert_updates_existing_item_when_higher_priority(fake_session_factory):
    # 企画回は同じで、優先順位の高いカタログが指定された場合のシナリオ
    # 既存アイテムを返すシナリオ
    existing = ItemModel(
        code="00000002",
        label="Old Label",
        label_for_printing="Old Label",
        last_planning_code="20250110",
        last_catalog_code="003",
        last_price_inc_tax=100
    )
    # 既存取得させる
    fake_session = fake_session_factory(
        execute_return=None, get_return=existing)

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

    # 更新される
    assert existing.last_planning_code == "20250110"
    assert existing.last_catalog_code == "002"
    assert existing.label == "Old Label"
    assert existing.last_price_inc_tax == 150

    # ロックの有無は実装次第（lock_existing=Trueにしているなら）
    fake_session.execute.assert_awaited()

    # 更新パスでは flush を呼ばない設計なので
    fake_session.flush.assert_not_awaited()

    assert item is existing


@pytest.mark.asyncio
async def test_upsert_keeps_priority_when_lower_priority_same_planning(fake_session_factory):
    # 企画回は同じで、優先順位の低いカタログが指定された場合のシナリオ
    # 既存：企画=20250110／カタログ=002（高優先）
    existing = ItemModel(
        code="00000002",
        label="Old Label",
        label_for_printing="Old Label",
        last_planning_code="20250110",
        last_catalog_code="002",
        last_price_inc_tax=100,
    )
    # get() で既存を返す → 更新パスへ
    fake_session = fake_session_factory(
        execute_return=None, get_return=existing)

    # incoming：企画は同じ、カタログ=003（低優先）→ priority は据え置き
    data = {
        "code": "00000002",
        "last_planning_code": "20250110",  # 同一企画回
        "last_catalog_code": "003",        # 低優先（大きい番号）
        "label": "New Label",              # ラベルは skip 対象
        "last_price_inc_tax": 150,         # 非条件フィールド → 更新される想定
    }

    repo = ItemRepository(session=fake_session)
    item = await repo.upsert_from_payload(data)

    # 更新されない
    assert existing.last_planning_code == "20250110"
    assert existing.last_catalog_code == "002"     # ← 003 にはならない
    assert existing.label == "Old Label"
    assert existing.last_price_inc_tax == 100

    # 既存更新なので add されない／ロック取得の execute は呼ばれる実装なら通す
    fake_session.add.assert_not_called()
    fake_session.execute.assert_awaited()
    fake_session.flush.assert_not_awaited()

    assert item is existing


@pytest.mark.asyncio
async def test_upsert_skips_priority_update_and_only_updates_other_fields(fake_session_factory):
    # 企画回が過去のカタログが指定された場合のシナリオ
    existing = ItemModel(
        code="00000003",
        label="Label",
        label_for_printing="Label",
        last_planning_code="20250110",
        last_catalog_code="002",
        last_price_inc_tax=100
    )
    # fake_session = fake_session_factory(execute_return=existing)
    fake_session = fake_session_factory(
        execute_return=None, get_return=existing)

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

    # 過去の企画の情報は反映しない
    assert existing.last_planning_code == "20250110"
    assert existing.last_catalog_code == "002"
    assert existing.label == "Label"
    assert existing.last_price_inc_tax == 100

    fake_session.execute.assert_awaited()
    fake_session.flush.assert_not_awaited()
    assert item is existing
