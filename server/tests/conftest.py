"""
测试配置 & 共享固件

为所有测试模块提供共享的测试配置。
使用 SQLite 内存数据库 + FastAPI TestClient，隔离测试环境。
"""

import sys
import os

# 确保 server 目录在 sys.path 中
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# ===== 重要：在导入 database 之前设置环境变量 =====
# 覆盖数据库 URL 为 SQLite 内存数据库，避免连接真实 MySQL
os.environ["DB_HOST"] = "localhost"
os.environ["DB_NAME"] = ":memory:"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

# 使用 SQLite 内存数据库，无需外部 MySQL
TEST_DATABASE_URL = "sqlite:///:memory:"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

# 导入 Base 和所有模型（确保表注册到 Base.metadata）
from database import Base
import models.user
import models.food
import models.exercise
import models.diet_record
import models.exercise_record
import models.weight_record


def override_get_db():
    """用测试 SQLite 数据库替换真实 MySQL 数据库"""
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


# 在测试引擎上创建所有表
Base.metadata.create_all(bind=test_engine)

# 延迟导入 app，避免 database.py 的 MySQL 引擎创建失败
# 由于 database.py 在模块加载时创建 engine，这里会触发 MySQL 连接尝试
# 解决方案：替换 get_db 依赖后再使用 TestClient
from database import get_db
from main import app

# 将 FastAPI 应用的数据库依赖替换为测试数据库
app.dependency_overrides[get_db] = override_get_db


@pytest.fixture
def client():
    """
    FastAPI TestClient 固件

    每个测试通过 client 发送 HTTP 请求，不经过真实网络。
    所有请求自动使用 SQLite 测试数据库。
    """
    return TestClient(app)


@pytest.fixture
def db():
    """
    测试数据库会话固件

    每个测试用例使用独立的事务，测试结束后回滚，
    保证测试之间互不影响。
    """
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.rollback()
        db.close()
