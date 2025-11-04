import asyncpg
from typing import AsyncGenerator
from app.config import settings

async_pool = None

async def init_db():
    """Initialize database connection pool."""
    global async_pool
    # Convert postgresql:// URL to asyncpg format if needed
    db_url = settings.database_url.replace("postgresql://", "postgres://")
    async_pool = await asyncpg.create_pool(
        db_url,
        min_size=2,
        max_size=10
    )
    print("Database connection pool created")

async def get_db() -> AsyncGenerator[asyncpg.Connection, None]:
    """Get database connection from pool."""
    async with async_pool.acquire() as connection:
        yield connection

async def close_db():
    """Close database connection pool."""
    if async_pool:
        await async_pool.close()

