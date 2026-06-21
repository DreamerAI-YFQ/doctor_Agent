from typing import AsyncGenerator
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from app.config import settings

# 生产环境配置：使用连接池
engine = create_async_engine(
    settings.database_url,
    echo=False,
    # 连接池配置（高并发优化）
    pool_size=20,              # 常驻连接数：20个
    max_overflow=30,           # 额外连接数：30个（总共50个）
    pool_timeout=30,           # 等待连接超时：30秒
    pool_recycle=3600,         # 连接回收时间：1小时
    pool_pre_ping=True,        # 使用前检查连接是否有效
    future=True,
)

async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


@asynccontextmanager
async def get_db_context() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
