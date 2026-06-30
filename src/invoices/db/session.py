"""Async engine and session factory.

The `+asyncpg` in DATABASE_URL selects the async driver, so SQLAlchemy hands us an
*async* engine. Sessions come from `async_session()` and are used with `async with`.
"""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from invoices.core.config import settings
from invoices.db.base import Base

# Creating the engine does NOT open a connection — it's a lazy pool. Flip echo=True
# to watch the SQL SQLAlchemy emits (great for learning).
engine = create_async_engine(settings.database_url, echo=False)

# Factory that hands out AsyncSession objects. expire_on_commit=False keeps attributes
# readable after commit (so we can return the saved object without a re-fetch).
async_session: async_sessionmaker[AsyncSession] = async_sessionmaker(
    engine, expire_on_commit=False
)


async def init_db() -> None:
    """Create all tables. Dev convenience — replaced by Alembic migrations once the
    schema starts to evolve."""
    from invoices.db import models  # noqa: F401  -- import so tables register on Base.metadata

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
