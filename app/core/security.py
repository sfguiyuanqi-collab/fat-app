from datetime import datetime, timedelta
from typing import Any, Union, Optional
from jose import jwt, JWTError
from passlib.context import CryptContext

# 配置
SECRET_KEY = "your-secret-key-keep-it-safe-and-long-enough-for-production"  # 生产环境需更换为安全的随机密钥
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30  # 访问令牌有效期30分钟
REFRESH_TOKEN_EXPIRE_DAYS = 7  # 刷新令牌有效期7天

# 密码加密上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def create_access_token(
    subject: Union[str, Any], expires_delta: Optional[timedelta] = None
) -> str:
    """
    创建访问令牌

    Args:
        subject: 令牌主题，通常是用户ID
        expires_delta: 过期时间差， None则使用默认值

    Returns:
        生成的JWT令牌
    """
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode = {"exp": expire, "sub": str(subject), "type": "access"}
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def create_refresh_token(
    subject: Union[str, Any], expires_delta: Optional[timedelta] = None
) -> str:
    """
    创建刷新令牌（有效期更长）

    Args:
        subject: 令牌主题，通常是用户ID
        expires_delta: 过期时间差， None则使用默认值

    Returns:
        生成的JWT刷新令牌
    """
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)

    to_encode = {"exp": expire, "sub": str(subject), "type": "refresh"}
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    验证密码是否匹配

    Args:
        plain_password: 明文密码
        hashed_password: 加密后的密码

    Returns:
        密码是否匹配
    """
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """
    对密码进行加密

    Args:
        password: 明文密码

    Returns:
        加密后的密码
    """
    return pwd_context.hash(password)


def decode_token(token: str) -> dict:
    """
    解析令牌并验证

    Args:
        token: JWT令牌字符串

    Returns:
        令牌中的 payload 数据

    Raises:
        JWTError: 令牌无效或已过期
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        raise ValueError("无效的令牌或令牌已过期")


def get_current_user_id(token: str) -> int:
    """
    从令牌中获取当前用户ID

    Args:
        token: JWT令牌字符串

    Returns:
        用户ID
    """
    payload = decode_token(token)
    user_id = payload.get("sub")
    if not user_id:
        raise ValueError("令牌中不包含用户信息")
    return int(user_id)
