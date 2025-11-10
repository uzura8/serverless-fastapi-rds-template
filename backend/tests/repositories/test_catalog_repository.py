import pytest

from app.repositories.catalog import CatalogRepository
from app.models.catalog import CatalogModel


@pytest.mark.asyncio
async def test_get_or_create_returns_existing(fake_session):
    existing = CatalogModel(code="C001", label="既存")
    fake_session.get.return_value = existing

    repo = CatalogRepository(session=fake_session)
    result = await repo.get_or_create("C001")

    fake_session.get.assert_awaited_once_with(CatalogModel, "C001")
    fake_session.add.assert_not_called()
    fake_session.flush.assert_not_awaited()
    assert result is existing


@pytest.mark.asyncio
async def test_get_or_create_creates_new_without_flush(fake_session):
    # get が None を返す → 新規作成、ただし flush は呼ばれない（デフォルト False）
    fake_session.get.return_value = None

    repo = CatalogRepository(session=fake_session)
    result = await repo.get_or_create("C999")

    fake_session.get.assert_awaited_once_with(CatalogModel, "C999")
    fake_session.add.assert_called_once()           # 新規は add される
    fake_session.flush.assert_not_awaited()         # ← ここを修正
    assert isinstance(result, CatalogModel)
    assert result.label == "未登録カタログ_C999"


@pytest.mark.asyncio
async def test_get_or_create_creates_new_with_flush(fake_session):
    # get が None を返す → 新規作成し、flush_on_create=True なら flush も走る
    fake_session.get.return_value = None

    repo = CatalogRepository(session=fake_session)
    result = await repo.get_or_create("C999", flush_on_create=True)

    fake_session.get.assert_awaited_once_with(CatalogModel, "C999")
    fake_session.add.assert_called_once()
    fake_session.flush.assert_awaited_once_with([result])  # 指定オブジェクトで flush
    assert isinstance(result, CatalogModel)
    assert result.label == "未登録カタログ_C999"
