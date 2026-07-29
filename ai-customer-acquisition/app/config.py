"""
应用配置文件
"""
from pydantic_settings import BaseSettings
from typing import List, Optional
from functools import lru_cache


class Settings(BaseSettings):
    """应用配置类"""
    
    # 应用基础配置
    APP_NAME: str = "AI自动获客系统"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    SECRET_KEY: str = "your-secret-key-change-this-in-production"
    
    # 数据库配置
    DATABASE_URL: str = "postgresql://postgres:password@localhost:5432/ai_acquisition"
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # AI服务配置
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_API_BASE: str = "https://api.openai.com/v1"
    AI_MODEL: str = "gpt-4"
    AI_TEMPERATURE: float = 0.7
    AI_MAX_TOKENS: int = 2000
    
    # 邮件服务配置
    SENDGRID_API_KEY: Optional[str] = None
    EMAIL_FROM: str = "noreply@yourcompany.com"
    
    # 微信集成配置
    WECHAT_APP_ID: Optional[str] = None
    WECHAT_APP_SECRET: Optional[str] = None
    
    # 社交媒体API配置
    WEIBO_API_KEY: Optional[str] = None
    WEIBO_API_SECRET: Optional[str] = None
    DOUYIN_API_KEY: Optional[str] = None
    DOUYIN_API_SECRET: Optional[str] = None
    
    # SEO配置
    GOOGLE_SEARCH_API_KEY: Optional[str] = None
    GOOGLE_SEARCH_CX: Optional[str] = None
    BAIDU_API_KEY: Optional[str] = None
    
    # 任务调度配置
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"
    
    # 监控配置
    PROMETHEUS_PORT: int = 9090
    LOG_LEVEL: str = "INFO"
    
    # 安全配置
    ALLOWED_HOSTS: List[str] = ["*"]
    CORS_ORIGINS: List[str] = ["*"]
    
    # 获客配置
    MAX_DAILY_LEADS: int = 1000
    FOLLOWUP_INTERVAL_HOURS: int = 24
    MAX_FOLLOWUP_ATTEMPTS: int = 5
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """获取配置实例（缓存）"""
    return Settings()


# 导出配置实例
settings = get_settings()