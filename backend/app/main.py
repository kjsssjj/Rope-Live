import os
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.logging_config import logger, setup_logging
from app.middlewares import setup_middlewares
from app.routes import auth, users, groups, orders, performance
from app.cache import get_cache, close_cache
from db.database import init_db, close_db, get_db
from db.models import Base

# 设置日志
setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动
    logger.info("应用启动中...")
    await init_db()
    logger.info("数据库初始化完成")
    
    # 初始化缓存
    cache = await get_cache()
    logger.info(f"缓存系统初始化完成: {cache.__class__.__name__}")
    
    yield
    
    # 关闭
    logger.info("应用关闭中...")
    await close_db()
    await close_cache()
    logger.info("数据库和缓存连接已关闭")


# 创建 FastAPI 应用
app = FastAPI(
    title="Telegram 订单转发系统 API",
    description="企业级订单转发和管理系统后端",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan,
)

# 设置中间件
setup_middlewares(app)

# 注册路由
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(groups.router)
app.include_router(orders.router)
app.include_router(performance.router)


# 健康检查
@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {
        "status": "healthy",
        "service": "order-bot-api",
    }


# 根路由
@app.get("/")
async def root():
    """API 根端点"""
    return {
        "name": "Telegram 订单转发系统 API",
        "version": "1.0.0",
        "documentation": "/api/docs",
    }


# 全局异常处理
@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """处理未捕获的异常"""
    logger.error(f"未处理的异常: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": "服务器内部错误",
            "error_code": "INTERNAL_ERROR",
        },
    )


if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    workers = int(os.getenv("WORKERS", "4"))
    
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        workers=workers,
        reload=os.getenv("ENV", "development") == "development",
        log_config=None,  # 使用自定义日志配置
    )
