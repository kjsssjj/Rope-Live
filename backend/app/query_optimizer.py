"""查询优化工具 - 提供数据库查询优化建议和监控"""

import time
import logging
from typing import Optional, Callable, Any
from functools import wraps
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class QueryPerformanceMonitor:
    """查询性能监控"""
    
    def __init__(self, threshold_ms: float = 100.0):
        self.threshold_ms = threshold_ms
        self.slow_queries = []
        self.query_stats = {}
    
    def record_query(self, query_name: str, duration_ms: float):
        """记录查询性能"""
        if query_name not in self.query_stats:
            self.query_stats[query_name] = {
                "count": 0,
                "total_ms": 0,
                "min_ms": float("inf"),
                "max_ms": 0,
                "avg_ms": 0,
            }
        
        stats = self.query_stats[query_name]
        stats["count"] += 1
        stats["total_ms"] += duration_ms
        stats["min_ms"] = min(stats["min_ms"], duration_ms)
        stats["max_ms"] = max(stats["max_ms"], duration_ms)
        stats["avg_ms"] = stats["total_ms"] / stats["count"]
        
        # 记录慢查询
        if duration_ms > self.threshold_ms:
            self.slow_queries.append({
                "query": query_name,
                "duration_ms": duration_ms,
                "timestamp": datetime.now(),
            })
    
    def get_stats(self):
        """获取统计信息"""
        slow_query_count = len([q for q in self.slow_queries 
                               if q["timestamp"] > datetime.now() - timedelta(hours=1)])
        return {
            "total_queries": sum(s["count"] for s in self.query_stats.values()),
            "slow_queries_1h": slow_query_count,
            "query_stats": self.query_stats,
        }
    
    def reset(self):
        """重置统计数据"""
        self.slow_queries.clear()
        self.query_stats.clear()


# 全局监控实例
_monitor = QueryPerformanceMonitor()


def monitor_query(query_name: str = None, threshold_ms: float = 100.0):
    """查询监控装饰器"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs) -> Any:
            name = query_name or func.__name__
            start_time = time.time()
            
            try:
                result = await func(*args, **kwargs)
                return result
            finally:
                duration_ms = (time.time() - start_time) * 1000
                _monitor.record_query(name, duration_ms)
                
                if duration_ms > threshold_ms:
                    logger.warning(
                        f"慢查询检测: {name} - {duration_ms:.2f}ms",
                        extra={"query": name, "duration_ms": duration_ms}
                    )
        
        return wrapper
    return decorator


class QueryOptimizationTips:
    """查询优化建议"""
    
    @staticmethod
    def check_n_plus_one_problem(query_description: str) -> Optional[str]:
        """检查 N+1 查询问题"""
        if "for" in query_description.lower() and "loop" in query_description.lower():
            return "检测到可能的 N+1 查询问题。建议使用 selectinload() 或 joinedload()。"
        return None
    
    @staticmethod
    def check_missing_index(table_name: str, column_name: str) -> Optional[str]:
        """检查缺失索引"""
        common_indexed_columns = {
            "orders": ["order_id", "status", "created_at"],
            "users": ["username", "email"],
            "order_logs": ["order_id", "timestamp"],
        }
        
        if table_name in common_indexed_columns:
            if column_name not in common_indexed_columns[table_name]:
                return f"建议为 {table_name}.{column_name} 添加索引。"
        return None
    
    @staticmethod
    def get_optimization_tips() -> list[str]:
        """获取优化建议列表"""
        return [
            "✓ 使用分页查询，避免一次加载大量数据",
            "✓ 使用复合索引优化多条件查询",
            "✓ 使用 selectinload() 预加载关联数据，避免 N+1 问题",
            "✓ 对频繁查询的数据启用缓存",
            "✓ 使用数据库连接池复用连接",
            "✓ 定期分析慢查询日志并添加索引",
            "✓ 使用异步数据库驱动提高并发能力",
            "✓ 考虑使用 Redis 进行热点数据缓存",
        ]


# 常用查询优化建议
QUERY_OPTIMIZATION_SUGGESTIONS = {
    "list_orders": {
        "tips": "使用复合索引 (status, created_at) 加速查询",
        "expected_ms": 50,
    },
    "get_order_stats": {
        "tips": "考虑缓存统计结果，使用后台异步更新",
        "expected_ms": 200,
    },
    "list_users": {
        "tips": "使用分页和 LIMIT 避免一次加载所有用户",
        "expected_ms": 50,
    },
    "search_orders": {
        "tips": "对于全文搜索，考虑使用 Elasticsearch 而不是数据库模糊查询",
        "expected_ms": 100,
    },
}


def get_query_performance_report() -> dict:
    """获取查询性能报告"""
    stats = _monitor.get_stats()
    
    recommendations = []
    for query_name, suggestion in QUERY_OPTIMIZATION_SUGGESTIONS.items():
        if query_name in _monitor.query_stats:
            query_stats = _monitor.query_stats[query_name]
            if query_stats["avg_ms"] > suggestion["expected_ms"]:
                recommendations.append({
                    "query": query_name,
                    "current_ms": f"{query_stats['avg_ms']:.2f}",
                    "expected_ms": suggestion["expected_ms"],
                    "tip": suggestion["tips"],
                })
    
    return {
        "stats": stats,
        "recommendations": recommendations,
        "optimization_tips": QueryOptimizationTips.get_optimization_tips(),
    }
