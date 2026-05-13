"""
微信认证服务模块

处理微信小程序的登录流程：
1. 小程序调用 wx.login() 获取临时 code
2. 后端用 code 换取 openid 和 session_key
3. 查找或创建用户，返回 JWT Token

微信官方文档：https://developers.weixin.qq.com/miniprogram/dev/OpenApiDoc/user-login/code2Session.html
"""

import httpx
import jwt
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone

from config import settings
from models.user import User


async def code_to_openid(code: str) -> dict:
    """
    使用微信小程序 code 换取 openid 和 session_key

    调用微信官方接口 code2Session：
    GET https://api.weixin.qq.com/sns/jscode2session?appid=APPID&secret=SECRET&js_code=CODE&grant_type=authorization_code

    返回 {
        "openid": "用户唯一标识",
        "session_key": "会话密钥",
        "unionid": "用户在开放平台的唯一标识（可选）"
    }
    """
    url = "https://api.weixin.qq.com/sns/jscode2session"
    params = {
        "appid": settings.wechat_appid,
        "secret": settings.wechat_secret,
        "js_code": code,
        "grant_type": "authorization_code",
    }
    async with httpx.AsyncClient() as client:
        resp = await client.get(url, params=params)
        data = resp.json()

    # errcode 为 0 表示请求成功
    if data.get("errcode", 0) != 0:
        raise ValueError(f"微信登录失败: {data.get('errmsg', '未知错误')}")

    return data


def get_or_create_user(db: Session, openid: str) -> User:
    """
    根据 openid 查找用户，不存在则创建新用户

    每个微信用户在小程序中有一个唯一的 openid，
    首次登录时自动创建用户记录，后续登录直接返回已有记录。
    """
    user = db.query(User).filter(User.openid == openid).first()
    if user is None:
        user = User(openid=openid)
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


def create_jwt_token(user_id: int) -> str:
    """
    生成 JWT (JSON Web Token)

    JWT 包含：
    - sub: 用户 ID
    - exp: 过期时间
    - iat: 签发时间

    客户端在后续请求中通过 Authorization: Bearer <token> 头携带此令牌，
    服务端通过验证 JWT 来识别用户身份，无需每次请求都查询数据库。
    """
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "exp": now + timedelta(minutes=settings.jwt_expire_minutes),
        "iat": now,
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_jwt_token(token: str) -> int:
    """
    解析 JWT Token，返回用户 ID

    如果 token 过期或无效，抛出异常
    """
    payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    return int(payload["sub"])
