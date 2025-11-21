import pytest
from app.repositories.item import ItemRepository
from app.models.item import ItemModel


payload_common = {
    "code": "00000001",
    "last_planning_code": "20250110",
    "last_catalog_code": "002",
    "last_catalog_item_code": "000123",
    "label": "Item A",
    "price_inc_tax": 110,
    "price_ex_tax": 100,
}


@pytest.mark.asyncio
async def test_upsert_creates_new_item(fake_session_factory):
    """
    パターン1: 既存なし → 新規作成。
    - add が呼ばれる
    - execute (ロック用) は呼ばれない
    - flush_on_create=True なので flush([item]) が呼ばれる
    """
    fake_session = fake_session_factory(execute_return=None, get_return=None)

    payload = {} | payload_common
    repo = ItemRepository(session=fake_session)

    item = await repo.upsert_from_payload(payload, flush_on_create=True)

    assert isinstance(item, ItemModel)
    fake_session.add.assert_called_once_with(item)
    fake_session.execute.assert_not_awaited()
    fake_session.flush.assert_awaited_once()
    fake_session.flush.assert_awaited_once_with([item])


@pytest.mark.asyncio
async def test_upsert_updates_existing_item_when_higher_priority(fake_session_factory):
    """
    パターン2: 既存あり & is_renew_planning_item=True（同一企画で高優先カタログへ更新）。
    - priority 系 / 価格系は更新される
    - label は computed のため更新されない
    - 既存行なので add は呼ばれない
    - lock_existing=True 前提で execute は呼ばれる
    - 更新パスなので flush は呼ばれない
    """
    existing = ItemModel(
        code="00000002",
        label="Old Label",
        label_for_printing="Old Label",
        last_planning_code="20250110",
        last_catalog_code="003",  # 低優先
        price_inc_tax=100,
        price_ex_tax=90,
    )
    fake_session = fake_session_factory(
        execute_return=None, get_return=existing
    )

    # 同一企画で catalog 3 → 2（高優先）に更新
    data = {
        "code": "00000002",
        "last_planning_code": "20250110",
        "last_catalog_code": "002",
        "label": "New Label",
        "price_inc_tax": 150,
        "price_ex_tax": 120,
    }
    repo = ItemRepository(session=fake_session)

    item = await repo.upsert_from_payload(data)

    # priority / 価格は更新される
    assert existing.last_planning_code == "20250110"
    assert existing.last_catalog_code == "002"
    assert existing.price_inc_tax == 150
    assert existing.price_ex_tax == 120
    # label は更新されない（computed_fields）
    assert existing.label == "Old Label"

    fake_session.add.assert_not_called()
    fake_session.execute.assert_awaited()
    fake_session.flush.assert_not_awaited()
    assert item is existing


@pytest.mark.asyncio
async def test_upsert_renew_does_not_overwrite_sub_cols_with_none(fake_session_factory):
    """
    パターン3: is_renew_planning_item=True だが sub_cols が None の場合は sub は上書きしない。
    - main_cols は更新
    - sub_cols は元の値を保持
    """
    existing = ItemModel(
        code="00000010",
        label="Old Label",
        label_for_printing="Old Label",
        last_planning_code="20250110",
        last_catalog_code="003",  # 低優先
        price_inc_tax=100,
        price_ex_tax=90,
        lead="Old Lead",
        image_code="OldImage",
        deliv_temp_type="1",
    )
    fake_session = fake_session_factory(
        execute_return=None, get_return=existing
    )

    # 同一企画で 3 → 2 なので is_renew=True 想定だが sub は None
    data = {
        "code": "00000010",
        "last_planning_code": "20250110",
        "last_catalog_code": "002",
        "price_inc_tax": 200,
        "price_ex_tax": 180,
        "lead": None,
        "image_code": None,
        "deliv_temp_type": None,
    }
    repo = ItemRepository(session=fake_session)

    item = await repo.upsert_from_payload(data)

    # main_cols は更新
    assert existing.last_planning_code == "20250110"
    assert existing.last_catalog_code == "002"
    assert existing.price_inc_tax == 200
    assert existing.price_ex_tax == 180

    # sub_cols は None では上書きされず、元の値のまま
    assert existing.lead == "Old Lead"
    assert existing.image_code == "OldImage"
    assert existing.deliv_temp_type == "1"

    fake_session.add.assert_not_called()
    fake_session.execute.assert_awaited()
    fake_session.flush.assert_not_awaited()
    assert item is existing


@pytest.mark.asyncio
async def test_upsert_updates_only_sub_cols_when_prev_sub_empty_and_not_renew(fake_session_factory):
    """
    パターン4: is_renew_planning_item=False だが prev の sub_cols が空の場合、
    sub_cols のみ埋める想定のパス。
    - priority 系 / 価格は据え置き
    - sub_cols だけ payload で埋まる
    - 更新パスなので execute は呼ばれる & flush は呼ばれない
    """
    existing = ItemModel(
        code="00000011",
        label="Label",
        label_for_printing="Label",
        last_planning_code="20250110",
        last_catalog_code="002",  # 高優先
        price_inc_tax=110,
        price_ex_tax=100,
        lead=None,
        image_code=None,
        deliv_temp_type=None,
    )
    fake_session = fake_session_factory(
        execute_return=None, get_return=existing
    )

    # 同一企画で 2 → 3（低優先）なので is_renew=False 想定
    # ただし prev の sub_cols が空なので sub だけ埋めたいケース
    data = {
        "code": "00000011",
        "last_planning_code": "20250110",
        "last_catalog_code": "003",
        "price_inc_tax": 999,  # 本来は据え置きにしたい
        "price_ex_tax": 888,
        "lead": "New Lead",
        "image_code": "NewImage",
        "deliv_temp_type": "2",
    }
    repo = ItemRepository(session=fake_session)

    item = await repo.upsert_from_payload(data)

    # priority / 価格は据え置き（意図としてはここを保証したい）
    assert existing.last_planning_code == "20250110"
    assert existing.last_catalog_code == "002"
    assert existing.price_inc_tax == 110
    assert existing.price_ex_tax == 100

    # sub_cols だけ更新される
    assert existing.lead == "New Lead"
    assert existing.image_code == "NewImage"
    assert existing.deliv_temp_type == "2"

    fake_session.add.assert_not_called()
    fake_session.execute.assert_awaited()
    fake_session.flush.assert_not_awaited()
    assert item is existing


@pytest.mark.asyncio
async def test_upsert_keeps_priority_and_skips_all_updates_when_lower_priority_same_planning(fake_session_factory):
    """
    パターン5: 同一企画で低優先カタログが来た & sub_cols もすでに埋まっているケース。
    - is_renew_planning_item=False
    - 更新対象がないため upsert_from_payload で早期 return
    - execute / flush は呼ばれない
    """
    existing = ItemModel(
        code="00000002",
        label="Old Label",
        label_for_printing="Old Label",
        last_planning_code="20250110",
        last_catalog_code="002",  # すでに高優先
        price_inc_tax=110,
        price_ex_tax=100,
        lead="Old Lead",
        image_code="OldImage",
        deliv_temp_type="1",
    )
    fake_session = fake_session_factory(
        execute_return=None, get_return=existing
    )

    # 同一企画で 2 → 3（格下げ）、sub も payload 側は有効な更新がない想定
    data = {
        "code": "00000002",
        "last_planning_code": "20250110",
        "last_catalog_code": "003",
        "label": "New Label",
        "price_inc_tax": 150,
        "price_ex_tax": 120,
        "lead": None,
        "image_code": "",
        "deliv_temp_type": 0,
    }

    repo = ItemRepository(session=fake_session)
    item = await repo.upsert_from_payload(data)

    # 何も変わらない（完全ノーオペ）
    assert existing.last_planning_code == "20250110"
    assert existing.last_catalog_code == "002"
    assert existing.label == "Old Label"
    assert existing.price_inc_tax == 110
    assert existing.price_ex_tax == 100
    assert existing.lead == "Old Lead"
    assert existing.image_code == "OldImage"
    assert existing.deliv_temp_type == "1"

    fake_session.add.assert_not_called()
    fake_session.execute.assert_not_awaited()
    fake_session.flush.assert_not_awaited()
    assert item is existing


@pytest.mark.asyncio
async def test_upsert_skips_all_updates_when_past_planning_and_lower_priority(fake_session_factory):
    """
    パターン6: 過去企画 & 低優先カタログが来たケース。
    - is_renew_planning_item=False
    - sub_cols も特に更新対象がない → 完全ノーオペ
    """
    existing = ItemModel(
        code="00000003",
        label="Label",
        label_for_printing="Label",
        last_planning_code="20250110",
        last_catalog_code="002",
        price_inc_tax=110,
        price_ex_tax=100,
        lead="Lead",
        image_code="Img",
        deliv_temp_type="1",
    )
    fake_session = fake_session_factory(
        execute_return=None, get_return=existing
    )

    # 過去企画 & 低優先（2025-01-01 / 003）
    payload = {
        "code": "00000003",
        "last_planning_code": "20250101",
        "last_catalog_code": "003",
        "label": "Updated Label",
        "price_inc_tax": 120,
        "price_ex_tax": 110,
    }
    repo = ItemRepository(session=fake_session)

    item = await repo.upsert_from_payload(payload)

    # 何も反映しない
    assert existing.last_planning_code == "20250110"
    assert existing.last_catalog_code == "002"
    assert existing.label == "Label"
    assert existing.price_inc_tax == 110
    assert existing.price_ex_tax == 100
    assert existing.lead == "Lead"
    assert existing.image_code == "Img"
    assert existing.deliv_temp_type == "1"

    fake_session.add.assert_not_called()
    fake_session.execute.assert_not_awaited()
    fake_session.flush.assert_not_awaited()
    assert item is existing
