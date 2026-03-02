# app/db/models/login.py
from sqlalchemy import Integer, String, DateTime
from sqlalchemy.orm import relationship, Mapped, mapped_column
import datetime

from app.db.base import Base
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class Login(Base):
    __tablename__ = "login"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True, comment="登录ID"
    )
    username: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, comment="登录用户名"
    )
    password: Mapped[str] = mapped_column(
        String(128), nullable=False, comment="加密密码"
    )
    role: Mapped[int] = mapped_column(
        Integer, default=2, comment="1-管理员，2-普通用户"
    )
    createtime: Mapped[datetime.datetime] = mapped_column(
        DateTime, default=datetime.datetime.now, comment="创建时间"
    )

    user = relationship(
        "app.db.models.user.User",
        back_populates="login",
        uselist=False,
        cascade="all, delete-orphan",
    )

    def set_password(self, password: str) -> None:
        self.password = pwd_context.hash(password)

    def verify_password(self, password: str) -> bool:
        return pwd_context.verify(password, self.password)

    def __repr__(self) -> str:
        return f"<Login(id={self.id}, username={self.username})>"
