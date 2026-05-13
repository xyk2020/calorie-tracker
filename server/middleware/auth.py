"""
JWT 认证中间件

在需要登录的 API 上使用 get_current_user 依赖注入，
自动从请求头中解析 JWT Token 并获取当前用户。

使用方式（在路由函数中）：
    @router.get("/profile")
    def get_profile(user: User = Depends(get_current_user)):
        ...
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from services.auth import decode_jwt_token
from models.user import User
from database import get_db

# HTTPBearer 会从 Authorization: Bearer <token> 请求头中提取 Token
security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    """
    从 JWT Token 中解析用户 ID，查询用户并返回 User 对象

    如果 Token 无效/过期/用户不存在，返回 401 未授权错误。
    调用此函数的 API 会自动获得认证保护。
    """
    token = credentials.credentials
    try:
        user_id = decode_jwt_token(token)
    except Exception:
        # Token 解析失败（过期、被篡改、密钥不匹配等）
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="登录已过期，请重新登录",
        )

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在",
        )

    return user
