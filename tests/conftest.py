import asyncio
from typing import Generator, AsyncGenerator, Callable
from unittest.mock import AsyncMock

import pytest
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    create_async_engine,
    AsyncSession,
    async_sessionmaker,
)
from starlette.testclient import TestClient
from testcontainers.postgres import PostgresContainer

from src.infrastructure.database.models import Base
from src.schemas.payload_schemas import PayloadSchema


@pytest.fixture
def app() -> FastAPI:
    from src.main import app

    return app


@pytest.fixture
def client(app: FastAPI) -> TestClient:
    return TestClient(app)


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="session")
def postgres_container() -> Generator[PostgresContainer, None, None]:
    with PostgresContainer("postgres:15") as postgres:
        yield postgres


def create_db_url(postgres_container) -> str:
    raw_url = postgres_container.get_connection_url()
    return raw_url.replace("+psycopg2", "").replace(
        "postgresql", "postgresql+asyncpg", 1
    )


@pytest.fixture(scope="session")
async def engine(postgres_container) -> AsyncGenerator[AsyncEngine, None]:
    """Create the database engine and tables once for the entire test session."""
    db_url = create_db_url(postgres_container)
    engine = create_async_engine(db_url)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    await engine.dispose()


@pytest.fixture(scope="function")
async def async_session(engine) -> AsyncGenerator[AsyncSession, None]:
    """Creates a new session and rolls back all changes for full test isolation."""
    async_session_factory = async_sessionmaker(
        engine, expire_on_commit=False, class_=AsyncSession
    )
    connection = await engine.connect()
    transaction = await connection.begin()

    session = async_session_factory(bind=connection)
    await session.begin_nested()

    try:
        yield session
    finally:
        await session.rollback()
        await transaction.rollback()
        await connection.close()
        await session.close()


@pytest.fixture
async def mock_uow(mocker):
    class FakeUnitOfWork:
        def __init__(self, session_factory: Callable):
            self.session_factory = session_factory

        async def __aenter__(self):
            self.session = self.session_factory()
            self.user_repository = AsyncMock()
            self.refresh_token_repository = AsyncMock()
            self.post_repository = AsyncMock()
            self.category_repository = AsyncMock()
            return self

        async def __aexit__(self, exc_type, exc_val, exc_tb):
            try:
                await self.commit()
            except Exception:
                await self.rollback()
            await self.session.close()

        async def commit(self):
            await self.session.commit()

        async def rollback(self):
            await self.session.rollback()

    uow = FakeUnitOfWork(AsyncMock)
    async with uow:
        yield uow


@pytest.fixture
def user_payload() -> PayloadSchema:
    """Standard user payload fixture"""
    return PayloadSchema(user_id=1, type="user", email="user@example.com")


@pytest.fixture
def admin_payload() -> PayloadSchema:
    """Standard admin payload fixture"""
    return PayloadSchema(user_id=2, type="admin", email="admin@example.com")
