import asyncio
import os
import sys

import pytest
import pytest_asyncio

# Ensure project root is on sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="session")
async def test_engine():
    """Create an in-memory SQLite async engine for testing."""
    from sqlalchemy.ext.asyncio import create_async_engine
    from sqlalchemy.orm import declarative_base

    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)

    # Import all models to register them with BaseDB
    from db.basedb import BaseDB

    async with engine.begin() as conn:
        await conn.run_sync(BaseDB.metadata.create_all)

    yield engine

    async with engine.begin() as conn:
        await conn.run_sync(BaseDB.metadata.drop_all)

    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(test_engine):
    """Provide a transactional database session that rolls back after each test."""
    from sqlalchemy.ext.asyncio import AsyncSession, sessionmaker

    async_session_factory = sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)

    async with async_session_factory() as session:
        async with session.begin():
            yield session
            await session.rollback()
