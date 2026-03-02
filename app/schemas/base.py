from pydantic import BaseModel
from typing import Optional, Generic, TypeVar

# 泛型类型变量，支持任意业务数据类型
T = TypeVar("T")


class BaseResponse(BaseModel, Generic[T]):
    """全局标准响应模型：统一返回 code-message-data 格式"""

    code: int  # 状态码：200=成功，400=客户端错误，401=未认证，403=权限不足，404=资源不存在，500=服务端错误
    message: str  # 人类可读的提示信息
    data: Optional[T] = None  # 业务数据，成功时返回具体结构，失败时为None

    class Config:
        from_attributes = True  # 支持从ORM对象直接解析
        arbitrary_types_allowed = True  # 允许任意类型的数据（如datetime等）


# 常用状态码常量（方便引用，避免硬编码）
class ResponseCode:
    SUCCESS = 200  # 成功
    BAD_REQUEST = 400  # 客户端请求错误
    UNAUTHORIZED = 401  # 未认证（如登录失效）
    FORBIDDEN = 403  # 权限不足
    NOT_FOUND = 404  # 资源不存在
    INTERNAL_ERROR = 500  # 服务器内部错误
