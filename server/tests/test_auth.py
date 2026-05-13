"""
认证服务模块 — 单元测试

测试 JWT Token 的生成和解码。
微信 code2session 调用需要真实网络和 AppID，在集成测试中覆盖。
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from services.auth import create_jwt_token, decode_jwt_token


class TestJWTToken:
    """JWT Token 生成和解码测试"""

    def test_create_and_decode_token(self):
        """生成的 Token 应该能正确解码回原始 user_id"""
        token = create_jwt_token(user_id=42)
        user_id = decode_jwt_token(token)
        assert user_id == 42

    def test_token_is_string(self):
        """Token 应该是一个非空字符串"""
        token = create_jwt_token(user_id=1)
        assert isinstance(token, str)
        assert len(token) > 0

    def test_token_contains_segments(self):
        """JWT Token 应包含 3 段（header.payload.signature）"""
        token = create_jwt_token(user_id=1)
        segments = token.split(".")
        assert len(segments) == 3

    def test_different_users_different_tokens(self):
        """不同用户的 Token 应不同"""
        token1 = create_jwt_token(user_id=1)
        token2 = create_jwt_token(user_id=2)
        assert token1 != token2

    def test_decode_invalid_token_raises(self):
        """解码无效 Token 应抛出异常"""
        with pytest.raises(Exception):
            decode_jwt_token("not.a.valid.token")

    def test_decode_unsigned_token_raises(self):
        """解码无签名的 Token 应抛出异常"""
        import jwt
        import base64, json

        # 创建一个无签名的假 token
        fake_header = base64.urlsafe_b64encode(json.dumps({"alg": "none"}).encode()).decode().rstrip("=")
        fake_payload = base64.urlsafe_b64encode(json.dumps({"sub": "1"}).encode()).decode().rstrip("=")
        fake_token = f"{fake_header}.{fake_payload}."

        with pytest.raises(Exception):
            decode_jwt_token(fake_token)

    def test_large_user_id(self):
        """大 user_id 应能正确编解码"""
        token = create_jwt_token(user_id=9999999)
        user_id = decode_jwt_token(token)
        assert user_id == 9999999
