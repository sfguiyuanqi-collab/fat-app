from sqlalchemy import Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship, Mapped, mapped_column
from sqlalchemy.sql import func
from typing import Optional
import datetime

from app.db.base import Base


class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True, comment="用户ID"
    )
    login_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("login.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        comment="关联的登录ID",
    )
    realname: Mapped[Optional[str]] = mapped_column(String(50), comment="真实姓名")
    phone: Mapped[Optional[str]] = mapped_column(
        String(20), unique=True, comment="手机号"
    )
    email: Mapped[Optional[str]] = mapped_column(
        String(100), unique=True, comment="邮箱"
    )
    # 优化：使用SQL函数生成当前时间，更适配数据库层
    createtime: Mapped[datetime.datetime] = mapped_column(
        DateTime,
        default=func.now(),  # 改为func.now()，由数据库生成时间（更可靠）
        server_default=func.now(),  # 新增：确保数据库表默认值生效
        comment="创建时间",
    )

    # 关联Login表（反向关联）
    login = relationship(
        "app.db.models.login.Login", back_populates="user", uselist=False
    )

    def __repr__(self) -> str:
        return (
            f"<User(id={self.id}, realname={self.realname}, login_id={self.login_id})>"
        )
