from pydantic import BaseModel, field_validator, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from app.schemas.base import BaseResponse  # 导入全局标准响应模型


class UserCreate(BaseModel):
    """创建用户的参数模型（用于注册时补充用户信息）"""

    # 补充字段描述，优化接口文档可读性
    realname: str = Field(..., description="用户真实姓名（必填）")
    phone: Optional[str] = Field(None, description="用户手机号（11位数字，可选）")
    email: Optional[EmailStr] = Field(
        None, description="用户邮箱（符合邮箱格式，可选）"
    )

    @field_validator("phone")
    def validate_phone_format(cls, v: Optional[str]) -> Optional[str]:
        """校验手机号格式：非空时需为11位有效运营商号段"""
        if not v:
            return v  # 允许为空
        if len(v) != 11 or not v.isdigit():
            raise ValueError("手机号必须是11位数字")
        if not v.startswith(("13", "14", "15", "16", "17", "18", "19")):
            raise ValueError("手机号需为中国大陆有效号段（13/14/15/16/17/18/19开头）")
        return v


class UserUpdate(BaseModel):
    """更新用户的参数模型（所有字段可选，仅更新传入的非空字段）"""

    realname: Optional[str] = Field(None, description="用户真实姓名（可选更新）")
    phone: Optional[str] = Field(None, description="用户手机号（11位数字，可选更新）")
    email: Optional[EmailStr] = Field(
        None, description="用户邮箱（符合邮箱格式，可选更新）"
    )

    @field_validator("phone")
    def validate_phone_format(cls, v: Optional[str]) -> Optional[str]:
        """同UserCreate的手机号校验逻辑，保持一致性"""
        if not v:
            return v
        if len(v) != 11 or not v.isdigit():
            raise ValueError("手机号必须是11位数字")
        if not v.startswith(("13", "14", "15", "16", "17", "18", "19")):
            raise ValueError("手机号需为中国大陆有效号段（13/14/15/16/17/18/19开头）")
        return v


class UserResponse(BaseModel):
    """用户信息响应模型（返回给前端的单用户数据结构）"""

    id: int = Field(..., description="用户唯一ID")
    realname: Optional[str] = Field(None, description="用户真实姓名")
    phone: Optional[str] = Field(None, description="用户手机号")
    email: Optional[str] = Field(None, description="用户邮箱")
    login_id: int = Field(..., description="关联的登录账号ID")
    createtime: Optional[datetime] = Field(
        None, description="用户创建时间（格式：YYYY-MM-DD HH:MM:SS）"
    )

    class Config:
        from_attributes = True  # 支持从SQLAlchemy ORM对象直接解析
        json_encoders = {
            # 统一时间格式，避免前端解析差异
            datetime: lambda v: v.strftime("%Y-%m-%d %H:%M:%S") if v else None
        }


class UserListResponse(BaseModel):
    """用户列表响应模型（分页场景的用户列表数据结构）"""

    total: int = Field(..., description="用户总数")
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页显示条数")
    items: List[UserResponse] = Field(..., description="当前页的用户列表数据")


class UserDetailStandardResponse(BaseResponse[UserResponse]):
    """单用户信息的标准响应（BaseResponse + UserResponse）"""

    pass


class UserListStandardResponse(BaseResponse[UserListResponse]):
    """用户列表的标准响应（BaseResponse + UserListResponse）"""

    pass


class UserOperateResponse(BaseResponse[dict]):
    """用户操作（创建/更新/删除）的标准响应（BaseResponse + 空字典/简单数据）"""

    pass
