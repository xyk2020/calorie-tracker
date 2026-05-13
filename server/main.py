"""
CalorieTracker API 主入口

FastAPI 应用的工厂函数，负责：
1. 创建 FastAPI 实例
2. 注册所有路由
3. 配置 CORS 中间件（允许小程序跨域请求）
4. 注册启动事件（自动创建数据库表）

启动方式：
    uvicorn main:app --reload --host 0.0.0.0 --port 8000
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import engine, Base
from routers import routers


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理

    启动时：自动创建所有数据库表（如果不存在）
    关闭时：清理资源（数据库连接池等）
    """
    # 启动：创建所有表
    # 注意：生产环境应使用 Alembic 迁移，这里仅用于开发阶段快速创建表
    Base.metadata.create_all(bind=engine)
    yield
    # 关闭：释放资源
    engine.dispose()


# 创建 FastAPI 应用实例
app = FastAPI(
    title="CalorieTracker API",
    description="健身+饮食记录微信小程序后端 API，提供热量计算、饮食/运动记录、数据分析等功能",
    version="1.0.0",
    lifespan=lifespan,
)

# 配置 CORS 跨域
# 允许微信小程序和 H5 网页的跨域请求
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],       # 允许所有来源（小程序和 H5 都需要）
    allow_credentials=True,    # 允许携带 Cookie
    allow_methods=["*"],       # 允许所有 HTTP 方法
    allow_headers=["*"],       # 允许所有请求头
)

# 注册所有业务路由
for router in routers:
    app.include_router(router)


@app.get("/")
def root():
    """
    根路径 - API 健康检查

    返回基本信息，用于确认服务正常运行。
    在线 API 文档访问：/docs (Swagger UI) 或 /redoc (ReDoc)
    """
    return {
        "name": "CalorieTracker API",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health")
def health_check():
    """健康检查端点，供监控和负载均衡探测"""
    return {"status": "ok"}
