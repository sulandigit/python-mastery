"""
FastAPI 主应用

邮件服务 API 入口
"""
import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from email_service.config import settings
from email_service.database import init_database, close_database, check_database_connection
from email_service.exceptions import EmailServiceException

# 配置日志
logging.basicConfig(
    level=getattr(logging, settings.app.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    """
    应用生命周期管理
    
    启动时初始化数据库连接，关闭时清理资源
    """
    # 启动
    logger.info(f"Starting {settings.app.name}...")
    
    # 检查数据库连接
    if await check_database_connection():
        logger.info("Database connection established")
    else:
        logger.error("Failed to connect to database")
    
    # 如果是开发模式，自动创建表（生产环境使用 Alembic）
    if settings.app.debug:
        logger.warning("Debug mode: Auto-creating database tables")
        await init_database()
    
    yield
    
    # 关闭
    logger.info("Shutting down application...")
    await close_database()


# 创建 FastAPI 应用
app = FastAPI(
    title=settings.app.name,
    description="生产级邮件服务系统，支持事务性邮件和营销邮件",
    version="1.0.0",
    lifespan=lifespan,
    debug=settings.app.debug,
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.security.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 全局异常处理
@app.exception_handler(EmailServiceException)
async def email_service_exception_handler(request: Request, exc: EmailServiceException):
    """处理邮件服务自定义异常"""
    logger.error(f"EmailServiceException: {exc}")
    return JSONResponse(
        status_code=400,
        content={
            "error": exc.__class__.__name__,
            "message": str(exc)
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """处理未预期的异常"""
    logger.exception(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "InternalServerError",
            "message": "An unexpected error occurred"
        }
    )


# 健康检查端点
@app.get("/health", tags=["Health"])
async def health_check():
    """
    健康检查
    
    检查数据库连接状态
    """
    db_healthy = await check_database_connection()
    
    return {
        "status": "ok" if db_healthy else "degraded",
        "database": "connected" if db_healthy else "disconnected",
        "version": "1.0.0"
    }


@app.get("/", tags=["Root"])
async def root():
    """根端点"""
    return {
        "service": settings.app.name,
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


# 导入并注册 API 路由
# from email_service.api.v1 import emails, templates, tracking, subscriptions, reports
# app.include_router(emails.router, prefix="/api/v1", tags=["Emails"])
# app.include_router(templates.router, prefix="/api/v1", tags=["Templates"])
# app.include_router(tracking.router, prefix="/api/v1", tags=["Tracking"])
# app.include_router(subscriptions.router, prefix="/api/v1", tags=["Subscriptions"])
# app.include_router(reports.router, prefix="/api/v1", tags=["Reports"])


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "email_service.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.app.debug,
        log_level=settings.app.log_level.lower()
    )
