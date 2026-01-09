"""
配置管理模块

使用 Pydantic Settings 管理所有环境变量和配置项
"""
import json
from typing import Dict, List, Any
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


class DatabaseSettings(BaseSettings):
    """数据库配置"""
    url: str = Field(alias="DATABASE_URL", default="postgresql://emailuser:emailpass@localhost:5432/emaildb")
    pool_size: int = Field(alias="DATABASE_POOL_SIZE", default=10)
    max_overflow: int = Field(alias="DATABASE_MAX_OVERFLOW", default=20)
    
    class Config:
        env_prefix = ""


class RedisSettings(BaseSettings):
    """Redis 配置"""
    url: str = Field(alias="REDIS_URL", default="redis://localhost:6379/0")
    cache_ttl: int = Field(alias="CACHE_TTL", default=3600)
    
    class Config:
        env_prefix = ""


class CelerySettings(BaseSettings):
    """Celery 配置"""
    broker_url: str = Field(alias="CELERY_BROKER_URL", default="redis://localhost:6379/0")
    result_backend: str = Field(alias="CELERY_RESULT_BACKEND", default="redis://localhost:6379/1")
    
    # 任务路由配置
    task_routes: Dict[str, Dict[str, str]] = {
        "email_service.tasks.email_tasks.send_email_task": {"queue": "default"},
        "email_service.tasks.email_tasks.send_batch_emails_task": {"queue": "batch"},
        "email_service.tasks.email_tasks.retry_failed_emails_task": {"queue": "retry"},
    }
    
    class Config:
        env_prefix = ""


class EmailProviderSettings(BaseSettings):
    """邮件提供商配置"""
    providers_json: str = Field(alias="EMAIL_PROVIDERS", default='[]')
    default_from_email: str = Field(alias="DEFAULT_FROM_EMAIL", default="noreply@example.com")
    default_from_name: str = Field(alias="DEFAULT_FROM_NAME", default="Email Service")
    
    @field_validator("providers_json")
    @classmethod
    def parse_providers(cls, v: str) -> str:
        """验证 providers 是有效的 JSON"""
        try:
            json.loads(v)
            return v
        except json.JSONDecodeError:
            raise ValueError("EMAIL_PROVIDERS must be valid JSON")
    
    @property
    def providers(self) -> List[Dict[str, Any]]:
        """解析 providers JSON 字符串"""
        return json.loads(self.providers_json)
    
    class Config:
        env_prefix = ""


class TrackingSettings(BaseSettings):
    """追踪配置"""
    base_url: str = Field(alias="TRACKING_BASE_URL", default="http://localhost:8000")
    pixel_dedup_ttl: int = Field(alias="PIXEL_DEDUP_TTL", default=3600)
    link_expiration_days: int = Field(alias="LINK_EXPIRATION_DAYS", default=90)
    
    class Config:
        env_prefix = ""


class SecuritySettings(BaseSettings):
    """安全配置"""
    secret_key: str = Field(alias="SECRET_KEY", default="change-this-secret-key-in-production")
    webhook_signature_secret: str = Field(alias="WEBHOOK_SIGNATURE_SECRET", default="webhook-secret")
    allowed_origins: str = Field(alias="ALLOWED_ORIGINS", default="http://localhost:3000")
    
    @property
    def allowed_origins_list(self) -> List[str]:
        """解析允许的 CORS 来源"""
        return [origin.strip() for origin in self.allowed_origins.split(",")]
    
    class Config:
        env_prefix = ""


class AppSettings(BaseSettings):
    """应用配置"""
    name: str = Field(alias="APP_NAME", default="Email Service")
    debug: bool = Field(alias="DEBUG", default=False)
    log_level: str = Field(alias="LOG_LEVEL", default="INFO")
    log_format: str = Field(alias="LOG_FORMAT", default="json")
    
    class Config:
        env_prefix = ""


class Settings(BaseSettings):
    """全局配置（聚合所有子配置）"""
    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    redis: RedisSettings = Field(default_factory=RedisSettings)
    celery: CelerySettings = Field(default_factory=CelerySettings)
    email: EmailProviderSettings = Field(default_factory=EmailProviderSettings)
    tracking: TrackingSettings = Field(default_factory=TrackingSettings)
    security: SecuritySettings = Field(default_factory=SecuritySettings)
    app: AppSettings = Field(default_factory=AppSettings)
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# 单例配置实例
settings = Settings()
