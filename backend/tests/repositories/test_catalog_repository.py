import pytest

from app.repositories.catalog import CatalogRepository
from app.models.catalog import CatalogModel


@pytest.mark.asyncio
async def test_get_or_create_returns_existing(fake_session):
    existing = CatalogModel(code="C001", label="既存カタログ")
    fake_session.get.return_value = existing

    repo = CatalogRepository(session=fake_session)
    result = await repo.get_or_create("C001")

    fake_session.get.assert_awaited_once_with(CatalogModel, "C001")
    fake_session.add.assert_not_called()  # 既存は add しない
    assert result is existing


@pytest.mark.asyncio
async def test_get_or_create_creates_new(fake_session):
    fake_session.get.return_value = None

    repo = CatalogRepository(session=fake_session)
    result = await repo.get_or_create("C999")

    fake_session.get.assert_awaited_once_with(CatalogModel, "C999")
    fake_session.add.assert_called_once()      # 新規は add される
    fake_session.flush.assert_awaited()        # flush も呼ばれているはず
    assert isinstance(result, CatalogModel)
    assert result.label == "未登録カタログ_C999"
