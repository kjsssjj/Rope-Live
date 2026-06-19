import logging
from typing import Optional
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select, func, desc, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.schemas import (
    OrderResponse,
    OrderSearchRequest,
    OrderStatsResponse,
    OrderLogResponse,
    PaginatedResponse,
    SuccessResponse,
)
from app.routes.auth import get_current_user
from db.models import Order, OrderLog, User
from db.database import get_db

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/orders", tags=["orders"])


@router.get("", response_model=PaginatedResponse)
async def list_orders(
    keyword: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    source_group: Optional[int] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取订单列表（支持搜索、过滤、分页）"""
    
    # 构建查询条件
    filters = []
    
    if keyword:
        filters.append(Order.order_id.ilike(f"%{keyword}%"))
    
    if status:
        filters.append(Order.latest_status == status)
    
    if source_group:
        filters.append(Order.source_group == source_group)
    
    if start_date:
        filters.append(Order.created_at >= start_date)
    
    if end_date:
        filters.append(Order.created_at <= end_date)
    
    # 执行计数查询
    count_query = select(func.count(Order.id))
    if filters:
        count_query = count_query.where(and_(*filters))
    
    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0
    
    # 分页查询
    query = select(Order)
    if filters:
        query = query.where(and_(*filters))
    
    query = (
        query.options(selectinload(Order.logs))
        .order_by(desc(Order.updated_at))
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    
    result = await db.execute(query)
    orders = result.unique().scalars().all()
    
    items = [OrderResponse.from_orm(order) for order in orders]
    total_pages = (total + page_size - 1) // page_size
    
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取单个订单详情"""
    result = await db.execute(
        select(Order)
        .where(Order.order_id == order_id)
        .options(selectinload(Order.logs))
    )
    order = result.scalar_one_or_none()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在",
        )
    
    return OrderResponse.from_orm(order)


@router.get("/{order_id}/logs", response_model=list[OrderLogResponse])
async def get_order_logs(
    order_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取订单的所有日志记录"""
    result = await db.execute(
        select(OrderLog)
        .where(OrderLog.order_id == order_id)
        .order_by(OrderLog.timestamp)
    )
    logs = result.scalars().all()
    
    return [OrderLogResponse.from_orm(log) for log in logs]


@router.get("/stats/overview", response_model=OrderStatsResponse)
async def get_order_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取订单统计信息"""
    
    # 总订单数
    total_result = await db.execute(select(func.count(Order.id)))
    total_orders = total_result.scalar() or 0
    
    # 今天的订单数
    today = datetime.utcnow().date()
    today_result = await db.execute(
        select(func.count(Order.id)).where(
            func.date(Order.created_at) == today
        )
    )
    today_orders = today_result.scalar() or 0
    
    # 按状态分组统计
    status_result = await db.execute(
        select(Order.latest_status, func.count(Order.id))
        .group_by(Order.latest_status)
    )
    total_by_status = {status: count for status, count in status_result.all()}
    
    # 平均处理时间（秒）
    time_result = await db.execute(
        select(
            func.avg(
                func.extract("epoch", Order.updated_at - Order.created_at)
            )
        )
    )
    avg_processing_time = time_result.scalar() or 0
    
    return OrderStatsResponse(
        total_orders=total_orders,
        today_orders=today_orders,
        total_by_status=total_by_status,
        avg_processing_time=float(avg_processing_time),
    )


@router.delete("/{order_id}", response_model=SuccessResponse)
async def delete_order(
    order_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """删除订单（含所有日志记录）"""
    
    # 检查权限（仅超级用户可删除）
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足",
        )
    
    result = await db.execute(
        select(Order).where(Order.order_id == order_id)
    )
    order = result.scalar_one_or_none()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在",
        )
    
    await db.delete(order)
    await db.commit()
    
    logger.info(f"Order deleted: {order_id} by user {current_user.username}")
    
    return SuccessResponse(message="订单删除成功")
