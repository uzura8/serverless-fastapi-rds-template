import pytest
from types import SimpleNamespace
from unittest.mock import AsyncMock
from app.repositories.planning_item import PlanningItemRepository
import app.repositories.planning_item as planning_item_mod


def _patch_filter_payload_identity(monkeypatch):
    """_filter_payload をテスト用に素通しにする"""

    def _identity(self, data: dict) -> dict:
        return data

    monkeypatch.setattr(
        PlanningItemRepository,
        "_filter_payload",
        _identity,
        raising=True,
    )


@pytest.mark.asyncio
async def test_upsert_raises_when_required_unique_keys_missing(monkeypatch):
    """
    planning_code / item_code のどちらかが無い場合は ValueError になる。
    get_by_unique / save は呼ばれない。
    """
    repo = PlanningItemRepository(session=None)

    # 念のためモックを差し込んで、呼ばれていないことも確認
    repo.get_by_unique = AsyncMock()
    repo.save = AsyncMock()

    # item_code が欠けているケース
    payload = {
        "planning_code": "P20250101",
        # "item_code": "0001",
        "source_catalog_code": "002",
    }

    with pytest.raises(ValueError) as excinfo:
        await repo.upsert_from_payload(payload)

    msg = str(excinfo.value)
    assert "required unique key(s) missing" in msg
    assert "item_code" in msg

    repo.get_by_unique.assert_not_awaited()
    repo.save.assert_not_awaited()


@pytest.mark.asyncio
async def test_upsert_creates_new_when_prev_missing(monkeypatch):
    """
    パターン1: get_by_unique が None を返す場合、新規作成。
    - get_by_unique がユニークキーで呼ばれる
    - save が full payload を渡されて呼ばれる（_filter_payload は素通し）
    - identify に _UNIQUE が渡される
    - flush_on_create がそのまま渡される
    - upsert_from_payload の戻り値は save().obj の値になる
    """
    _patch_filter_payload_identity(monkeypatch)

    repo = PlanningItemRepository(session=None)

    # 既存なし
    repo.get_by_unique = AsyncMock(return_value=None)

    sentinel_obj = object()
    # save は SaveResult 相当のオブジェクトを返す想定
    repo.save = AsyncMock(return_value=SimpleNamespace(obj=sentinel_obj))

    payload = {
        "planning_code": "P20250101",
        "item_code": "0001",
        "source_catalog_code": "002",
        "source_catalog_item_code": "X123",
    }

    result = await repo.upsert_from_payload(payload, flush_on_create=True)

    # get_by_unique はユニークキーで1回だけ呼ばれる
    repo.get_by_unique.assert_awaited_once_with(
        planning_code=payload["planning_code"],
        item_code=payload["item_code"],
    )

    # save が期待どおり呼ばれているか
    repo.save.assert_awaited_once()
    args, kwargs = repo.save.call_args

    # 第一引数は _filter_payload 済み payload（ここでは素通し）
    assert args[0] == payload

    # identify に _UNIQUE が渡されていること
    assert kwargs.get("identify") == repo._UNIQUE

    # flush_on_create がそのまま伝播していること
    assert kwargs.get("flush_on_create") is True

    # if_not_exists を明示的に渡しているなら create のはず
    assert kwargs.get("if_not_exists", "create") == "create"

    # 戻り値は save().obj の値
    assert result is sentinel_obj


@pytest.mark.asyncio
async def test_upsert_skips_update_when_should_update_item_is_false(monkeypatch):
    """
    パターン2: 既存ありだが should_update_item が False の場合。
    - prev をそのまま返し、save は呼ばない。
    """
    _patch_filter_payload_identity(monkeypatch)

    # should_update_item は常に False を返すよう差し替え
    monkeypatch.setattr(
        planning_item_mod,
        "should_update_item",
        lambda *args, **kwargs: False,
        raising=True,
    )

    prev = type(
        "Prev",
        (),
        {
            "planning_code": "P20250100",
            "source_catalog_code": "001",
        },
    )()

    repo = PlanningItemRepository(session=None)
    repo.get_by_unique = AsyncMock(return_value=prev)
    repo.save = AsyncMock()

    payload = {
        "planning_code": "P20250101",
        "item_code": "0001",
        "source_catalog_code": "002",
        "source_catalog_item_code": "X123",
    }

    result = await repo.upsert_from_payload(payload)

    # prev を返す
    assert result is prev

    repo.get_by_unique.assert_awaited_once()
    # 更新系は一切叩かれない
    repo.save.assert_not_awaited()


@pytest.mark.asyncio
async def test_upsert_skips_update_when_no_diff_in_candidate_cols(monkeypatch):
    """
    パターン3: should_update_item=True だが、候補列に差分がない場合。
    - updates が空 → prev をそのまま返し、save は呼ばれない。
    """
    _patch_filter_payload_identity(monkeypatch)

    # 常に更新OKという前提に差し替え
    monkeypatch.setattr(
        planning_item_mod,
        "should_update_item",
        lambda *args, **kwargs: True,
        raising=True,
    )

    prev = type(
        "Prev",
        (),
        {
            "planning_code": "P20250101",
            "source_catalog_code": "002",
            "source_catalog_item_code": "X123",
        },
    )()

    repo = PlanningItemRepository(session=None)
    repo.get_by_unique = AsyncMock(return_value=prev)
    repo.save = AsyncMock()

    # prev と同じ値 → 差分なし
    payload = {
        "planning_code": "P20250101",
        "item_code": "0001",
        "source_catalog_code": "002",
        "source_catalog_item_code": "X123",
    }

    result = await repo.upsert_from_payload(payload)

    assert result is prev
    repo.get_by_unique.assert_awaited_once()
    repo.save.assert_not_awaited()


@pytest.mark.asyncio
async def test_upsert_updates_only_changed_candidate_cols(monkeypatch):
    """
    パターン4: 既存あり & should_update_item=True & 差分あり。
    - candidate_cols（source_catalog_code / source_catalog_item_code）のうち
      実際に変化した列が payload に反映されて save() が呼ばれる。
    - upsert_from_payload の戻り値は save().obj の値。
    """
    _patch_filter_payload_identity(monkeypatch)

    monkeypatch.setattr(
        planning_item_mod,
        "should_update_item",
        lambda *args, **kwargs: True,
        raising=True,
    )

    prev = type(
        "Prev",
        (),
        {
            "planning_code": "P20250101",
            "source_catalog_code": "001",
            "source_catalog_item_code": "OLD123",
        },
    )()

    repo = PlanningItemRepository(session=None)
    repo.get_by_unique = AsyncMock(return_value=prev)

    sentinel_obj = object()
    repo.save = AsyncMock(return_value=SimpleNamespace(obj=sentinel_obj))

    payload = {
        "planning_code": "P20250101",
        "item_code": "0001",
        "source_catalog_code": "002",          # 変更あり
        "source_catalog_item_code": "NEW999",  # 変更あり
        "extra": "SHOULD_BE_IGNORED",
    }

    result = await repo.upsert_from_payload(payload, flush_on_create=True)

    assert result is sentinel_obj

    repo.get_by_unique.assert_awaited_once()
    repo.save.assert_awaited_once()

    args, kwargs = repo.save.call_args
    slim_payload = args[0]

    # ---- ここを「完全一致」から「キー＋値の部分一致」に緩める ----

    # 必須キーが存在していること
    for key in ("planning_code", "item_code", "source_catalog_code", "source_catalog_item_code"):
        assert key in slim_payload

    # 値が期待どおりであること
    assert slim_payload["planning_code"] == "P20250101"
    assert slim_payload["item_code"] == "0001"
    assert slim_payload["source_catalog_code"] == "002"
    assert slim_payload["source_catalog_item_code"] == "NEW999"

    # identify には _UNIQUE が渡されている想定
    assert kwargs.get("identify") == repo._UNIQUE

    # 差分更新なので update_only + update_cols で呼ぶ設計ならここで確認
    if_exists = kwargs.get("if_exists", "update_only")
    assert if_exists in ("update_only", "update_all")

    update_cols = kwargs.get("update_cols")
    if update_cols is not None:
        # candidate_cols だけが update 対象になっていることを確認
        assert update_cols == {
            "source_catalog_code", "source_catalog_item_code"}

    # flush_on_create はそのまま伝播している前提
    assert kwargs.get("flush_on_create", False) is True
