"""
Alembic 环境配置（异步支持）

配置 Alembic 使用 SQLAlchemy 异步引擎进行数据库迁移
"""
import asyncio
import os
import sys
from logging.config import fileConfig

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import async_engine_from_config

from alembic import context

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# 导入模型和配置
from email_service.config import settings
from email_service.models.base import Base

# 导入所有模型以确保它们被注册到 Base.metadata
from email_service.models.template import EmailTemplate
from email_service.models.email import EmailMessage, EmailStatus
from email_service.models.sending_record import SendingRecord, SendingStatus
from email_service.models.tracking import TrackingEvent, TrackingLink, TrackingEventType
from email_service.models.subscription import Subscription, SubscriptionType

# Alembic Config 对象
config = context.config

# 解释 Python 日志配置文件
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# 设置 target_metadata
target_metadata = Base.metadata

# 从环境变量获取数据库 URL
database_url = settings.database.url
if database_url.startswith('postgresql://'):
    # Alembic 需要标准的 postgresql:// URL（不带 asyncpg）
    database_url = database_url
elif database_url.startswith('postgresql+asyncpg://'):
    # 移除 asyncpg 驱动
    database_url = database_url.replace('postgresql+asyncpg://', 'postgresql://')

config.set_main_option('sqlalchemy.url', database_url)


def run_migrations_offline() -> None:
    """
    Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.
    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        compare_server_default=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    """运行迁移的辅助函数"""
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
        compare_server_default=True,
    )

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """
    在异步模式下运行迁移
    
    使用 SQLAlchemy 异步引擎
    """
    # 创建异步引擎配置
    configuration = config.get_section(config.config_ini_section)
    configuration["sqlalchemy.url"] = database_url
    
    # 创建异步引擎
    connectable = async_engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    """
    Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.
    """
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
