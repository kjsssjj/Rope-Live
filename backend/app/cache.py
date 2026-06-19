"""缓存系统 - 支持 Redis 和内存缓存"""

import os
import json
import asyncio
from abc import ABC, abstractmethod
from datetime import datetime, timedelta
from typing import Any, Optional
import logging

logger = logging.getLogger(__name__)


class CacheBackend(ABC):
    """缓存后端抽象类"""
    
    @abstractmethod
    async def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        pass
    
    @abstractmethod
    async def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """设置缓存值"""
        pass
    
    @abstractmethod
    async def delete(self, key: str) -> bool:
        """删除缓存"""
        pass
    
    @abstractmethod
    async def clear(self) -> bool:
        """清空所有缓存"""
        pass


class InMemoryCache(CacheBackend):
    """内存缓存实现"""
    
    def __init__(self):
        self.cache = {}
        self.expiry = {}
        self.lock = asyncio.Lock()
    
    async def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        async with self.lock:
            if key in self.expiry:
                if datetime.now() > self.expiry[key]:
                    del self.cache[key]
                    del self.expiry[key]
                    return None
            return self.cache.get(key)
    
    async def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """设置缓存值"""
        async with self.lock:
            self.cache[key] = value
            self.expiry[key] = datetime.now() + timedelta(seconds=ttl)
            return True
    
    async def delete(self, key: str) -> bool:
        """删除缓存"""
        async with self.lock:
            if key in self.cache:
                del self.cache[key]
                del self.expiry[key]
                return True
            return False
    
    async def clear(self) -> bool:
        """清空所有缓存"""
        async with self.lock:
            self.cache.clear()
            self.expiry.clear()
            return True
    
    def get_stats(self):
        """获取缓存统计信息"""
        return {
            "size": len(self.cache),
            "memory_mb": sum(len(str(v)) for v in self.cache.values()) / (1024 * 1024),
        }


class RedisCache(CacheBackend):
    """Redis 缓存实现"""
    
    def __init__(self, redis_url: str = None):
        self.redis_url = redis_url or os.getenv("REDIS_URL", "redis://localhost:6379")
        self.redis = None
        self._initialized = False
    
    async def initialize(self):
        """初始化 Redis 连接"""
        if self._initialized:
            return
        
        try:
            import aioredis
            self.redis = await aioredis.from_url(self.redis_url)
            self._initialized = True
            logger.info(f"Redis 缓存初始化成功: {self.redis_url}")
        except Exception as e:
            logger.error(f"Redis 连接失败，使用内存缓存: {e}")
            self._initialized = False
    
    async def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        if not self._initialized:
            return None
        
        try:
            value = await self.redis.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.error(f"Redis get 错误: {e}")
            return None
    
    async def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """设置缓存值"""
        if not self._initialized:
            return False
        
        try:
            await self.redis.setex(key, ttl, json.dumps(value, default=str))
            return True
        except Exception as e:
            logger.error(f"Redis set 错误: {e}")
            return False
    
    async def delete(self, key: str) -> bool:
        """删除缓存"""
        if not self._initialized:
            return False
        
        try:
            result = await self.redis.delete(key)
            return result > 0
        except Exception as e:
            logger.error(f"Redis delete 错误: {e}")
            return False
    
    async def clear(self) -> bool:
        """清空所有缓存"""
        if not self._initialized:
            return False
        
        try:
            await self.redis.flushdb()
            return True
        except Exception as e:
            logger.error(f"Redis clear 错误: {e}")
            return False


# 全局缓存实例
_cache_instance: Optional[CacheBackend] = None


async def get_cache() -> CacheBackend:
    """获取缓存实例"""
    global _cache_instance
    
    if _cache_instance is None:
        # 默认使用内存缓存，如果配置了 Redis 则使用 Redis
        redis_url = os.getenv("REDIS_URL")
        if redis_url:
            cache = RedisCache(redis_url)
            await cache.initialize()
            if cache._initialized:
                _cache_instance = cache
            else:
                _cache_instance = InMemoryCache()
        else:
            _cache_instance = InMemoryCache()
    
    return _cache_instance


async def close_cache():
    """关闭缓存连接"""
    global _cache_instance
    if _cache_instance and isinstance(_cache_instance, RedisCache):
        if _cache_instance.redis:
            await _cache_instance.redis.close()


# 缓存装饰器
def cache_key(*args, **kwargs) -> str:
    """生成缓存键"""
    key_parts = [str(arg) for arg in args]
    key_parts.extend([f"{k}_{v}" for k, v in sorted(kwargs.items())])
    return ":".join(key_parts)


def cache_for(ttl: int = 3600):
    """缓存装饰器"""
    def decorator(func):
        async def wrapper(*args, **kwargs):
            cache = await get_cache()
            key = f"{func.__module__}:{func.__name__}:{cache_key(*args, **kwargs)}"
            
            # 尝试从缓存获取
            cached = await cache.get(key)
            if cached is not None:
                logger.debug(f"缓存命中: {key}")
                return cached
            
            # 执行函数
            result = await func(*args, **kwargs)
            
            # 存入缓存
            await cache.set(key, result, ttl)
            return result
        
        return wrapper
    return decorator
