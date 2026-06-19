"""性能监控和优化建议路由"""

import logging
from fastapi import APIRouter, Depends

from app.routes.auth import get_current_user
from app.query_optimizer import get_query_performance_report
from app.cache import get_cache
from db.models import User

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/performance", tags=["performance"])


@router.get("/query-stats")
async def get_query_stats(
    current_user: User = Depends(get_current_user),
):
    """获取查询性能统计"""
    # 仅超级用户可访问
    if not current_user.is_superuser:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足",
        )
    
    return get_query_performance_report()


@router.get("/cache-stats")
async def get_cache_stats(
    current_user: User = Depends(get_current_user),
):
    """获取缓存统计"""
    if not current_user.is_superuser:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足",
        )
    
    cache = await get_cache()
    
    # 如果是内存缓存，获取统计信息
    if hasattr(cache, 'get_stats'):
        return {
            "cache_type": cache.__class__.__name__,
            "stats": cache.get_stats(),
        }
    
    return {
        "cache_type": cache.__class__.__name__,
        "stats": {"message": "Redis 缓存，无本地统计信息"},
    }


@router.post("/cache-clear")
async def clear_cache(
    current_user: User = Depends(get_current_user),
):
    """清空缓存"""
    if not current_user.is_superuser:
        from fastapi import HTTPException, status
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足",
        )
    
    cache = await get_cache()
    success = await cache.clear()
    
    return {
        "success": success,
        "message": "缓存已清空" if success else "缓存清空失败",
    }


@router.get("/health-check")
async def health_check():
    """详细健康检查"""
    import os
    from datetime import datetime
    import psutil
    
    try:
        process = psutil.Process()
        memory_info = process.memory_info()
    except ImportError:
        memory_info = None
    
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "environment": os.getenv("ENV", "development"),
        "database": {
            "pool_size": os.getenv("DB_POOL_SIZE", "10"),
            "max_overflow": os.getenv("DB_MAX_OVERFLOW", "20"),
        },
        "cache": {
            "redis_url": "***" if os.getenv("REDIS_URL") else "not_configured",
        },
        "system": {
            "memory_mb": memory_info[0] / (1024 * 1024) if memory_info else None,
            "memory_percent": process.memory_percent() if memory_info else None,
        } if memory_info else None,
    }
