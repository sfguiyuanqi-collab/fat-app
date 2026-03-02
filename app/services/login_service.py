from sqlalchemy.orm import Session
from typing import Dict, Optional

from app.db.models.login import Login
from app.db.models.user import User
from app.schemas.user import UserCreate
from app.schemas.base import ResponseCode


class LoginService:
    # 定义最大注册人数常量
    MAX_REGISTER_LIMIT = 200

    @staticmethod
    def create(
        db: Session,
        username: str,
        password: str,
        role: int = 2,
        user_info: Optional[UserCreate] = None,
    ) -> Dict:
        """创建登录账号并同步创建用户信息（事务控制），返回 code-message-data 标准格式"""
        try:
            # ------------------------------
            # 新增：1. 注册人数限制校验（优先拦截，减少后续无效操作）
            # ------------------------------
            # 统计已注册用户总数（以User表为准，因每个注册用户对应一条User记录）
            registered_count = db.query(User).count()
            if registered_count >= LoginService.MAX_REGISTER_LIMIT:
                return {
                    "code": ResponseCode.BAD_REQUEST,
                    "message": f"注册人数已达上限（{LoginService.MAX_REGISTER_LIMIT}人），暂不支持新用户注册",
                    "data": None,
                }

            existing_login = db.query(Login).filter(Login.username == username).first()
            if existing_login:
                return {
                    "code": ResponseCode.BAD_REQUEST,
                    "message": f"用户名 '{username}' 已存在，无法重复创建",
                    "data": None,
                }

            # 2. 创建Login记录（暂存获取ID用于关联User）
            login = Login(username=username, role=role)
            login.set_password(password)  # 调用模型中密码加密方法
            db.add(login)
            db.flush()  # 不提交事务，仅获取login.id

            # 3. 同步创建User记录（若传入用户信息）
            user_detail = None
            if user_info:
                user = User(
                    login_id=login.id,
                    realname=user_info.realname,
                    phone=user_info.phone,
                    email=user_info.email,
                    # 若User模型有createtime（默认值如func.now()），无需手动传值
                )
                db.add(user)
                db.flush()

                # 构造User数据（适配前端响应模型）
                user_detail = {
                    "id": user.id,
                    "realname": user.realname,
                    "phone": user.phone,
                    "email": user.email,
                    "login_id": user.login_id,
                    "createtime": (
                        user.createtime.isoformat()
                        if hasattr(user, "createtime")
                        else None
                    ),
                }

            # 4. 提交事务并刷新数据
            db.commit()
            db.refresh(login)  # 获取数据库自动生成的字段（如createtime）

            # 5. 构造Login数据
            login_detail = {
                "id": login.id,
                "username": login.username,
                "role": login.role,
                "createtime": login.createtime.isoformat(),
            }

            # 6. 成功：返回标准格式结果
            return {
                "code": ResponseCode.SUCCESS,
                "message": "登录账号及关联用户信息创建成功",
                "data": {"login": login_detail, "user": user_detail},
            }

        except Exception as e:
            # 异常：回滚事务+返回错误格式
            db.rollback()
            return {
                "code": ResponseCode.INTERNAL_ERROR,
                "message": f"创建登录账号失败: {str(e)}",
                "data": None,
            }
