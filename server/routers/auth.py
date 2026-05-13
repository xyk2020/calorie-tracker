"""
认证相关 API 路由

提供微信小程序登录功能：
- POST /api/auth/login：用微信 code 换取 JWT Token
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from config import settings
from schemas.user import LoginRequest, TokenResponse
from services.auth import code_to_openid, get_or_create_user, create_jwt_token

router = APIRouter(prefix="/api/auth", tags=["认证"])


@router.post("/dev-login", response_model=TokenResponse)
def dev_login(db: Session = Depends(get_db)):
    """
    本地开发专用登录（无需微信 code）

    仅在 DEBUG 模式下可用，创建一个固定 openid 的测试用户。
    生产环境应关闭此接口。
    """
    if not settings.debug:
        raise HTTPException(status_code=403, detail="仅开发环境可用")

    # 使用固定 openid 创建/查找测试用户
    test_openid = "dev_test_user_001"
    user = get_or_create_user(db, test_openid)
    token = create_jwt_token(user.id)
    return TokenResponse(access_token=token, user_id=user.id)


@router.post("/login", response_model=TokenResponse)
async def login(req: LoginRequest, db: Session = Depends(get_db)):
    """
    微信小程序登录

    流程：
    1. 接收小程序端传来的临时 code（wx.login() 获取）
    2. 调用微信接口用 code 换取 openid
    3. 根据 openid 查找或创建用户
    4. 生成 JWT Token 返回给客户端

    客户端收到 token 后应存储在本地，
    后续请求在 Authorization 头中携带：Bearer <token>
    """
    # Step 1: code → openid
    try:
        wx_data = await code_to_openid(req.code)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    openid = wx_data.get("openid")
    if not openid:
        raise HTTPException(status_code=400, detail="微信登录失败：未能获取openid")

    # Step 2: 查找或创建用户
    user = get_or_create_user(db, openid)

    # Step 3: 生成 JWT
    token = create_jwt_token(user.id)

    return TokenResponse(access_token=token, user_id=user.id)
