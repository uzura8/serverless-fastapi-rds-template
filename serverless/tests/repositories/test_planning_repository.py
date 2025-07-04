import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, MagicMock

from app.repositories.planning import PlanningRepository
from app.models.planning import PlanningModel
from app.utils.service import format_planning_label


@pytest_asyncio.fixture
async def fake_session():
    sess = MagicMock()
    sess.get = AsyncMock()
    sess.add = MagicMock()
    return sess


@pytest.mark.asyncio
async def test_get_or_create_returns_existing(fake_session):
    existing = PlanningModel(
        code="20250110", label="2025年1月1回", label_short="1月1回")
    fake_session.get.return_value = existing

    repo = PlanningRepository(session=fake_session)
    result = await repo.get_or_create("20250110")

    fake_session.get.assert_awaited_once_with(PlanningModel, "20250110")
    fake_session.add.assert_not_called()
    assert result is existing


@pytest.mark.asyncio
async def test_get_or_create_creates_new_with_correct_labels(fake_session):
    fake_session.get.return_value = None

    repo = PlanningRepository(session=fake_session)
    code = "20250430"  # 2025年4月3回
    result = await repo.get_or_create(code)

    fake_session.get.assert_awaited_once_with(PlanningModel, code)
    fake_session.add.assert_called_once()
    assert isinstance(result, PlanningModel)
    # format_planning_label の動作に依存
    assert result.label == format_planning_label(code, is_short=False)
    assert result.label_short == format_planning_label(code, is_short=True)
