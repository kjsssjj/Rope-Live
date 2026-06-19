import os
import time
import logging
from typing import Callable
from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.middleware.cors import CORSMiddleware

from app.security import extract_user_id_from_token

logger = logging.getLogger(__name__)


class LoggingMiddleware(BaseHTTPMiddleware):
    """请求日志中间件"""
    
    async def dispatch(self, request: Request, call_next: Callable):
        start_time = time.time()
        
        # 记录请求
        logger.info(
            f"Request: {request.method} {request.url.path}",
            extra={
                "method": request.method,
                "path": request.url.path,
                "query": str(request.url.query),
                "client_host": request.client.host if request.client else None,
            }
        )
        
        try:
            response = await call_next(request)
        except Exception as exc:
            duration = time.time() - start_time
            logger.error(
                f"Request failed: {request.method} {request.url.path}",
                extra={
                    "method": request.method,
                    "path": request.url.path,
                    "duration_ms": duration * 1000,
                    "error": str(exc),
                },
                exc_info=True
            )
            raise
        
        duration = time.time() - start_time
        logger.info(
            f"Response: {request.method} {request.url.path} {response.status_code}",
            extra={
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": duration * 1000,
            }
        )
        
        response.headers["X-Process-Time"] = str(duration)
        return response


class AuditMiddleware(BaseHTTPMiddleware):
    """审计日志中间件 - 记录敏感操作"""
    
    AUDIT_METHODS = {"POST", "PUT", "DELETE", "PATCH"}
    AUDIT_PATHS = {
        "/api/users",
        "/api/groups",
        "/api/config",
        "/api/roles",
    }
    
    async def dispatch(self, request: Request, call_next: Callable):
        response = await call_next(request)
        
        # 仅记录敏感操作和成功响应
        if (
            request.method in self.AUDIT_METHODS
            and any(request.url.path.startswith(p) for p in self.AUDIT_PATHS)
            and response.status_code < 400
        ):
            # 提取用户信息（从请求头或 token）
            auth_header = request.headers.get("Authorization", "")
            user_id = None
            if auth_header.startswith("Bearer "):
                token = auth_header.replace("Bearer ", "")
                user_id = extract_user_id_from_token(token)
            
            logger.info(
                f"Audit: {request.method} {request.url.path}",
                extra={
                    "action": request.method,
                    "resource": request.url.path,
                    "user_id": user_id,
                    "status_code": response.status_code,
                }
            )
        
        return response


class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    """全局错误处理中间件"""
    
    async def dispatch(self, request: Request, call_next: Callable):
        try:
            response = await call_next(request)
            return response
        except HTTPException:
            raise
        except ValueError as exc:
            logger.warning(f"Validation error: {exc}")
            return JSONResponse(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                content={
                    "success": False,
                    "message": "数据验证失败",
                    "error_code": "VALIDATION_ERROR",
                    "detail": str(exc),
                }
            )
        except Exception as exc:
            logger.error(f"Unexpected error: {exc}", exc_info=True)
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "success": False,
                    "message": "服务器内部错误",
                    "error_code": "INTERNAL_ERROR",
                }
            )


def setup_cors(app):
    """配置 CORS"""
    allowed_origins = os.getenv(
        "CORS_ORIGINS",
        "http://localhost:3000,http://localhost:5000"
    ).split(",")
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


def setup_middlewares(app):
    """注册所有中间件"""
    app.add_middleware(ErrorHandlerMiddleware)
    app.add_middleware(AuditMiddleware)
    app.add_middleware(LoggingMiddleware)
    setup_cors(app)
