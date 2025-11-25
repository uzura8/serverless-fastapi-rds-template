import pytest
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
    get_by_unique / upsert_by_unique_serial は呼ばれない。
    """
    repo = PlanningItemRepository(session=None)

    # 念のためモックを差し込んで、呼ばれていないことも確認
    repo.get_by_unique = AsyncMock()
    repo.upsert_by_unique_serial = AsyncMock()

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

    repo.get_by_unique.assert_not_called()
    repo.upsert_by_unique_serial.assert_not_called()


@pytest.mark.asyncio
async def test_upsert_creates_new_when_prev_missing(monkeypatch):
    """
    パターン1: get_by_unique が None を返す場合、新規作成。
    - get_by_unique がユニークキーで呼ばれる
    - upsert_by_unique_serial が full payload + unique_keys 付きで呼ばれる
    - flush_on_create がそのまま渡される
    """
    _patch_filter_payload_identity(monkeypatch)

    repo = PlanningItemRepository(session=None)

    # 既存なし
    repo.get_by_unique = AsyncMock(return_value=None)

    sentinel = object()
    repo.upsert_by_unique_serial = AsyncMock(return_value=sentinel)

    payload = {
        "planning_code": "P20250101",
        "item_code": "0001",
        "source_catalog_code": "002",
        "source_catalog_item_code": "X123",
    }

    result = await repo.upsert_from_payload(payload, flush_on_create=True)

    repo.get_by_unique.assert_awaited_once_with(
        planning_code=payload["planning_code"],
        item_code=payload["item_code"],
    )

    repo.upsert_by_unique_serial.assert_awaited_once()
    args, kwargs = repo.upsert_by_unique_serial.call_args

    # 第一引数は payload（_filter_payload は素通し）
    assert args[0] == payload
    # unique_keys には _UNIQUE が渡される
    assert kwargs["unique_keys"] == ("planning_code", "item_code")
    # flush_on_create がそのまま伝播していること
    assert kwargs["flush_on_create"] is True

    # 戻り値も upsert_by_unique_serial の返り値そのまま
    assert result is sentinel


@pytest.mark.asyncio
async def test_upsert_skips_update_when_should_update_item_is_false(monkeypatch):
    """
    パターン2: 既存ありだが should_update_item が False の場合。
    - prev をそのまま返し、upsert_by_unique_serial は呼ばない。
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
    repo.upsert_by_unique_serial = AsyncMock()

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
    repo.upsert_by_unique_serial.assert_not_awaited()


@pytest.mark.asyncio
async def test_upsert_skips_update_when_no_diff_in_candidate_cols(monkeypatch):
    """
    パターン3: should_update_item=True だが、候補列に差分がない場合。
    - updates が空 → prev をそのまま返し、upsert_by_unique_serial は呼ばれない。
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
    repo.upsert_by_unique_serial = AsyncMock()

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
    repo.upsert_by_unique_serial.assert_not_awaited()


@pytest.mark.asyncio
async def test_upsert_updates_only_changed_candidate_cols(monkeypatch):
    """
    パターン4: 既存あり & should_update_item=True & 差分あり。
    - candidate_cols（source_catalog_code / source_catalog_item_code）のうち
      実際に変化した列だけ updates に入り、
      planning_code + item_code + その updates だけを持った slim_payload で
      upsert_by_unique_serial が呼ばれる。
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

    sentinel = object()
    repo.upsert_by_unique_serial = AsyncMock(return_value=sentinel)

    payload = {
        "planning_code": "P20250101",
        "item_code": "0001",
        "source_catalog_code": "002",          # 変更あり
        "source_catalog_item_code": "NEW999",  # 変更あり
        "extra": "SHOULD_BE_IGNORED",
    }

    result = await repo.upsert_from_payload(payload, flush_on_create=True)

    assert result is sentinel

    repo.get_by_unique.assert_awaited_once()
    repo.upsert_by_unique_serial.assert_awaited_once()

    args, kwargs = repo.upsert_by_unique_serial.call_args
    slim_payload = args[0]

    # ユニークキー + 変更のあった candidate_cols だけが payload に入っていること
    assert slim_payload == {
        "planning_code": "P20250101",
        "item_code": "0001",
        "source_catalog_code": "002",
        "source_catalog_item_code": "NEW999",
    }

    # conditional update の指定も正しく渡されていること
    assert kwargs["unique_keys"] == ("planning_code", "item_code")
    assert kwargs["allow_conditional_update"] is True
    assert kwargs["conditional_update_cols"] == {
        "source_catalog_code",
        "source_catalog_item_code",
    }
    assert kwargs["flush_on_create"] is True
