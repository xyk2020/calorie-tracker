"""
数据库连接模块

创建 SQLAlchemy 引擎和会话工厂，提供数据库连接管理。
使用声明式基类 (DeclarativeBase) 定义所有 ORM 模型。
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from config import settings

# 创建数据库引擎
# pool_pre_ping=True：每次从连接池获取连接时先 ping 一下，确保连接有效（防止 MySQL 8小时超时断开）
# echo=True：开发阶段打印所有 SQL 语句，生产环境应设为 False
engine = create_engine(
    settings.db_url,
    echo=settings.debug,
    pool_pre_ping=settings.db_url.startswith("mysql"),
)

# 创建会话工厂
# autocommit=False：需要手动 commit，防止意外的数据修改
# autoflush=False：不自动 flush，由开发者控制何时同步到数据库
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """
    ORM 模型基类

    所有模型继承此类后，会被 SQLAlchemy 自动识别和映射。
    通过 Base.metadata.create_all() 可以自动创建所有表。
    """
    pass


def get_db():
    """
    FastAPI 依赖注入：获取数据库会话

    使用方式（在路由函数中）：
        @router.get("/something")
        def handler(db: Session = Depends(get_db)):
            ...

    每次请求创建一个新的数据库会话，请求结束后自动关闭。
    这种模式保证了每个请求的数据库操作是独立的事务。
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        # 无论请求成功还是失败，最终都会关闭数据库连接
        db.close()
