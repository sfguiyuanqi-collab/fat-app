# app/schemas/login.py
from pydantic import BaseModel
from typing import Optional, Dict

from app.schemas.user import UserResponse


class LoginResponse(BaseModel):
    """登录账号响应模型（含关联用户信息）"""

    login: Dict[str, str | int]
    user: Optional[UserResponse] = None

    class Config:
        from_attributes = True
