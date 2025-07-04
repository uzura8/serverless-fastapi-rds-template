import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, MagicMock

from app.repositories.catalog import CatalogRepository
from app.models.catalog import CatalogModel


@pytest_asyncio.fixture
async def fake_session():
    sess = MagicMock()
    sess.get = AsyncMock()
    sess.add = MagicMock()
    return sess


@pytest.mark.asyncio
async def test_get_or_create_returns_existing(fake_session):
    existing = CatalogModel(code="C001", label="既存カタログ")
    fake_session.get.return_value = existing

    repo = CatalogRepository(session=fake_session)
    result = await repo.get_or_create("C001")

    fake_session.get.assert_awaited_once_with(CatalogModel, "C001")
    # 既存の場合は add されない
    fake_session.add.assert_not_called()
    assert result is existing


@pytest.mark.asyncio
async def test_get_or_create_creates_new(fake_session):
    fake_session.get.return_value = None

    repo = CatalogRepository(session=fake_session)
    result = await repo.get_or_create("C999")

    fake_session.get.assert_awaited_once_with(CatalogModel, "C999")
    # 新規モデルが生成され add される
    fake_session.add.assert_called_once()
    assert isinstance(result, CatalogModel)
    # label はフォールバックのフォーマット
    assert result.label == "未登録カタログ_C999"
