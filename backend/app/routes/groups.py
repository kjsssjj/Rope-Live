import logging
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select, func, desc, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas import (
    GroupMappingCreate,
    GroupMappingUpdate,
    GroupMappingResponse,
    PaginatedResponse,
    SuccessResponse,
)
from app.routes.auth import get_current_user
from app.routes.users import require_superuser
from db.models import GroupMapping, User
from db.database import get_db

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/groups", tags=["groups"])


@router.get("", response_model=PaginatedResponse)
async def list_groups(
    is_enabled: Optional[bool] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取群组映射列表"""
    
    filters = []
    
    if is_enabled is not None:
        filters.append(GroupMapping.is_enabled == is_enabled)
    
    # 计数
    count_query = select(func.count(GroupMapping.id))
    if filters:
        count_query = count_query.where(and_(*filters))
    
    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0
    
    # 查询
    query = select(GroupMapping)
    if filters:
        query = query.where(and_(*filters))
    
    query = (
        query.order_by(desc(GroupMapping.created_at))
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    
    result = await db.execute(query)
    groups = result.scalars().all()
    
    items = [GroupMappingResponse.from_orm(g) for g in groups]
    total_pages = (total + page_size - 1) // page_size
    
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.post("", response_model=GroupMappingResponse)
async def create_group(
    group_data: GroupMappingCreate,
    current_user: User = Depends(require_superuser),
    db: AsyncSession = Depends(get_db),
):
    """创建群组映射"""
    
    # 检查源群组是否已存在
    existing = await db.execute(
        select(GroupMapping).where(
            GroupMapping.source_group == group_data.source_group
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="源群组已存在",
        )
    
    mapping = GroupMapping(
        source_group=group_data.source_group,
        target_group=group_data.target_group,
        description=group_data.description,
        is_enabled=True,
    )
    
    db.add(mapping)
    await db.commit()
    await db.refresh(mapping)
    
    logger.info(
        f"Group mapping created: {group_data.source_group} -> {group_data.target_group} "
        f"by {current_user.username}"
    )
    
    return GroupMappingResponse.from_orm(mapping)


@router.get("/{group_id}", response_model=GroupMappingResponse)
async def get_group(
    group_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取单个群组映射"""
    
    result = await db.execute(
        select(GroupMapping).where(GroupMapping.id == group_id)
    )
    mapping = result.scalar_one_or_none()
    
    if not mapping:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="群组映射不存在",
        )
    
    return GroupMappingResponse.from_orm(mapping)


@router.put("/{group_id}", response_model=GroupMappingResponse)
async def update_group(
    group_id: int,
    group_data: GroupMappingUpdate,
    current_user: User = Depends(require_superuser),
    db: AsyncSession = Depends(get_db),
):
    """更新群组映射"""
    
    result = await db.execute(
        select(GroupMapping).where(GroupMapping.id == group_id)
    )
    mapping = result.scalar_one_or_none()
    
    if not mapping:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="群组映射不存在",
        )
    
    if group_data.target_group is not None:
        mapping.target_group = group_data.target_group
    
    if group_data.description is not None:
        mapping.description = group_data.description
    
    if group_data.is_enabled is not None:
        mapping.is_enabled = group_data.is_enabled
    
    await db.commit()
    await db.refresh(mapping)
    
    logger.info(
        f"Group mapping updated: {mapping.id} by {current_user.username}"
    )
    
    return GroupMappingResponse.from_orm(mapping)


@router.delete("/{group_id}", response_model=SuccessResponse)
async def delete_group(
    group_id: int,
    current_user: User = Depends(require_superuser),
    db: AsyncSession = Depends(get_db),
):
    """删除群组映射"""
    
    result = await db.execute(
        select(GroupMapping).where(GroupMapping.id == group_id)
    )
    mapping = result.scalar_one_or_none()
    
    if not mapping:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="群组映射不存在",
        )
    
    await db.delete(mapping)
    await db.commit()
    
    logger.info(f"Group mapping deleted: {group_id} by {current_user.username}")
    
    return SuccessResponse(message="群组映射删除成功")


@router.post("/{group_id}/toggle", response_model=GroupMappingResponse)
async def toggle_group(
    group_id: int,
    current_user: User = Depends(require_superuser),
    db: AsyncSession = Depends(get_db),
):
    """切换群组映射的启用/禁用状态"""
    
    result = await db.execute(
        select(GroupMapping).where(GroupMapping.id == group_id)
    )
    mapping = result.scalar_one_or_none()
    
    if not mapping:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="群组映射不存在",
        )
    
    mapping.is_enabled = not mapping.is_enabled
    await db.commit()
    await db.refresh(mapping)
    
    logger.info(
        f"Group mapping toggled: {group_id} to {mapping.is_enabled} by {current_user.username}"
    )
    
    return GroupMappingResponse.from_orm(mapping)
