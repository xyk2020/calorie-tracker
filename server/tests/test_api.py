"""
API 端点 — 冒烟测试

测试所有 API 端点是否能正常响应。
由于需要认证，测试分为：
- 公开端点（不需要 Token）
- 受保护端点（需要 JWT Token，模拟微信 code2session）
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from unittest.mock import patch, AsyncMock


class TestPublicEndpoints:
    """公开端点测试（无需认证）"""

    def test_root_endpoint(self, client):
        """GET / 返回 API 基本信息"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "CalorieTracker API"
        assert data["version"] == "1.0.0"

    def test_health_endpoint(self, client):
        """GET /health 返回健康状态"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}

    def test_docs_accessible(self, client):
        """Swagger 文档页面可访问"""
        response = client.get("/docs")
        assert response.status_code == 200

    def test_openapi_json(self, client):
        """OpenAPI JSON Schema 可访问"""
        response = client.get("/openapi.json")
        assert response.status_code == 200
        data = response.json()
        # 验证基本结构
        assert "paths" in data
        assert "info" in data
        assert data["info"]["title"] == "CalorieTracker API"

    def test_login_without_code(self, client):
        """POST /api/auth/login 需要 code 参数"""
        response = client.post("/api/auth/login", json={})
        # 空 code 调用微信接口会失败，返回 422（Pydantic 校验失败）
        assert response.status_code == 422


class TestProtectedEndpoints:
    """受保护端点测试（需要认证）"""

    def test_profile_without_token(self, client):
        """无 Token 访问 /api/user/profile 返回 401"""
        response = client.get("/api/user/profile")
        assert response.status_code == 401

    def test_daily_summary_without_token(self, client):
        """无 Token 访问 /api/user/daily-summary 返回 401"""
        response = client.get("/api/user/daily-summary")
        assert response.status_code == 401

    def test_diet_records_without_token(self, client):
        """无 Token 访问 /api/diet/records 返回 401"""
        response = client.get("/api/diet/records", params={"record_date": "2026-05-12"})
        assert response.status_code == 401

    def test_exercise_records_without_token(self, client):
        """无 Token 访问 /api/exercise/records 返回 401"""
        response = client.get("/api/exercise/records", params={"record_date": "2026-05-12"})
        assert response.status_code == 401

    def test_weight_records_without_token(self, client):
        """无 Token 访问 /api/weight/records 返回 401"""
        response = client.get("/api/weight/records")
        assert response.status_code == 401

    def test_food_search_without_token(self, client):
        """无 Token 访问 /api/foods/search 返回 401"""
        response = client.get("/api/foods/search", params={"keyword": "米饭"})
        assert response.status_code == 401

    def test_exercise_search_without_token(self, client):
        """无 Token 访问 /api/exercises/search 返回 401"""
        response = client.get("/api/exercises/search", params={"keyword": "跑步"})
        assert response.status_code == 401

    def test_analysis_weekly_without_token(self, client):
        """无 Token 访问 /api/analysis/weekly 返回 401"""
        response = client.get("/api/analysis/weekly", params={"week_start": "2026-05-11"})
        assert response.status_code == 401


class TestAPIPaths:
    """验证所有 API 路径在 OpenAPI Schema 中存在"""

    EXPECTED_PATHS = [
        "/api/auth/login",
        "/api/user/profile",
        "/api/user/daily-summary",
        "/api/foods/search",
        "/api/foods/{food_id}",
        "/api/foods/custom",
        "/api/diet/records",
        "/api/diet/records/{record_id}",
        "/api/exercises/search",
        "/api/exercises/{exercise_id}",
        "/api/exercise/records",
        "/api/exercise/records/{record_id}",
        "/api/weight/records",
        "/api/weight/records/{record_id}",
        "/api/analysis/weekly",
        "/api/analysis/trend",
    ]

    def test_all_paths_registered(self, client):
        """所有预期的 API 路径都已注册"""
        response = client.get("/openapi.json")
        paths = response.json()["paths"]
        for expected in self.EXPECTED_PATHS:
            assert expected in paths, f"路径 {expected} 未注册"


class TestLoginFlow:
    """微信登录完整流程集成测试"""

    @patch("routers.auth.code_to_openid", new_callable=AsyncMock)
    def test_login_creates_user_and_returns_token(self, mock_code_to_openid, client):
        """
        模拟微信登录：用 mock 的 openid 换 JWT Token

        这个测试模拟了完整的登录流程：
        1. 小程序传来 code
        2. 后端调用微信接口换取 openid（mock）
        3. 创建新用户并返回 JWT Token
        """
        # Mock 微信接口返回值
        mock_code_to_openid.return_value = {
            "openid": "test_openid_abc123",
            "session_key": "test_session_key",
        }

        # 发送登录请求
        response = client.post("/api/auth/login", json={"code": "test_code"})

        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert data["token_type"] == "bearer"
        assert isinstance(data["user_id"], int)
        assert len(data["access_token"]) > 0

    @patch("routers.auth.code_to_openid", new_callable=AsyncMock)
    def test_login_twice_same_user(self, mock_code_to_openid, client):
        """
        同一个微信用户登录两次，应返回同一个 user_id

        验证 get_or_create_user 逻辑：第二次登录不会创建新用户。
        """
        mock_code_to_openid.return_value = {
            "openid": "test_openid_same_user",
            "session_key": "test_session_key",
        }

        # 第一次登录
        res1 = client.post("/api/auth/login", json={"code": "test_code"})
        user_id_1 = res1.json()["user_id"]

        # 第二次登录
        res2 = client.post("/api/auth/login", json={"code": "test_code"})
        user_id_2 = res2.json()["user_id"]

        assert user_id_1 == user_id_2, "同一 openid 登录两次，user_id 应相同"

    @patch("routers.auth.code_to_openid", new_callable=AsyncMock)
    def test_login_wechat_error(self, mock_code_to_openid, client):
        """微信接口返回错误时，登录应返回 400"""
        mock_code_to_openid.side_effect = ValueError("微信登录失败: invalid code")

        response = client.post("/api/auth/login", json={"code": "invalid_code"})
        assert response.status_code == 400, "微信接口报错时应返回 400"
