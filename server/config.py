"""
应用配置管理

使用 pydantic-settings 从环境变量 / .env 文件加载配置。
支持 Docker 环境变量注入和本地 .env 文件两种方式。

配置优先级：环境变量 > .env 文件 > 代码默认值
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用全局配置"""

    # ---- 应用 ----
    app_name: str = "CalorieTracker API"
    debug: bool = True  # 调试模式，生产环境应设为 False

    # ---- 数据库 ----
    # 支持通过 DATABASE_URL 环境变量直接指定数据库，不设置则用 MySQL 默认配置
    database_url: str = ""
    db_host: str = "localhost"
    db_port: int = 3306
    db_user: str = "calorie"
    db_password: str = "calorie123"
    db_name: str = "calorie_tracker"

    # ---- Redis 缓存 ----
    redis_host: str = "localhost"
    redis_port: int = 6379

    # ---- JWT 认证 ----
    jwt_secret: str = "your-secret-key-change-in-production"  # 生产环境务必修改！
    jwt_algorithm: str = "HS256"                              # 签名算法
    jwt_expire_minutes: int = 60 * 24 * 7                     # Token 有效期：7天

    # ---- 微信小程序 ----
    # 在微信公众平台 → 开发管理 → 开发设置 中获取
    wechat_appid: str = ""    # 小程序 AppID
    wechat_secret: str = ""   # 小程序 AppSecret

    @property
    def db_url(self) -> str:
        """
        获取实际使用的数据库连接字符串

        如果通过 DATABASE_URL 环境变量指定了数据库（如 SQLite），
        直接使用；否则用 MySQL 连接参数拼接。
        """
        if self.database_url:
            return self.database_url
        return (
            f"mysql+pymysql://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )

    model_config = SettingsConfigDict(env_file=".env", extra="allow")


# 全局单例配置对象
settings = Settings()
