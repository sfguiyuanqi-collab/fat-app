from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from contextlib import contextmanager
from app.core.config import DATABASE_URL

# 创建数据库引擎（连接数据库的核心对象）
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,  # 连接前检查有效性，避免连接失效
    pool_recycle=3600,  # 1小时后回收连接，避免长时间闲置被断开
)

# 会话工厂（用于创建会话实例）
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,  # 关闭自动提交，需手动commit()
    autoflush=False,  # 关闭自动刷新，避免未提交的修改影响查询
)


@contextmanager
def get_session():
    """
    数据库会话上下文管理器
    用法：with get_session() as session: 操作数据库
    自动处理会话的创建、提交、回滚和关闭
    """
    session = SessionLocal()
    try:
        yield session  # 提供会话给调用者使用
        session.commit()  # 无异常则提交事务
    except Exception as e:
        session.rollback()  # 有异常则回滚
        raise e  # 抛出异常让上层处理
    finally:
        session.close()  # 无论成功失败都关闭会话
