from fastapi import APIRouter, Depends, Path
from sqlalchemy.orm import Session
from typing import Optional

from app.db.models.user import User
from app.api.deps import get_db
from app.services.login_service import LoginService
from app.services.user_service import UserService
from app.schemas.user import (
    UserCreate,
    UserResponse,
    UserUpdate,
    UserDetailStandardResponse,
    UserListStandardResponse,
    UserOperateResponse,
    UserListResponse,
)
from app.schemas.base import ResponseCode


router = APIRouter(prefix="/users", tags=["用户管理"])


# 接口1：创建用户（注册）→ 优化路径：POST /users
@router.post("/", response_model=UserOperateResponse)
def create_user(
    username: str,
    password: str,
    role: int = 2,
    user_info: Optional[UserCreate] = None,
    db: Session = Depends(get_db),
) -> UserOperateResponse:
    """创建用户账号（含登录信息和用户详情）"""
    result = LoginService.create(db, username, password, role, user_info)
    return UserOperateResponse(
        code=result["code"], message=result["message"], data=result["data"]
    )


# 接口2：查询单个用户（通过ID）
@router.get("/{user_id}", response_model=UserDetailStandardResponse)
def get_user(
    user_id: int = Path(..., ge=1, description="用户ID"),
    db: Session = Depends(get_db),
) -> UserDetailStandardResponse:
    """通过用户ID查询单个用户详情"""
    user = UserService.get_by_id(user_id, db)
    if not user:
        return UserDetailStandardResponse(
            code=ResponseCode.NOT_FOUND, message="用户不存在", data=None
        )
    user_data = UserResponse.model_validate(user)
    return UserDetailStandardResponse(
        code=ResponseCode.SUCCESS, message="查询用户成功", data=user_data
    )


# 接口3：查询所有用户（分页）
@router.get("/", response_model=UserListStandardResponse)
def get_all_users(
    page: int = 1,
    page_size: int = 10,
    db: Session = Depends(get_db),
) -> UserListStandardResponse:
    """分页查询用户列表，返回总数和当前页数据"""
    skip = (page - 1) * page_size
    users = UserService.get_multi(db, skip=skip, limit=page_size)
    total = db.query(User).count()

    user_items = [UserResponse.model_validate(u) for u in users]
    user_list_data = UserListResponse(
        total=total, page=page, page_size=page_size, items=user_items
    )

    return UserListStandardResponse(
        code=ResponseCode.SUCCESS, message="查询用户列表成功", data=user_list_data
    )


# 接口4：更新用户信息
@router.put("/{user_id}", response_model=UserDetailStandardResponse)
def update_user(
    user_id: int = Path(..., ge=1, description="用户ID"),
    update_data: Optional[UserUpdate] = None,
    db: Session = Depends(get_db),
) -> UserDetailStandardResponse:
    """通过用户ID更新用户信息（支持部分字段更新）"""
    try:
        if not update_data:
            return UserDetailStandardResponse(
                code=ResponseCode.BAD_REQUEST,
                message="更新数据不能为空，请传入至少一个待更新字段",
                data=None,
            )

        result = UserService.update_by_id(db, user_id, update_data)
        if isinstance(result, dict):
            user_data = (
                UserResponse.model_validate(result["data"]) if result["data"] else None
            )
            return UserDetailStandardResponse(
                code=result["code"], message=result["message"], data=user_data
            )

        updated_user = UserResponse.model_validate(result)
        return UserDetailStandardResponse(
            code=ResponseCode.SUCCESS, message="用户信息更新成功", data=updated_user
        )

    except ValueError as e:
        return UserDetailStandardResponse(
            code=ResponseCode.BAD_REQUEST, message=str(e), data=None
        )


# 接口5：删除用户 
@router.delete("/{user_id}", response_model=UserOperateResponse)
def delete_user(
    user_id: int = Path(..., ge=1, description="用户ID"), db: Session = Depends(get_db)
) -> UserOperateResponse:
    """通过用户ID删除用户（软删除/硬删除取决于服务层实现）"""
    try:
        UserService.delete(db, user_id)
        return UserOperateResponse(
            code=ResponseCode.SUCCESS, message=f"用户 {user_id} 已删除", data=None
        )
    except ValueError as e:
        return UserOperateResponse(
            code=ResponseCode.BAD_REQUEST, message=str(e), data=None
        )
