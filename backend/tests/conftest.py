import pytest
import pytest_asyncio
from unittest.mock import AsyncMock, MagicMock
from sqlalchemy.ext.asyncio import AsyncSession
from contextlib import asynccontextmanager
from httpx import AsyncClient
from httpx._transports.asgi import ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.session import get_session     # DI 用プロバイダー
from app.main import app
from app.db.base import Base     # DeclarativeBase

# in-memory SQLite
ASYNC_DB_URL = "sqlite+aiosqlite:///:memory:"

engine = create_async_engine(
    ASYNC_DB_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,  # ← これが肝
)

AsyncSessionLocal = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

# テーブルの作成／破棄


@pytest_asyncio.fixture(scope="module", autouse=True)
async def setup_database():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

# テスト用セッション


@pytest_asyncio.fixture
async def session():
    async with AsyncSessionLocal() as session:
        yield session

# FastAPI の get_session をオーバーライドした AsyncClient


@pytest_asyncio.fixture
async def async_client(session: AsyncSession):
    async def override_get_session():
        yield session

    app.dependency_overrides[get_session] = override_get_session
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
    app.dependency_overrides.clear()


class _FakeResult:
    def __init__(self, value=None):
        self._value = value

    def scalars(self):  # 連鎖呼び出し対応: res.scalars().first()
        return self

    def first(self):
        return self._value

    def scalar_one_or_none(self):
        return self._value


def make_fake_session(
    *,
    get_return=None,
    execute_return=None,
    flush_side_effect=None,
) -> AsyncSession:
    """
    AsyncSession 風モックを作る。必要に応じて戻り値を差し替え可能。
    - get_return: await session.get(...) の戻り値
    - execute_return: await session.execute(...) の戻り値（_FakeResult を返す）
    - flush_side_effect: await session.flush(...) で例外を投げたい時に指定
    """
    sess = MagicMock(spec=AsyncSession)

    # await されるものは AsyncMock
    sess.get = AsyncMock(return_value=get_return)
    sess.flush = AsyncMock(side_effect=flush_side_effect)
    sess.execute = AsyncMock(return_value=_FakeResult(execute_return))

    # 同期メソッドは普通の Mock でOK
    sess.add = MagicMock()
    sess.merge = MagicMock()
    sess.delete = MagicMock()

    # async with session.begin_nested(): / begin():
    @asynccontextmanager
    async def _begin_nested():
        yield
    sess.begin_nested = _begin_nested

    @asynccontextmanager
    async def _begin():
        yield
    sess.begin = _begin

    return sess

# そのまま使える既定の fake_session


@pytest.fixture
def fake_session() -> AsyncSession:
    return make_fake_session()

# テスト毎にカスタムしたい時はこっちを使う


@pytest.fixture
def fake_session_factory():
    return make_fake_session
