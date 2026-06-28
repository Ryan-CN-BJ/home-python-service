from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from shared.config import settings

_engine = None
_async_session_factory: async_sessionmaker[AsyncSession] | None = None


async def init_db():
    global _engine, _async_session_factory
    _engine = create_async_engine(
        settings.db_url,
        echo=settings.debug,
        pool_size=5,
        max_overflow=10,
    )
    _async_session_factory = async_sessionmaker(
        _engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )


async def close_db():
    global _engine
    if _engine:
        await _engine.dispose()
        _engine = None


async def get_async_session() -> AsyncGenerator[AsyncSession, None]:
    global _async_session_factory
    if _async_session_factory is None:
        await init_db()
    assert _async_session_factory is not None
    async with _async_session_factory() as session:
        try:
            yield session
        finally:
            await session.close()
