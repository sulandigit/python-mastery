"""
数据库连接管理

使用 SQLAlchemy 异步引擎和会话管理
"""
import logging
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncEngine,
    AsyncSession,
    async_sessionmaker
)
from sqlalchemy.pool import NullPool, QueuePool

from email_service.config import settings
from email_service.models.base import Base


logger = logging.getLogger(__name__)


# 全局异步引擎
_engine: AsyncEngine = None
_session_factory: async_sessionmaker = None


def get_engine() -> AsyncEngine:
    """
    获取全局数据库引擎
    
    Returns:
        AsyncEngine: SQLAlchemy 异步引擎
    """
    global _engine
    
    if _engine is None:
        # 将 postgresql:// 转换为 postgresql+asyncpg://
        database_url = settings.database.url
        if database_url.startswith('postgresql://'):
            database_url = database_url.replace('postgresql://', 'postgresql+asyncpg://', 1)
        elif not database_url.startswith('postgresql+asyncpg://'):
            logger.warning(f"Database URL should use asyncpg driver: {database_url}")
        
        # 创建异步引擎
        _engine = create_async_engine(
            database_url,
            echo=settings.app.debug,  # 开发模式下打印 SQL
            pool_size=settings.database.pool_size,
            max_overflow=settings.database.max_overflow,
            poolclass=QueuePool,
            pool_pre_ping=True,  # 检测连接是否有效
            pool_recycle=3600,  # 1 小时后回收连接
        )
        
        logger.info(f"Database engine created: {database_url.split('@')[-1]}")
    
    return _engine


def get_session_factory() -> async_sessionmaker:
    """
    获取会话工厂
    
    Returns:
        async_sessionmaker: 异步会话工厂
    """
    global _session_factory
    
    if _session_factory is None:
        engine = get_engine()
        _session_factory = async_sessionmaker(
            engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autocommit=False,
            autoflush=False
        )
        
        logger.info("Session factory created")
    
    return _session_factory


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """
    获取数据库会话（依赖注入使用）
    
    Yields:
        AsyncSession: 异步数据库会话
        
    Example:
        @app.get("/endpoint")
        async def endpoint(session: AsyncSession = Depends(get_session)):
            result = await session.execute(select(Model))
            return result.scalars().all()
    """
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


async def init_database():
    """
    初始化数据库（创建所有表）
    
    注意: 生产环境应使用 Alembic 迁移，此函数仅用于开发/测试
    """
    engine = get_engine()
    
    async with engine.begin() as conn:
        # 导入所有模型以确保它们被注册
        from email_service.models.template import EmailTemplate
        from email_service.models.email import EmailMessage
        from email_service.models.sending_record import SendingRecord
        from email_service.models.tracking import TrackingEvent, TrackingLink
        from email_service.models.subscription import Subscription
        
        # 创建所有表
        await conn.run_sync(Base.metadata.create_all)
        logger.info("Database tables created")


async def close_database():
    """关闭数据库连接"""
    global _engine, _session_factory
    
    if _engine:
        await _engine.dispose()
        _engine = None
        _session_factory = None
        logger.info("Database connection closed")


async def check_database_connection() -> bool:
    """
    检查数据库连接是否正常
    
    Returns:
        bool: 连接是否成功
    """
    try:
        engine = get_engine()
        async with engine.connect() as conn:
            await conn.execute("SELECT 1")
        logger.info("Database connection check: OK")
        return True
    except Exception as e:
        logger.error(f"Database connection check failed: {e}")
        return False
