from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Any
from app.api.deps import get_db
from app.db.models.login import Login
from app.core.security import create_access_token
from app.schemas.base import BaseResponse  # 导入标准响应模型

router = APIRouter(prefix="/login", tags=["登录认证"])


@router.post("/", response_model=BaseResponse)
def user_login(username: str, password: str, db: Session = Depends(get_db)) -> Any:
    """用户登录（验证凭证，返回访问令牌）"""
    try:
        # 1. 查询用户
        user = db.query(Login).filter(Login.username == username).first()

        # 2. 验证用户存在性和密码
        if not user or not user.verify_password(password):
            return {"code": 401, "message": "用户名或密码错误", "data": None}

        # 3. 生成令牌
        access_token = create_access_token(user.id)

        # 4. 构造返回数据（标准格式）
        return {
            "code": 200,
            "message": "登录成功",
            "data": {
                "access_token": access_token,
                "token_type": "bearer",
                "user_id": user.id,
                "username": user.username,
                "role": user.role,
                "createtime": (
                    user.createtime.isoformat() if hasattr(user, "createtime") else None
                ),
            },
        }

    except Exception as e:
        # 捕获异常并返回标准错误格式
        return {"code": 500, "message": f"登录过程异常: {str(e)}", "data": None}
