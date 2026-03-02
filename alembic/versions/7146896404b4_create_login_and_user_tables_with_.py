"""create login and user tables with shared base

Revision ID: 7146896404b4
Revises:
Create Date: 2025-08-08 14:44:14.797541

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision: str = "7146896404b4"
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema: 创建login和user表"""
    # 1. 如果存在旧表，先删除（可选，根据实际情况）
    # op.drop_table('web_url')  # 若不需要此表可保留删除操作
    # op.drop_table('login')    # 清除旧的login表（如有）

    # 2. 创建新的login表
    op.create_table(
        "login",
        sa.Column(
            "id", sa.Integer(), autoincrement=True, nullable=False, comment="记录ID"
        ),
        sa.Column(
            "username",
            mysql.VARCHAR(length=255),
            unique=True,
            nullable=False,
            comment="登录用户名",
        ),
        sa.Column(
            "password", mysql.TEXT(), nullable=False, comment="登录密码（加密后）"
        ),
        sa.Column(
            "role", sa.Integer(), default=2, comment="用户角色，1-管理员，2-普通用户"
        ),
        sa.Column(
            "createtime",
            sa.DateTime(),
            server_default=sa.text("now()"),
            comment="记录创建时间",
        ),
        sa.PrimaryKeyConstraint("id"),
        mysql_charset="utf8mb4",
        mysql_engine="InnoDB",
    )

    # 3. 创建user表（包含外键关联login表）
    op.create_table(
        "user",
        sa.Column(
            "id", sa.Integer(), autoincrement=True, nullable=False, comment="用户信息ID"
        ),
        sa.Column("login_id", sa.Integer(), nullable=False, comment="关联的登录账号ID"),
        sa.Column("realname", sa.String(50), nullable=True, comment="真实姓名"),
        sa.Column("phone", sa.String(20), unique=True, nullable=True, comment="手机号"),
        sa.Column("email", sa.String(100), unique=True, nullable=True, comment="邮箱"),
        sa.Column(
            "updatetime",
            sa.DateTime(),
            server_default=sa.text("now()"),
            onupdate=sa.text("now()"),
            comment="更新时间",
        ),
        # 外键关联login表的id，级联删除
        sa.ForeignKeyConstraint(["login_id"], ["login.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("login_id"),  # 确保一对一关联
        mysql_charset="utf8mb4",
        mysql_engine="InnoDB",
    )


def downgrade() -> None:
    """Downgrade schema: 删除创建的表"""
    # 先删除依赖表（user依赖login）
    op.drop_table("user")
    op.drop_table("login")
    # 如需恢复旧表，可保留以下代码
    # op.create_table('login', ...)  # 旧表结构
    # op.create_table('web_url', ...)  # 旧表结构
