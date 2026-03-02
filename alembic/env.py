from logging.config import fileConfig

from sqlalchemy import engine_from_config
from sqlalchemy import pool

from alembic import context
from alembic.runtime.environment import EnvironmentContext

# 导入项目配置
from app.core.config import DATABASE_URL

# 导入公共 Base（所有模型共享的元数据）
from app.db.base import Base

# 类型注释解决 Pylance 警告
context: EnvironmentContext = context

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# 关键：使用公共 Base 的元数据（包含所有模型，包括 login 和 user）
target_metadata = Base.metadata  # 现在只需要这一行


def run_migrations_offline() -> None:
    url = DATABASE_URL
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        mysql_engine="InnoDB",
        mysql_charset="utf8mb4",
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        {"sqlalchemy.url": DATABASE_URL},
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            mysql_engine="InnoDB",
            mysql_charset="utf8mb4",
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
