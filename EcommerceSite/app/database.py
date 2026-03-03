from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.config import get_settings

# Lazy initialization
engine = None
AsyncSessionLocal = None


class Base(DeclarativeBase):
    """Base class for all database models."""
    pass


def get_engine():
    """Get or create the async database engine."""
    global engine
    if engine is None:
        settings = get_settings()
        engine = create_async_engine(
            settings.db_url_async,
            echo=settings.debug,
            future=True
        )
    return engine


def get_session_factory():
    """Get or create the async session factory."""
    global AsyncSessionLocal
    if AsyncSessionLocal is None:
        AsyncSessionLocal = async_sessionmaker(
            get_engine(),
            class_=AsyncSession,
            expire_on_commit=False
        )
    return AsyncSessionLocal


async def get_db():
    """Dependency to get database session."""
    session_factory = get_session_factory()
    async with session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def create_tables():
    """Create all database tables."""
    engine = get_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)