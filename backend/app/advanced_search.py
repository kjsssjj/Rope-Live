"""高级搜索功能 - 支持复杂条件查询"""

import logging
from typing import Optional, List, Dict, Any
from datetime import datetime
from sqlalchemy import and_, or_, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from db.models import Order, OrderLog

logger = logging.getLogger(__name__)


class SearchFilter:
    """搜索过滤器"""

    def __init__(self):
        self.conditions = []

    def add_condition(self, condition):
        """添加条件"""
        self.conditions.append(condition)

    def build(self):
        """生成 SQLAlchemy 条件"""
        if not self.conditions:
            return None
        return and_(*self.conditions) if len(self.conditions) > 1 else self.conditions[0]


class AdvancedSearch:
    """高级搜索引擎"""

    @staticmethod
    async def search_orders(
        db: AsyncSession,
        keyword: Optional[str] = None,
        status: Optional[str] = None,
        source_group: Optional[int] = None,
        target_group: Optional[int] = None,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        page: int = 1,
        page_size: int = 50,
    ) -> Dict[str, Any]:
        """搜索订单（支持多条件组合）"""

        filters = SearchFilter()

        # 关键词搜索（订单 ID、描述等）
        if keyword:
            keyword_pattern = f"%{keyword}%"
            filters.add_condition(
                or_(
                    Order.order_id.ilike(keyword_pattern),
                    Order.description.ilike(keyword_pattern),
                )
            )

        # 状态过滤
        if status:
            filters.add_condition(Order.latest_status == status)

        # 源群组过滤
        if source_group:
            filters.add_condition(Order.source_group == source_group)

        # 目标群组过滤
        if target_group:
            filters.add_condition(Order.target_group == target_group)

        # 日期范围
        if date_from:
            filters.add_condition(Order.created_at >= date_from)
        if date_to:
            filters.add_condition(Order.created_at <= date_to)

        # 构建查询
        query = select(Order)
        if filters.build():
            query = query.where(filters.build())

        # 统计总数
        count_query = select(func.count(Order.id))
        if filters.build():
            count_query = count_query.where(filters.build())

        count_result = await db.execute(count_query)
        total = count_result.scalar() or 0

        # 排序
        sort_column = getattr(Order, sort_by, Order.created_at)
        if sort_order.lower() == "asc":
            query = query.order_by(sort_column.asc())
        else:
            query = query.order_by(sort_column.desc())

        # 分页
        query = query.offset((page - 1) * page_size).limit(page_size)

        # 执行查询
        result = await db.execute(query)
        orders = result.scalars().all()

        return {
            "items": orders,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size,
        }

    @staticmethod
    async def search_by_tags(
        db: AsyncSession,
        tags: List[str],
        match_all: bool = False,  # True: 全部匹配, False: 任意匹配
    ) -> List[Order]:
        """按标签搜索订单"""
        # 这需要标签系统的实现
        # 这里是简化版本，实际应用中可能需要单独的标签表
        logger.info(f"按标签搜索: {tags}, 匹配模式: {'全部' if match_all else '任意'}")
        return []

    @staticmethod
    async def search_similar_orders(
        db: AsyncSession,
        order_id: str,
        limit: int = 10,
    ) -> List[Order]:
        """搜索相似订单"""
        # 获取参考订单
        ref_result = await db.execute(select(Order).where(Order.order_id == order_id))
        ref_order = ref_result.scalar_one_or_none()

        if not ref_order:
            return []

        # 搜索相似订单（根据群组和状态）
        query = select(Order).where(
            and_(
                Order.id != ref_order.id,
                Order.source_group == ref_order.source_group,
                Order.target_group == ref_order.target_group,
            )
        ).limit(limit)

        result = await db.execute(query)
        return result.scalars().all()

    @staticmethod
    async def get_trending_searches() -> List[Dict[str, Any]]:
        """获取热搜排行"""
        # 这需要一个搜索历史表
        # 这里返回示例数据
        return [
            {"term": "订单号001", "count": 150, "trend": "up"},
            {"term": "已完成", "count": 120, "trend": "up"},
            {"term": "处理中", "count": 95, "trend": "down"},
            {"term": "用户反馈", "count": 80, "trend": "up"},
            {"term": "发货地", "count": 60, "trend": "stable"},
        ]

    @staticmethod
    async def get_search_suggestions(
        db: AsyncSession,
        keyword: str,
        limit: int = 5,
    ) -> List[str]:
        """获取搜索建议"""
        if not keyword or len(keyword) < 2:
            return []

        # 简单的前缀匹配
        keyword_pattern = f"{keyword}%"
        query = (
            select(Order.order_id)
            .where(Order.order_id.ilike(keyword_pattern))
            .distinct()
            .limit(limit)
        )

        result = await db.execute(query)
        suggestions = result.scalars().all()

        return list(suggestions)


class SearchCache:
    """搜索缓存"""

    def __init__(self):
        self.cache: Dict[str, Any] = {}
        self.access_count: Dict[str, int] = {}

    def get(self, key: str):
        """获取缓存"""
        if key in self.cache:
            self.access_count[key] = self.access_count.get(key, 0) + 1
            return self.cache[key]
        return None

    def set(self, key: str, value: Any):
        """设置缓存"""
        self.cache[key] = value
        self.access_count[key] = 1

    def invalidate(self, pattern: str = None):
        """清空缓存"""
        if pattern:
            keys_to_delete = [k for k in self.cache if pattern in k]
            for k in keys_to_delete:
                del self.cache[k]
                del self.access_count[k]
        else:
            self.cache.clear()
            self.access_count.clear()

    def get_stats(self):
        """获取缓存统计"""
        total_entries = len(self.cache)
        total_access = sum(self.access_count.values())
        avg_access = total_access / total_entries if total_entries > 0 else 0

        return {
            "total_entries": total_entries,
            "total_access": total_access,
            "avg_access": avg_access,
        }


# 全局搜索缓存
_search_cache = SearchCache()


def get_search_cache() -> SearchCache:
    """获取搜索缓存实例"""
    return _search_cache
