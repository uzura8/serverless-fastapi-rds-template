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
async def test_save_creates_new_item(fake_session_factory):
    """
    パターン1: 既存なし → 新規作成。
    - SaveResult.obj が新規 ItemModel になる
    - add が呼ばれる
    - execute (ロック用) は呼ばれない
    - flush_on_create=True なので flush が1回呼ばれる
    """
    fake_session = fake_session_factory(execute_return=None, get_return=None)
    repo = ItemRepository(session=fake_session)

    payload = {} | payload_common

    result = await repo.save(
        payload,
        identify="code",
        if_not_exists="create",
        flush_on_create=True,
    )
    item = result.obj

    assert isinstance(item, ItemModel)
    assert item.code == payload["code"]
    assert item.last_planning_code == payload["last_planning_code"]
    assert item.last_catalog_code == payload["last_catalog_code"]
    assert item.price_inc_tax == payload["price_inc_tax"]
    assert item.price_ex_tax == payload["price_ex_tax"]

    assert result.created is True
    assert result.updated_fields == frozenset()

    fake_session.add.assert_called_once_with(item)
    fake_session.execute.assert_not_awaited()
    fake_session.flush.assert_awaited_once()


@pytest.mark.asyncio
async def test_save_updates_existing_item_when_higher_priority(fake_session_factory):
    """
    パターン2: 既存あり & 高優先カタログへの更新ケース。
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
        execute_return=None,
        get_return=existing,
    )
    repo = ItemRepository(session=fake_session)

    # 同一企画で catalog 3 → 2（高優先）に更新
    data = {
        "code": "00000002",
        "last_planning_code": "20250110",
        "last_catalog_code": "002",
        "label": "New Label",
        "price_inc_tax": 150,
        "price_ex_tax": 120,
    }

    result = await repo.save(
        data,
        identify="code",
        if_exists="update_all",
        null_policy="ignore",
        lock_existing=True,
    )
    item = result.obj

    # priority / 価格は更新される
    assert item is existing
    assert existing.last_planning_code == "20250110"
    assert existing.last_catalog_code == "002"
    assert existing.price_inc_tax == 150
    assert existing.price_ex_tax == 120
    # label は computed_fields 経由で更新されない想定
    assert existing.label == "Old Label"

    assert result.created is False
    assert result.updated_fields == frozenset(
        {"last_catalog_code", "price_inc_tax", "price_ex_tax"}
    )

    fake_session.add.assert_not_called()
    fake_session.execute.assert_awaited()
    fake_session.flush.assert_not_awaited()


@pytest.mark.asyncio
async def test_save_does_not_overwrite_sub_cols_with_none_on_renew(fake_session_factory):
    """
    パターン3: 高優先カタログへの更新だが sub_cols が None の場合は sub は上書きしない。
    - main_cols は更新
    - sub_cols は None では上書きされず元の値を保持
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
        execute_return=None,
        get_return=existing,
    )
    repo = ItemRepository(session=fake_session)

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

    result = await repo.save(
        data,
        identify="code",
        if_exists="update_all",
        null_policy="ignore",  # None では上書きしない
        lock_existing=True,
    )
    item = result.obj

    # main_cols は更新
    assert item is existing
    assert existing.last_planning_code == "20250110"
    assert existing.last_catalog_code == "002"
    assert existing.price_inc_tax == 200
    assert existing.price_ex_tax == 180

    # sub_cols は None では上書きされない
    assert existing.lead == "Old Lead"
    assert existing.image_code == "OldImage"
    assert existing.deliv_temp_type == "1"

    fake_session.add.assert_not_called()
    fake_session.execute.assert_awaited()
    fake_session.flush.assert_not_awaited()


@pytest.mark.asyncio
async def test_save_updates_only_sub_cols_when_prev_sub_empty_and_not_renew(fake_session_factory):
    """
    パターン4: prev の sub_cols が空の場合、sub_cols のみ埋めるパス。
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
        execute_return=None,
        get_return=existing,
    )
    repo = ItemRepository(session=fake_session)

    # sub だけ埋めたいケース（price は据え置きにしたい）
    data = {
        "code": "00000011",
        "last_planning_code": "20250110",
        "last_catalog_code": "003",
        "price_inc_tax": 999,  # 据え置きにしたい値
        "price_ex_tax": 888,
        "lead": "New Lead",
        "image_code": "NewImage",
        "deliv_temp_type": "2",
    }

    result = await repo.save(
        data,
        identify="code",
        if_exists="update_only",
        update_cols={"lead", "image_code", "deliv_temp_type"},  # sub だけ更新
        null_policy="apply",
        lock_existing=True,
    )
    item = result.obj

    assert item is existing

    # priority / 価格は据え置き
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


@pytest.mark.asyncio
async def test_save_keeps_priority_and_skips_all_updates_when_lower_priority_same_planning(fake_session_factory):
    """
    パターン5: 同一企画で低優先カタログが来た & sub_cols もすでに埋まっているケース。
    - 保存要求は来ているが、if_exists="ignore" 相当のノーオペとして扱う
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
        execute_return=None,
        get_return=existing,
    )
    repo = ItemRepository(session=fake_session)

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

    # ここでは「この更新は無視する」という仕様を if_exists="ignore" で表現
    result = await repo.save(
        data,
        identify="code",
        if_exists="ignore",
    )
    item = result.obj

    # 何も変わらない（完全ノーオペ）
    assert item is existing
    assert existing.last_planning_code == "20250110"
    assert existing.last_catalog_code == "002"
    assert existing.label == "Old Label"
    assert existing.price_inc_tax == 110
    assert existing.price_ex_tax == 100
    assert existing.lead == "Old Lead"
    assert existing.image_code == "OldImage"
    assert existing.deliv_temp_type == "1"

    assert result.created is False
    assert result.updated_fields == frozenset()

    fake_session.add.assert_not_called()
    fake_session.execute.assert_not_awaited()
    fake_session.flush.assert_not_awaited()


@pytest.mark.asyncio
async def test_save_skips_all_updates_when_past_planning_and_lower_priority(fake_session_factory):
    """
    パターン6: 過去企画 & 低優先カタログが来たケース。
    - この更新も無視したいケースとして if_exists="ignore" を利用
    - 既存レコードは一切変更されない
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
        execute_return=None,
        get_return=existing,
    )
    repo = ItemRepository(session=fake_session)

    payload = {
        "code": "00000003",
        "last_planning_code": "20250101",
        "last_catalog_code": "003",
        "label": "Updated Label",
        "price_inc_tax": 120,
        "price_ex_tax": 110,
    }

    result = await repo.save(
        payload,
        identify="code",
        if_exists="ignore",
    )
    item = result.obj

    # 何も反映しない
    assert item is existing
    assert existing.last_planning_code == "20250110"
    assert existing.last_catalog_code == "002"
    assert existing.label == "Label"
    assert existing.price_inc_tax == 110
    assert existing.price_ex_tax == 100
    assert existing.lead == "Lead"
    assert existing.image_code == "Img"
    assert existing.deliv_temp_type == "1"

    assert result.created is False
    assert result.updated_fields == frozenset()

    fake_session.add.assert_not_called()
    fake_session.execute.assert_not_awaited()
    fake_session.flush.assert_not_awaited()
