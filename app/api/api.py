# app/api/api.py
from fastapi import APIRouter
from app.api.routes import user, login  # 导入拆分后的路由

router = APIRouter()

# 注册用户接口：/user
router.include_router(user.router, prefix="")

# 登录接口：/login
router.include_router(login.router, prefix="")
