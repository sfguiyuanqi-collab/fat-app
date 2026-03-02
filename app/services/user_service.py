from sqlalchemy.orm import Session
from typing import Optional, Dict, List

from app.db.models.user import User
from app.schemas.user import UserUpdate


class UserService:
    @staticmethod
    def get_by_login_id(login_id: int, db: Session) -> Optional[User]:
        """通过login_id查询用户"""
        return db.query(User).filter(User.login_id == login_id).first()

    @staticmethod
    def get_by_id(user_id: int, db: Session) -> Optional[User]:
        """通过用户ID查询用户（对应接口2）"""
        return db.query(User).filter(User.id == user_id).first()

    @staticmethod
    def get_multi(db: Session, skip: int = 0, limit: int = 10) -> List[User]:
        """分页查询所有用户（对应接口3）"""
        return db.query(User).offset(skip).limit(limit).all()

    @staticmethod
    def update_by_id(
        db: Session,
        user_id: int,
        update_data: UserUpdate,  # 使用UserUpdate模型接收更新数据
    ) -> User:
        """通过用户ID更新用户信息（对应接口4）"""
        user = UserService.get_by_id(user_id, db)
        if not user:
            raise ValueError(f"用户ID={user_id} 不存在")

        # 遍历更新数据，只更新非None的字段（exclude_unset=True排除未传入的字段）
        update_dict = update_data.model_dump(exclude_unset=True)
        for key, value in update_dict.items():
            if hasattr(user, key):  # 确保字段在User模型中存在，避免异常
                setattr(user, key, value)

        db.commit()
        db.refresh(user)  # 刷新数据，获取更新后的完整信息
        return user

    @staticmethod
    def update(
        db: Session,
        login_id: int,
        realname: Optional[str] = None,
        phone: Optional[str] = None,
        email: Optional[str] = None,
    ) -> Dict:
        """通过login_id更新用户信息（保留原有方法，兼容旧逻辑）"""
        user = UserService.get_by_login_id(login_id, db)
        if not user:
            raise ValueError(f"login_id={login_id} 对应的用户不存在")

        # 仅更新传入的非None字段
        if realname:
            user.realname = realname
        if phone:
            user.phone = phone
        if email:
            user.email = email

        db.commit()
        db.refresh(user)
        # 构造返回数据，包含用户核心信息
        return {
            "id": user.id,
            "realname": user.realname,
            "phone": user.phone,
            "email": user.email,
            "login_id": user.login_id,
            "createtime": (
                user.createtime.isoformat() if hasattr(user, "createtime") else None
            ),  # 补充createtime字段
        }

    @staticmethod
    def delete(db: Session, user_id: int) -> None:
        """通过用户ID删除用户（对应接口5）"""
        user = UserService.get_by_id(user_id, db)
        if not user:
            raise ValueError(f"用户ID={user_id} 不存在")

        db.delete(user)
        db.commit()
